"""RLT-HVF-004: conditional C-grid correspondence probes, not an upstream patch.

Run with the HVF-003 virtual environment:
    python probe_stagger.py ~/hvf-003
Reads the exact committed module via git show; no checkout modifications.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import xarray as xr

PIN = "73042d00481770e549f6b2ccddab9c88b6273403"


def probe(module, component, label_origin, slope):
    ny, nx = 5, 7
    y, x = np.meshgrid(np.arange(ny, dtype=float),
                       np.arange(nx, dtype=float), indexing="ij")
    # Affine, unrotated synthetic rho coordinates. Native U/V faces are
    # halfway between adjacent rho points, independently of index labels.
    grid = xr.Dataset(
        {"lon_rho": (("eta_rho", "xi_rho"), 338. + .01*x),
         "lat_rho": (("eta_rho", "xi_rho"), 64. + .01*y)},
        coords={"eta_rho": np.arange(ny), "xi_rho": np.arange(nx)})
    if component == "u":
        dim, rho_dim = "xi_u", "xi_rho"
        dims = ("eta_rho", dim)
        face = slope*(x[:, :-1] + .5) + 2*y[:, :-1] + 10
        expected = slope*x[:, :-1] + 2*y[:, :-1] + 10
        n = nx-1
    else:
        dim, rho_dim = "eta_v", "eta_rho"
        dims = (dim, "xi_rho")
        face = slope*(y[:-1, :] + .5) + 2*x[:-1, :] + 10
        expected = slope*y[:-1, :] + 2*x[:-1, :] + 10
        n = ny-1
    coords = {d: np.arange(k, dtype=float) for d, k in zip(dims, face.shape)}
    coords[dim] = np.arange(n, dtype=float) + label_origin
    data = xr.DataArray(face, dims=dims, coords=coords)
    captured = []
    sentinel = object()

    def regridder(source, target, method):
        def apply(field):
            captured.append((source, target, method, field))
            return sentinel
        return apply

    with patch.dict(sys.modules, {"xesmf": SimpleNamespace(Regridder=regridder)}):
        returned = getattr(module, "roms_regrid_" + component)(grid, data)
    assert returned is sentinel, "regridder return value discarded"
    assert len(captured) == 1
    source, target, method, field = captured[0]
    assert method == "bilinear"
    assert field.shape == expected.shape
    assert field.dims == ("eta_rho", "xi_rho")
    np.testing.assert_allclose(source.lon.values, 338. + .01*x[:field.shape[0], :field.shape[1]])
    np.testing.assert_allclose(source.lat.values, 64. + .01*y[:field.shape[0], :field.shape[1]])
    axis = field.get_axis_num(rho_dim)
    # Compare positionally with physical rho coordinates passed to xESMF;
    # this is a constructor-boundary observation, not an ESMF result.
    valid = np.isfinite(field.values)
    residual = field.values - expected
    np.testing.assert_allclose(residual[valid], slope, atol=1e-12, rtol=0)
    assert np.count_nonzero(~valid) == (ny if component == "u" else nx)
    assert np.isnan(np.take(field.values, -1, axis=axis)).all()
    # An alternative -0.5 shift aligns the retained interior rho cells
    # under this particular face geometry but lacks the first boundary.
    alternative = data.interp({dim: data[dim] - .5}).values
    alt_valid = np.isfinite(alternative)
    np.testing.assert_allclose(alternative[alt_valid], expected[alt_valid], atol=1e-12, rtol=0)
    assert np.isnan(np.take(alternative, 0, axis=axis)).all()
    # No interpolation is not rho collocation either.
    np.testing.assert_allclose(face - expected, slope/2, atol=1e-12, rtol=0)
    return dict(component=component, label_origin=label_origin, slope=slope,
                source_shape=list(field.shape), current_finite=int(valid.sum()),
                current_nan=int((~valid).sum()),
                current_max_abs_residual=float(np.max(np.abs(residual[valid]))),
                alternative_finite=int(alt_valid.sum()),
                alternative_max_abs_residual=float(np.max(np.abs(alternative[alt_valid]-expected[alt_valid]))),
                current_missing_edge="last", alternative_missing_edge="first",
                returned_regridder_result=True)


def main():
    root = Path(sys.argv[1]).expanduser().resolve()
    source = subprocess.check_output(["git", "-C", str(root), "show",
                                      PIN + ":analysis/roms_regrid.py"])
    with tempfile.TemporaryDirectory(prefix="hvf004-") as tmp:
        path = Path(tmp)/"roms_regrid.py"
        path.write_bytes(source)
        spec = importlib.util.spec_from_file_location("hvf004_pinned", path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        results = [probe(module, c, origin, slope)
                   for c in ("u", "v") for origin in (0., .5, 1.)
                   for slope in (-3., 0., 4.)]
    print(json.dumps(dict(candidate=PIN, numpy=np.__version__, xarray=xr.__version__,
                          cases=results, limitations="Synthetic affine faces; positional comparison at mocked xESMF boundary. Actual production coordinate conventions, rotation, masks and real xESMF behavior not established."), indent=2))


if __name__ == "__main__":
    main()

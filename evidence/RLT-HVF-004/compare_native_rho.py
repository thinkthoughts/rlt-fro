"""HVF-004: compare native faces and interior rho collocation with real xESMF.

Requires numpy, xarray, xesmf and ESMF. Research only; no production changes.
Synthetic affine geographic fields on unrotated and rotated rectangular grids.
"""
import json
import numpy as np
import xarray as xr
import xesmf as xe


def grid(lon, lat, dims):
    return xr.Dataset({"lon": (dims, lon, {"units": "degrees_east"}),
                       "lat": (dims, lat, {"units": "degrees_north"})})


def field(lon, lat, quadratic=False):
    x, y = (lon-338)*100, (lat-64)*100
    return 10+3*x-2*y + (0.2*x*x+0.1*y*y if quadratic else 0)


def adjacent(a, axis):
    a = np.moveaxis(a, axis, -1)
    return np.moveaxis((a[..., 1:]+a[..., :-1])/2, -1, axis)


def experiment(component, rotation, quadratic):
    ny, nx = 8, 10
    y, x = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    angle = np.deg2rad(rotation)
    lon = 338+.01*(x*np.cos(angle)-y*np.sin(angle))
    lat = 64+.01*(x*np.sin(angle)+y*np.cos(angle))
    axis = 1 if component == "u" else 0
    dims = ("eta_rho", "xi_u") if component == "u" else ("eta_v", "xi_rho")
    rho_dims = ("eta_rho", "xi_rho")
    flon, flat = adjacent(lon, axis), adjacent(lat, axis)
    fv = field(flon, flat, quadratic)
    sl = [slice(None), slice(None)]
    sl[axis] = slice(1, -1)
    sl = tuple(sl)
    ilon, ilat = lon[sl], lat[sl]
    iv = adjacent(fv, axis)
    # Verify the independently specified interior geometry and the reference
    # adjacent-face averaging operation before testing ESMF.
    ref = field(ilon, ilat, quadratic)
    if not quadratic:
        np.testing.assert_allclose(iv, ref, atol=1e-9, rtol=0)
    padded = np.full(lon.shape, np.nan)
    padded[sl] = iv
    assert np.isnan(np.take(padded, 0, axis=axis)).all()
    assert np.isnan(np.take(padded, -1, axis=axis)).all()
    # Shared interior target points, expressed as a curvilinear point grid.
    # These are interior rho locations; no extrapolation or inferred masks.
    ts = (slice(1, -1), slice(1, -1))
    tlon, tlat = ilon[ts], ilat[ts]
    target = grid(tlon, tlat, ("target_y", "target_x"))
    expected = field(tlon, tlat, quadratic)
    output = {}
    for name, glon, glat, values, sdims in [
        ("native", flon, flat, fv, dims),
        ("interior_rho", ilon, ilat, iv, rho_dims),
    ]:
        regridder = xe.Regridder(grid(glon, glat, sdims), target,
                                 "bilinear", unmapped_to_nan=True)
        result = regridder(xr.DataArray(values, dims=sdims)).values
        assert result.shape == expected.shape
        assert np.isfinite(result).all(), (name, component, rotation)
        output[name] = result
    return dict(component=component, rotation_degrees=rotation,
                field="quadratic" if quadratic else "affine",
                native_shape=list(fv.shape), interior_shape=list(iv.shape),
                target_shape=list(expected.shape),
                native_max_error=float(np.max(np.abs(output["native"]-expected))),
                interior_max_error=float(np.max(np.abs(output["interior_rho"]-expected))),
                max_between_methods=float(np.max(np.abs(output["native"]-output["interior_rho"]))),
                interior_collocation_max_error=float(np.max(np.abs(iv-ref))),
                padded_missing=int(np.isnan(padded).sum()))


if __name__ == "__main__":
    cases = [experiment(c, r, q) for c in ("u", "v")
             for r in (0, 30, 90) for q in (False, True)]
    print(json.dumps(dict(numpy=np.__version__, xarray=xr.__version__,
                          xesmf=xe.__version__, cases=cases,
                          limitations="Synthetic midpoint geometry, scalar component fields, shared interior targets only; no rotation of vector components, masks, production grids, or geographic rectangular target policy. ESMF errors reported, not assumed zero."), indent=2))

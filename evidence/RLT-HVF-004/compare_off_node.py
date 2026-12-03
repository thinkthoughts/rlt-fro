"""Research-only HVF-004 comparison. Run with rlt-ocean and path to HVF fork.

Use actual pinned legacy preprocessing, intercept only its regridder target
and set unmapped_to_nan=True consistently for all three methods.
This is not an end-to-end reproduction of the legacy target-axis policy.
"""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from unittest.mock import patch

import numpy as np
import xarray as xr
import xesmf as xe
import esmpy

from compare_native_rho import adjacent, grid, field

PIN = "73042d00481770e549f6b2ccddab9c88b6273403"
REAL_REGRIDDER = xe.Regridder


def metrics(values, expected, selection):
    valid = np.isfinite(values) & selection
    error = values[valid] - expected[valid]
    return dict(targets=int(selection.sum()), finite=int(valid.sum()),
                missing=int(selection.sum()-valid.sum()),
                max_abs=float(np.max(np.abs(error))) if error.size else None,
                rmse=float(np.sqrt(np.mean(error**2))) if error.size else None,
                bias=float(np.mean(error)) if error.size else None)


def experiment(module, rotation, component, quadratic):
    ny, nx = 12, 16
    angle = np.deg2rad(rotation)
    def geographic(x, y):
        return (338+.01*(x*np.cos(angle)-y*np.sin(angle)),
                64+.01*(x*np.sin(angle)+y*np.cos(angle)))
    y, x = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    lon, lat = geographic(x, y)
    # Same geographic targets for U and V, all methods, both fields.
    # Extended bounding box includes outside-domain and near-edge points.
    tx = np.linspace(lon.min()-.0031, lon.max()+.0047, 41)
    ty = np.linspace(lat.min()-.0027, lat.max()+.0053, 37)
    tlon, tlat = np.meshgrid(tx, ty)
    target = xr.Dataset(coords={"lon": ("lon", tx, {"units":"degrees_east"}),
                                "lat": ("lat", ty, {"units":"degrees_north"})})
    expected = field(tlon, tlat, quadratic)
    # Conservative common interior in inverse-rotated index coordinates.
    dx, dy = (tlon-338)*100, (tlat-64)*100
    xx = dx*np.cos(angle)+dy*np.sin(angle)
    yy = -dx*np.sin(angle)+dy*np.cos(angle)
    interior = (xx>2.1)&(xx<nx-3.1)&(yy>2.1)&(yy<ny-3.1)
    assert interior.any()
    axis = 1 if component=="u" else 0
    dims = ("eta_rho","xi_u") if component=="u" else ("eta_v","xi_rho")
    rdims = ("eta_rho","xi_rho")
    flon, flat = adjacent(lon, axis), adjacent(lat, axis)
    fv = field(flon, flat, quadratic)
    source = xr.Dataset({"lon_rho":(rdims,lon),"lat_rho":(rdims,lat)},
                        coords={"eta_rho":np.arange(ny),"xi_rho":np.arange(nx)})
    data = xr.DataArray(fv,dims=dims,
                        coords={d:np.arange(n) for d,n in zip(dims,fv.shape)})
    def fixed_target(src, ignored_target, method):
        assert method=="bilinear"
        return REAL_REGRIDDER(src,target,method,unmapped_to_nan=True)
    with patch.object(xe,"Regridder",fixed_target):
        old = getattr(module,"roms_regrid_"+component)(source,data).values
    sl = [slice(None),slice(None)]
    sl[axis] = slice(1,-1)
    sl = tuple(sl)
    values = {"legacy_preprocessing":old}
    for name, glon, glat, v, sdims in [
        ("native",flon,flat,fv,dims),
        ("interior_rho",lon[sl],lat[sl],adjacent(fv,axis),rdims),
    ]:
        rg = REAL_REGRIDDER(grid(glon,glat,sdims),target,"bilinear",
                             unmapped_to_nan=True)
        values[name]=rg(xr.DataArray(v,dims=sdims)).values
    assert all(v.shape==expected.shape for v in values.values())
    common = np.logical_and.reduce([np.isfinite(v) for v in values.values()])
    all_targets = np.ones(expected.shape,dtype=bool)
    return dict(rotation=rotation,component=component,
                field="quadratic" if quadratic else "affine",
                shared_finite=int(common.sum()),
                metrics={name:dict(all_targets=metrics(v,expected,all_targets),
                                   strict_interior=metrics(v,expected,interior),
                                   shared_finite=metrics(v,expected,common))
                         for name,v in values.items()})


def main():
    root=Path(sys.argv[1]).expanduser()
    code=subprocess.check_output(["git","-C",str(root),"show",
                                  PIN+":analysis/roms_regrid.py"])
    with tempfile.TemporaryDirectory(prefix="hvf004-offnode-") as tmp:
        path=Path(tmp)/"roms_regrid.py"
        path.write_bytes(code)
        spec=importlib.util.spec_from_file_location("pinned_hvf",path)
        module=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        cases=[experiment(module,r,c,q) for r in (0,30,90)
               for c in ("u","v") for q in (False,True)]
    print(json.dumps(dict(pin=PIN,numpy=np.__version__,xarray=xr.__version__,
                          xesmf=xe.__version__,esmpy=esmpy.__version__,cases=cases,
                          limitations="Synthetic scalar fields; common rectangular geographic target replaces pinned target at constructor boundary; unmapped_to_nan explicitly enabled for all methods. No production masks, vector rotation, actual grid metadata or scientific acceptance tolerance."),indent=2,allow_nan=False))


if __name__=="__main__":
    main()

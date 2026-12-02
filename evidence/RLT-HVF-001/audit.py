"""RLT-HVF-001 independent audit: equivalence, real-xESMF, mutation and research probes.
Usage: python -I audit.py <base_dir> <cand_dir>   (each holds analysis/roms_regrid.py)"""
import sys, io, tokenize, importlib.util, types, warnings, json
import numpy as np, xarray as xr
warnings.filterwarnings("ignore")
base_dir, cand_dir = sys.argv[1], sys.argv[2]

def load(d, tag):
    spec = importlib.util.spec_from_file_location(f"rr_{tag}", f"{d}/analysis/roms_regrid.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
B, C = load(base_dir, "base"), load(cand_dir, "cand")
out = {}

# --- 1. token-level diff: only STRING tokens may differ
def toks(d):
    src = open(f"{d}/analysis/roms_regrid.py").read()
    return [(t.type, t.string) for t in tokenize.generate_tokens(io.StringIO(src).readline)
            if t.type not in (tokenize.NL, tokenize.NEWLINE, tokenize.COMMENT, tokenize.INDENT, tokenize.DEDENT)]
tb, tc = toks(base_dir), toks(cand_dir)
diffs = [(a, b) for a, b in zip(tb, tc) if a != b]
out["token_count_equal"] = len(tb) == len(tc)
out["token_diffs"] = [(a[1], b[1]) for a, b in diffs]
out["only_string_tokens_differ"] = all(a[0] == tokenize.STRING and b[0] == tokenize.STRING for a, b in diffs)

# --- synthetic grids
def grid(ny, nx, rot_deg=0.0, lon0=-21.68, lat0=64.325, dx=0.05, dy=0.05, seed=None):
    j, i = np.meshgrid(np.arange(ny), np.arange(nx), indexing="ij")
    x, y = (i - nx/2)*dx, (j - ny/2)*dy
    r = np.deg2rad(rot_deg)
    xr_, yr_ = x*np.cos(r) - y*np.sin(r), x*np.sin(r) + y*np.cos(r)
    lat = lat0 + yr_/111.0
    lon = lon0 + xr_/(111.0*np.cos(np.deg2rad(lat0)))
    return xr.Dataset({"lon_rho": (("eta_rho","xi_rho"), lon), "lat_rho": (("eta_rho","xi_rho"), lat),
                       "h": (("eta_rho","xi_rho"), 10 + (i+j)%7*1.0),
                       "mask_rho": (("eta_rho","xi_rho"), ((i*3+j) % 11 > 1).astype(float))})
def field(ny, nx, dims, extra=True, coords=True, seed=0):
    rng = np.random.default_rng(seed)
    shape = (2, 3, ny, nx) if extra else (ny, nx)
    d = ("time","s_rho") + dims if extra else dims
    c = {k: np.arange(n, dtype=float) for k, n in zip(dims, (ny, nx))} if coords else {}
    return xr.DataArray(rng.normal(size=shape), dims=d, coords=c, name="f")

# --- 2. instrumented mock: capture everything handed to the constructor and the call
def run_mock(mod, fn, g, f):
    cap = {}
    def Regridder(*a, **k):
        cap["args"], cap["kwargs"] = a, k
        def call(x): cap["called_with"] = x; return x
        return call
    saved = sys.modules.get("xesmf"); sys.modules["xesmf"] = types.SimpleNamespace(Regridder=Regridder)
    try: ret = getattr(mod, fn)(g, f)
    finally:
        if saved is None: sys.modules.pop("xesmf", None)
        else: sys.modules["xesmf"] = saved
    return cap, ret
def strip_attrs(ds):
    ds = ds.copy(deep=True)
    for v in ds.variables.values(): v.attrs = {}
    return ds

cases = []
for ny, nx, rot in [(4,6,0),(386,642,0),(514,514,0),(514,514,-20),(37,53,13)]:
    g = grid(ny, nx, rot)
    cases += [("roms_regrid", g, field(ny, nx, ("eta_rho","xi_rho"))),
              ("roms_regrid", g, g["h"]),
              ("roms_regrid_u", g, field(ny, nx-1, ("eta_rho","xi_u"))),
              ("roms_regrid_v", g, field(ny-1, nx, ("eta_v","xi_rho")))]
eq = []
for fn, g, f in cases:
    cb, rb = run_mock(B, fn, g, f); cc, rc = run_mock(C, fn, g, f)
    sb, tb_, mb = cb["args"]; sc, tc_, mc = cc["args"]
    eq.append(dict(fn=fn, shape=dict(g.sizes), method_equal=(mb == mc == "bilinear") and cb["kwargs"] == cc["kwargs"] == {},
        source_identical=sb.identical(sc), target_identical_except_attrs=strip_attrs(tb_).identical(strip_attrs(tc_)),
        target_attrs_base={k: dict(tb_[k].attrs) for k in ("lon","lat")}, target_attrs_cand={k: dict(tc_[k].attrs) for k in ("lon","lat")},
        data_identical=cb["called_with"].identical(cc["called_with"]), returned_identical=rb.identical(rc),
        target_sizes=dict(tc_.sizes), src_sizes=dict(sc.sizes), data_dims=cc["called_with"].dims))
out["mock_equivalence"] = eq
out["mock_equivalence_all_ok"] = all(e["method_equal"] and e["source_identical"] and e["target_identical_except_attrs"]
                                     and e["data_identical"] and e["returned_identical"] for e in eq)

# --- 3. real xESMF (if present)
try:
    import xesmf, esmpy, cf_xarray  # noqa
    real = dict(xesmf=xesmf.__version__, esmpy=esmpy.__version__)
    res = []
    for ny, nx, rot in [(40,64,0),(64,64,-20)]:
        g = grid(ny, nx, rot)
        for fn, f in [("roms_regrid", field(ny, nx, ("eta_rho","xi_rho"))), ("roms_regrid", g["mask_rho"]),
                      ("roms_regrid_u", field(ny, nx-1, ("eta_rho","xi_u"))), ("roms_regrid_v", field(ny-1, nx, ("eta_v","xi_rho")))]:
            ob, oc = getattr(B, fn)(g, f), getattr(C, fn)(g, f)
            r = dict(fn=fn, grid=(ny,nx,rot), out_dims=oc.dims, out_shape=oc.shape,
                     values_bitwise_equal=bool(np.array_equal(ob.values, oc.values, equal_nan=True)),
                     coord_values_equal=all(np.array_equal(ob[k].values, oc[k].values) for k in ("lon","lat")),
                     base_units={k: ob[k].attrs.get("units") for k in ("lon","lat")},
                     cand_units={k: oc[k].attrs.get("units") for k in ("lon","lat")},
                     regrid_method=oc.attrs.get("regrid_method"))
            for tag, o in (("base", ob), ("cand", oc)):
                try: r[f"cf_{tag}"] = {"longitude": o.cf["longitude"].name, "latitude": o.cf["latitude"].name}
                except Exception as e: r[f"cf_{tag}"] = f"{type(e).__name__}: {e}"[:160]
            res.append(r)
    real["results"] = res; out["real_xesmf"] = real
except ImportError as e:
    out["real_xesmf"] = f"unavailable: {e}"

# --- 4. research: spacing source, length vs nominal N, endpoints
def target_of(mod, fn, g, f): return run_mock(mod, fn, g, f)[0]["args"][1]
rs = []
for ny, nx in [(386,642),(514,514),(4,6),(642,386)]:
    g = grid(ny, nx)
    t = target_of(C, "roms_regrid", g, field(ny, nx, ("eta_rho","xi_rho"), extra=False))
    gl = g.rename({"lon_rho":"lon","lat_rho":"lat"})
    rs.append(dict(eta_rho=ny, xi_rho=nx, n_lon=t.sizes["lon"], n_lat=t.sizes["lat"],
        lon_last_vs_max=float(gl.lon.max() - t.lon[-1]), lat_last_vs_max=float(gl.lat.max() - t.lat[-1]),
        lon_step_m_at_lat0=float((t.lon[1]-t.lon[0]))*111e3*np.cos(np.deg2rad(64.325)),
        lat_step_m=float(t.lat[1]-t.lat[0])*111e3))
out["spacing"] = rs
# floating-point arange: how often does np.arange(a, b, (b-a)/N) return N+1 points?
rng = np.random.default_rng(1); extra = []; tried = 0
for _ in range(200000):
    a = rng.uniform(-30, -15); b = a + rng.uniform(0.01, 5); N = int(rng.integers(2, 1200)); tried += 1
    n = len(np.arange(a, b, (b - a) / N))
    if n != N: extra.append((repr(a), repr(b), N, n))
out["arange"] = dict(trials=tried, mismatches=len(extra), lengths=sorted({e[3]-e[2] for e in extra}), examples=extra[:3])

# --- 5. staggering correspondence: u[i] sits at rho-index i+0.5 (C-grid, xi_u = xi_rho-1)
ny, nx = 3, 8
g = grid(ny, nx)
pos = np.arange(nx-1) + 0.5                       # true rho-index position of each u point
u = xr.DataArray(np.tile(pos, (ny, 1)), dims=("eta_rho","xi_u"), coords={"xi_u": np.arange(nx-1.0)})
cap, _ = run_mock(C, "roms_regrid_u", g, u)
src, data = cap["args"][0], cap["called_with"]
out["stagger_u"] = dict(grid_xi_rho_kept=int(src.sizes["xi_rho"]), data_positions=data.isel(eta_rho=0).values.tolist(),
                        paired_rho_index=list(range(src.sizes["xi_rho"])))
pos_v = np.arange(ny+3-1) + 0.5
g2 = grid(ny+3, 5)
v = xr.DataArray(np.tile(pos_v[:, None], (1, 5)), dims=("eta_v","xi_rho"), coords={"eta_v": np.arange(ny+2.0)})
cap, _ = run_mock(C, "roms_regrid_v", g2, v)
out["stagger_v"] = dict(grid_eta_rho_kept=int(cap["args"][0].sizes["eta_rho"]),
                        data_positions=cap["called_with"].isel(xi_rho=0).values.tolist())
# without explicit xi_u coordinate (typical raw ROMS output)
u_nc = xr.DataArray(np.tile(pos, (ny, 1)), dims=("eta_rho","xi_u"))
try:
    cap, _ = run_mock(C, "roms_regrid_u", g, u_nc)
    out["stagger_u_no_coord"] = cap["called_with"].isel(eta_rho=0).values.tolist()
except Exception as e:
    out["stagger_u_no_coord"] = f"{type(e).__name__}: {str(e)[:200]}"
print(json.dumps(out, indent=1, default=str))
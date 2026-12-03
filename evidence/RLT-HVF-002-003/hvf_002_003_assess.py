"""RLT-HVF-002/003 independent assessment (read-only research evidence, not a patch).

Reproduces and extends evidence/RLT-HVF-002-003/grid_contract.py @ 7531f2e against
CWorthy-ocean/hvalfjordur-recipes @ 54e3f5f (analysis/roms_regrid.py).

Run:  python -I hvf_002_003_assess.py > assessment.json
Needs: numpy, xarray, matplotlib, roms-tools (horizontal grid generation only; no downloads).
xESMF/ESMF is NOT required; coverage is computed geometrically (see limitations).
"""
import json
import math
import sys
import warnings

import numpy as np
import xarray as xr
from matplotlib.path import Path

BASELINE = "54e3f5f34db6b6acd0b8f35bceb2ef518210deb4"
RESEARCH_COMMIT = "7531f2eb5b301aa1cfbed19f07013c107716ca23"


# ---------------------------------------------------------------------------
# Three coordinate-generation contracts
# ---------------------------------------------------------------------------
def c_arange(a, b, n):            # existing roms_regrid behavior
    return np.arange(a, b, (b - a) / n)


def c_halfopen(a, b, n):          # fixed cardinality, [a, b)
    return np.linspace(a, b, num=n, endpoint=False)


def c_closed(a, b, n):            # fixed cardinality, [a, b]
    return np.linspace(a, b, num=n, endpoint=True)


CONTRACTS = {"arange": c_arange, "linspace_halfopen": c_halfopen, "linspace_closed": c_closed}


def ulp_dist(x, y):
    return int(np.max(np.abs(x - y) / np.spacing(np.maximum(np.abs(x), np.abs(y))))) if len(x) else 0


# ---------------------------------------------------------------------------
# 1. Witness + randomized experiments, with an exact predictor for arange's count
# ---------------------------------------------------------------------------
def arange_count_predicted(a, b, n):
    """numpy arange length = ceil(fl(fl(b-a) / fl(fl(b-a)/n))). Depends on fl(b-a) and n only."""
    d = b - a
    return math.ceil(d / (d / n))


def randomized(rng, trials, lo, hi):
    stats = dict(trials=trials, range=[lo, hi], arange_mismatch=0, arange_count_values=set(),
                 predictor_disagreements=0, extra_point_lt_b=0, extra_point_eq_b=0, extra_point_gt_b=0,
                 halfopen_prefix_max_ulp=0, halfopen_count_fail=0, halfopen_geometry_fail=0,
                 closed_count_fail=0, closed_endpoints_exact_fail=0, closed_monotone_fail=0)
    for _ in range(trials):
        a = rng.uniform(lo, hi)
        b = a + rng.uniform(0.01, 5)
        n = int(rng.integers(2, 1200))
        x = c_arange(a, b, n)
        stats["arange_count_values"].add(len(x) - n)
        if len(x) != n:
            stats["arange_mismatch"] += 1
            e = x[-1]
            stats["extra_point_lt_b" if e < b else "extra_point_eq_b" if e == b else "extra_point_gt_b"] += 1
        stats["predictor_disagreements"] += arange_count_predicted(a, b, n) != len(x)
        h = c_halfopen(a, b, n)
        stats["halfopen_count_fail"] += len(h) != n
        stats["halfopen_geometry_fail"] += not (np.all(np.diff(h) > 0) and h[0] == a and np.all(h < b))
        stats["halfopen_prefix_max_ulp"] = max(stats["halfopen_prefix_max_ulp"], ulp_dist(x[:n], h))
        c = c_closed(a, b, n)
        stats["closed_count_fail"] += len(c) != n
        stats["closed_endpoints_exact_fail"] += not (c[0] == a and c[-1] == b)
        stats["closed_monotone_fail"] += not np.all(np.diff(c) > 0)
    stats["arange_count_values"] = sorted(int(v) for v in stats["arange_count_values"])
    stats["arange_mismatch_rate"] = stats["arange_mismatch"] / trials
    return stats


def mismatch_by_n(rng, ns, trials_per_n=4000):
    """Mismatch is a property of (mantissa of b-a, n): rate per n over random spans."""
    out = {}
    for n in ns:
        d = rng.uniform(0.01, 5, trials_per_n)
        out[int(n)] = float(np.mean([math.ceil(di / (di / n)) != n for di in d]))
    return out


# ---------------------------------------------------------------------------
# 2. Real (regenerated) grids from the forge blueprints
# ---------------------------------------------------------------------------
BLUEPRINTS = {  # setup/*/ *.forge_blueprint.yaml @ BASELINE, domain.grid_kwargs
    "Iceland0": dict(nx=512, ny=512, size_x=1280.0, size_y=1280.0, center_lon=-25.0, center_lat=63.0, rot=-20.0),
    "Iceland1": dict(nx=512, ny=384, size_x=384.0, size_y=288.0, center_lon=-22.6, center_lat=63.55, rot=0.0),
    "Iceland2": dict(nx=512, ny=512, size_x=102.4, size_y=102.4, center_lon=-22.3, center_lat=64.39, rot=0.0),
    "Iceland3": dict(nx=640, ny=384, size_x=32.0, size_y=19.2, center_lon=-21.68, center_lat=64.325, rot=0.0),
}


def make_grid(**kw):
    from roms_tools.setup.grid import Grid
    g = object.__new__(Grid)          # horizontal grid only: no topography download
    for k, v in dict(kw, verbose=False).items():
        setattr(g, k, v)
    g._create_horizontal_grid()
    return g.ds


def domain_polygon(ds):
    lon, lat = ds.lon_rho.values, ds.lat_rho.values
    ring = np.concatenate([np.c_[lon[0, :], lat[0, :]], np.c_[lon[1:, -1], lat[1:, -1]],
                           np.c_[lon[-1, -2::-1], lat[-1, -2::-1]], np.c_[lon[-2:0:-1, 0], lat[-2:0:-1, 0]]])
    return Path(ring)


def assess_grid(name, ds, R=6371315.0):
    lon, lat = ds.lon_rho, ds.lat_rho
    a_lon, b_lon = float(lon.min()), float(lon.max())
    a_lat, b_lat = float(lat.min()), float(lat.max())
    n_xi, n_eta = ds.sizes["xi_rho"], ds.sizes["eta_rho"]
    latc = 0.5 * (a_lat + b_lat)
    m_lon = R * np.pi / 180 * np.cos(np.deg2rad(latc))
    m_lat = R * np.pi / 180
    poly = domain_polygon(ds)
    res = dict(rho_dims={"eta_rho": n_eta, "xi_rho": n_xi},
               lon_range=[a_lon, b_lon], lat_range=[a_lat, b_lat],
               lon_in_0_360=bool(0 <= a_lon and b_lon < 360),
               native_dx_m=float((1 / ds.pm).mean()), native_dy_m=float((1 / ds.pn).mean()),
               mean_angle_deg=float(np.rad2deg(ds.angle).mean()),
               lon_variation_along_eta_in_native_cells=float(
                   (lon.max("eta_rho") - lon.min("eta_rho")).max() / ((b_lon - a_lon) / (n_xi - 1))),
               pairings={})
    for pairing, (n_lon, n_lat) in {"current_lon_from_eta": (n_eta, n_xi),
                                    "aligned_lon_from_xi": (n_xi, n_eta)}.items():
        pr = {}
        for cname, f in CONTRACTS.items():
            xs, ys = f(a_lon, b_lon, n_lon), f(a_lat, b_lat, n_lat)
            X, Y = np.meshgrid(xs, ys)
            inside = poly.contains_points(np.c_[X.ravel(), Y.ravel()], radius=1e-12)
            pr[cname] = dict(n_lon=len(xs), n_lat=len(ys), requested=[n_lon, n_lat],
                             dlon_m=float(np.diff(xs).mean() * m_lon), dlat_m=float(np.diff(ys).mean() * m_lat),
                             lon_last_minus_max_m=float((xs[-1] - b_lon) * m_lon),
                             lat_last_minus_max_m=float((ys[-1] - b_lat) * m_lat),
                             target_points=int(X.size),
                             fraction_outside_domain=float(1 - inside.mean()))
        pr["linspace_halfopen"]["max_ulp_vs_arange_prefix"] = max(
            ulp_dist(c_arange(a_lon, b_lon, n_lon)[:n_lon], c_halfopen(a_lon, b_lon, n_lon)),
            ulp_dist(c_arange(a_lat, b_lat, n_lat)[:n_lat], c_halfopen(a_lat, b_lat, n_lat)))
        res["pairings"][pairing] = pr
    # Reference: roms-tools' own ROMSOutput.regrid target (spacing-driven, endpoint-inclusive)
    from roms_tools.utils import generate_coordinate_range, infer_nominal_horizontal_resolution
    hres = infer_nominal_horizontal_resolution(ds)
    xs, ys = generate_coordinate_range(a_lon, b_lon, hres), generate_coordinate_range(a_lat, b_lat, hres)
    X, Y = np.meshgrid(xs.astype(float), ys.astype(float))
    res["roms_tools_regrid_reference"] = dict(
        hres_deg=hres, n_lon=len(xs), n_lat=len(ys),
        dlon_m=float(np.diff(xs.astype(float)).mean() * m_lon), dlat_m=float(np.diff(ys.astype(float)).mean() * m_lat),
        fraction_outside_domain=float(1 - poly.contains_points(np.c_[X.ravel(), Y.ravel()]).mean()))
    return res


# ---------------------------------------------------------------------------
# 3. Validation edge cases (behavior of current code path vs candidate primitives)
# ---------------------------------------------------------------------------
def probe(f, *args):
    try:
        with warnings.catch_warnings(record=True) as w:
            warnings.simplefilter("always")
            r = f(*args)
        r = np.asarray(r)
        out = dict(ok=True, len=int(r.size), head=[float(v) for v in r[:4]],
                   strictly_increasing=bool(r.size < 2 or np.all(np.diff(r) > 0)),
                   all_finite=bool(np.all(np.isfinite(r))))
        if w:
            out["warnings"] = sorted({type(x.message).__name__ for x in w})
        return out
    except Exception as e:  # noqa: BLE001 - we record the failure mode
        return dict(ok=False, error=f"{type(e).__name__}: {str(e)[:120]}")


def edge_cases():
    one = 338.0
    cases = {
        "degenerate_a_eq_b": (one, one, 10),
        "reversed_b_lt_a": (one + 1, one, 10),
        "nan_bound": (float("nan"), one, 10),
        "inf_bound": (one, float("inf"), 10),
        "n_zero": (one, one + 1, 0),
        "n_one": (one, one + 1, 1),
        "spacing_below_ulp": (one, float(np.nextafter(one, np.inf)), 4),
        "spacing_near_ulp": (one, one + 3 * float(np.spacing(one)), 4),
    }
    out = {}
    for k, args in cases.items():
        out[k] = {c: probe(f, *args) for c, f in CONTRACTS.items()}
    # 3b. Script's precision witness also violates the half-open claim (last == b)
    a = 1.0
    b = float(np.nextafter(a, np.inf))
    h = c_halfopen(a, b, 4)
    out["script_precision_witness"] = dict(values=h.tolist(), last_equals_b=bool(h[-1] == b),
                                           half_open_holds=bool(np.all(h < b)))
    # 3c. xarray .min()/.max() skip NaN by default: NaN in lon_rho is silently ignored
    lon = xr.DataArray([[338.0, np.nan], [338.5, 339.0]], dims=("eta_rho", "xi_rho"))
    out["xarray_min_skips_nan"] = dict(min=float(lon.min()), max=float(lon.max()))
    # 3d. Downstream .sel(method='nearest') on a duplicate-valued target axis
    da = xr.DataArray(np.arange(4.0), dims="lon", coords={"lon": c_halfopen(1.0, float(np.nextafter(1.0, 2)), 4)})
    out["sel_nearest_on_duplicate_axis"] = probe(lambda: da.sel(lon=1.0, method="nearest").values)
    return out


# ---------------------------------------------------------------------------
# 4. Axis pairing under rotation (synthetic Iceland3-shaped rectangle)
# ---------------------------------------------------------------------------
def rotation_sweep():
    base = dict(BLUEPRINTS["Iceland3"])
    out = {}
    for rot in (0.0, -20.0, 45.0, 90.0):
        ds = make_grid(**dict(base, rot=rot))
        r = assess_grid(f"Iceland3_rot{rot}", ds)
        out[str(rot)] = dict(
            mean_angle_deg=r["mean_angle_deg"],
            current=r["pairings"]["current_lon_from_eta"]["linspace_halfopen"],
            aligned=r["pairings"]["aligned_lon_from_xi"]["linspace_halfopen"],
            native=[r["native_dx_m"], r["native_dy_m"]])
        for k in ("current", "aligned"):
            out[str(rot)][k] = {kk: out[str(rot)][k][kk] for kk in ("n_lon", "n_lat", "dlon_m", "dlat_m",
                                                                     "fraction_outside_domain")}
    return out


def main():
    rng = np.random.default_rng(20261202)
    witness = (-21.756094684904106, -21.608574709821195, 492)
    w = {c: len(f(*witness)) for c, f in CONTRACTS.items()}
    assert w == {"arange": 493, "linspace_halfopen": 492, "linspace_closed": 492}, w
    result = dict(
        baseline=BASELINE, research_commit=RESEARCH_COMMIT, python=sys.version.split()[0],
        numpy=np.__version__, xarray=xr.__version__,
        roms_tools=__import__("roms_tools").__version__,
        witness=dict(counts=w, arange_last=float(c_arange(*witness)[-1]), b=witness[1],
                     arange_extra_point_minus_b=float(c_arange(*witness)[-1] - witness[1]),
                     predicted_arange_count=arange_count_predicted(*witness)),
        randomized={
            "script_range_negative": randomized(rng, 200000, -30, -15),
            "roms_tools_range_0_360": randomized(rng, 200000, 320, 350),
            "latitude_range": randomized(rng, 200000, 60, 70),
        },
        mismatch_rate_by_n=mismatch_by_n(rng, [256, 384, 386, 512, 514, 640, 642, 492, 493]),
        grids={k: assess_grid(k, make_grid(**v)) for k, v in BLUEPRINTS.items()},
        rotation_sweep=rotation_sweep(),
        edge_cases=edge_cases(),
        limitations=[
            "Grids regenerated with installed roms-tools, not the production NetCDF files; blueprints record "
            "roms-tools 4.1.2.dev4 and the MATLAB-built Iceland3_grid_MAT.nc is not in the repository.",
            "Coverage is geometric point-in-polygon on the rho-point perimeter; xESMF/ESMF was not executed.",
            "Distances use a spherical metre-per-degree at the domain-centre latitude.",
        ],
    )
    print(json.dumps(result, indent=1, default=lambda o: o.item() if hasattr(o, "item") else str(o)))


if __name__ == "__main__":
    main()
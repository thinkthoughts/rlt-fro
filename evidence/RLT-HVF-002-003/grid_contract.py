"""RLT-HVF-002/003: exploratory synthetic grid probes, not a production patch.

Run: python -m pip install numpy
     python grid_contract.py
"""
import json
import numpy as np

BASELINE = "54e3f5f34db6b6acd0b8f35bceb2ef518210deb4"


def old_axis(a, b, n):
    return np.arange(a, b, (b - a) / n)


def count_axis(a, b, n):
    """Candidate half-open convention, not an accepted scientific specification."""
    return np.linspace(a, b, num=n, endpoint=False)


def axis_summary(a, b, n):
    old = old_axis(a, b, n)
    new = count_axis(a, b, n)
    return {
        "requested": n,
        "arange_count": len(old),
        "linspace_count": len(new),
        "arange_last": float(old[-1]),
        "linspace_last": float(new[-1]),
        "linspace_strictly_increasing": bool(np.all(np.diff(new) > 0)),
        "linspace_half_open": bool(np.all((new >= a) & (new < b))),
    }


def domain(nxi, neta, dx_m):
    # Synthetic axis-aligned rho grid, using nominal interior counts + 2.
    nx, ny = nxi + 2, neta + 2
    lat0, lon0 = 64.325, -21.68
    metres_per_degree = 111000.0
    lon_span = (nx - 1) * dx_m / (metres_per_degree * np.cos(np.deg2rad(lat0)))
    lat_span = (ny - 1) * dx_m / metres_per_degree
    return {
        "nominal_xi_eta": [nxi, neta],
        "synthetic_rho_xi_eta": [nx, ny],
        "native_spacing_m": dx_m,
        "current_target_spacing_m": [(nx - 1) * dx_m / ny, (ny - 1) * dx_m / nx],
        "axis_aligned_candidate_spacing_m": [(nx - 1) * dx_m / nx, (ny - 1) * dx_m / ny],
        "current_lon": axis_summary(lon0, lon0 + lon_span, ny),
        "current_lat": axis_summary(lat0, lat0 + lat_span, nx),
        "candidate_lon": axis_summary(lon0, lon0 + lon_span, nx),
        "candidate_lat": axis_summary(lat0, lat0 + lat_span, ny),
    }


def main():
    witness = (-21.756094684904106, -21.608574709821195, 492)
    assert len(old_axis(*witness)) == 493
    assert len(count_axis(*witness)) == 492
    rng = np.random.default_rng(1)
    mismatches = 0
    candidate_count_failures = 0
    candidate_geometry_failures = 0
    for _ in range(200000):
        a = rng.uniform(-30, -15)
        b = a + rng.uniform(0.01, 5)
        n = int(rng.integers(2, 1200))
        mismatches += len(old_axis(a, b, n)) != n
        x = count_axis(a, b, n)
        candidate_count_failures += len(x) != n
        candidate_geometry_failures += not (np.all(np.diff(x) > 0) and np.all((x >= a) & (x < b)))
    # Cardinality alone cannot imply strictly increasing representable coordinates.
    a = 1.0
    b = np.nextafter(a, np.inf)
    degenerate = count_axis(a, b, 4)
    print(json.dumps({
        "baseline": BASELINE,
        "numpy": np.__version__,
        "witness": axis_summary(*witness),
        "sample": {"trials": 200000, "arange_count_mismatches": int(mismatches),
                   "candidate_count_failures": int(candidate_count_failures),
                   "candidate_geometry_failures": int(candidate_geometry_failures)},
        "domains": {name: domain(*args) for name, args in {
            "Iceland0": (512, 512, 2500),
            "Iceland1": (512, 384, 750),
            "Iceland2": (512, 512, 200),
            "Iceland3": (640, 384, 50),
        }.items()},
        "precision_limit_witness": degenerate.tolist(),
        "precision_limit_strictly_increasing": bool(np.all(np.diff(degenerate) > 0)),
        "limitations": "Synthetic axis-aligned grids only; Iceland0 rotation not modeled. Actual rho dimensions and intended endpoint/resolution convention require confirmation. No xESMF or model output comparison."
    }, indent=2))


if __name__ == "__main__":
    main()

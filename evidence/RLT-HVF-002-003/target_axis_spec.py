"""RLT-HVF-002/003 proposed target-axis contract: executable reference + property checks.

Research reference only (not an upstream patch). Run: python -I target_axis_spec.py
"""
import math

import numpy as np


def target_axis(a, b, n, *, endpoint=False):
    """Return exactly ``n`` strictly increasing, finite, evenly spaced coordinates.

    Assumptions (explicit):
      A1  a, b are min/max of a finite source coordinate (degrees); the caller checks
          the source array itself is all-finite, because xarray .min()/.max() skip NaN.
      A2  No longitude wrap inside [a, b] (same 0-360 or -180-180 convention as the data).
      A3  n is the requested cardinality, chosen by the caller (axis pairing is the caller's
          scientific decision, outside this contract).
    Guarantees:
      G1  len(x) == n                         G2  x[0] == a
      G3  endpoint=False: x[-1] < b, spacing (b-a)/n      (half-open, existing semantics)
          endpoint=True : x[-1] == b, spacing (b-a)/(n-1) (closed)
      G4  strictly increasing and finite, or ValueError (never silent duplicates/NaN).
    """
    if isinstance(n, bool) or not isinstance(n, (int, np.integer)) or n < 2:
        raise ValueError(f"n must be an integer >= 2, got {n!r}")
    a, b = float(a), float(b)
    if not (math.isfinite(a) and math.isfinite(b)):
        raise ValueError(f"bounds must be finite, got ({a}, {b})")
    if not b > a:
        raise ValueError(f"need b > a, got ({a}, {b})")
    x = np.linspace(a, b, num=int(n), endpoint=endpoint)
    if not (np.all(np.isfinite(x)) and np.all(np.diff(x) > 0) and (endpoint or x[-1] < b)):
        raise ValueError(f"spacing {(b - a) / (n - endpoint)!r} is not representable between {a} and {b}")
    return x


def _raises(*args, **kw):
    try:
        target_axis(*args, **kw)
    except ValueError:
        return True
    return False


def main():
    w = (-21.756094684904106, -21.608574709821195, 492)
    assert len(np.arange(w[0], w[1], (w[1] - w[0]) / w[2])) == 493          # existing defect
    for ep in (False, True):
        x = target_axis(*w, endpoint=ep)
        assert len(x) == 492 and x[0] == w[0] and (x[-1] == w[1] if ep else x[-1] < w[1])
    rng = np.random.default_rng(42)
    for _ in range(100000):
        a = rng.uniform(-30, 360)
        b = a + rng.uniform(1e-3, 30)
        n = int(rng.integers(2, 2000))
        for ep in (False, True):
            x = target_axis(a, b, n, endpoint=ep)
            assert len(x) == n and x[0] == a and np.all(np.diff(x) > 0)
            assert (x[-1] == b) if ep else (x[-1] < b)
    one = 338.0
    rejected = {
        "a == b": _raises(one, one, 10),
        "b < a": _raises(one + 1, one, 10),
        "nan": _raises(float("nan"), one, 10),
        "inf": _raises(one, float("inf"), 10),
        "n = 0": _raises(one, one + 1, 0),
        "n = 1": _raises(one, one + 1, 1),
        "n = 2.0 (float)": _raises(one, one + 1, 2.0),
        "below ulp": _raises(one, float(np.nextafter(one, np.inf)), 4),
        "near ulp, half-open": _raises(one, one + 3 * float(np.spacing(one)), 4),
        "script precision witness": _raises(1.0, float(np.nextafter(1.0, 2.0)), 4),
    }
    assert all(rejected.values()), rejected
    print({"properties": "100000 random cases x 2 endpoint modes: G1-G4 hold", "rejected": rejected})


if __name__ == "__main__":
    main()
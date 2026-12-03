# RLT-HVF-002/003: grid resolution and coordinate cardinality — independent assessment

| | |
|---|---|
| Research commit | `thinkthoughts/rlt-fro@7531f2eb5b301aa1cfbed19f07013c107716ca23` |
| Research script | `evidence/RLT-HVF-002-003/grid_contract.py` |
| Upstream baseline | `CWorthy-ocean/hvalfjordur-recipes@54e3f5f34db6b6acd0b8f35bceb2ef518210deb4` (still upstream `main`) |
| Object under study | `analysis/roms_regrid.py` (`roms_regrid`, `roms_regrid_u`, `roms_regrid_v`) |
| Environment | Python 3.13, NumPy 2.3.5, xarray 2026.9.0, roms-tools 5.4.0 (horizontal grid generation only) |
| Scope | Read-only. Both clones remain clean at the pinned commits; no commits, pushes, issues or PR changes. |

Evidence files in this folder: `hvf_002_003_assess.py` → `assessment.json`; `target_axis_spec.py` (reference contract + property checks); `grid_contract_output.json` (the research script's own output).

---

## Summary

1. **Confirmed defect (low severity):** `np.arange(a, b, (b-a)/n)` returns `n` or `n+1` points, never anything else. The count is predicted exactly by `ceil(fl(d / fl(d/n)))` with `d = fl(b-a)` (0 disagreements in 600,000 trials). The extra point sits at ≈`b`, and in about half of mismatches it lies *beyond* `b`.
2. **Manifestation on the real grids is unconfirmed.** Regenerated Iceland0–3 grids give exact counts. The 514-point axes (Iceland0, Iceland2) were immune in every sample; the 386- and 642-point axes (Iceland1, Iceland3) mismatch in 5–8 % of ulp-level perturbations of their bounds, so the production grid files (older roms-tools, plus a MATLAB-built Iceland3 grid absent from the repo) decide it.
3. **The naive fix regresses failure behaviour.** Today, degenerate or nonfinite bounds raise (by accident). A bare `np.linspace` replacement returns silent constant or NaN axes. Any fix needs explicit guards.
4. **Axis pairing (lon ← `len(eta_rho)`, lat ← `len(xi_rho)`) is a probable defect needing maintainer confirmation.** On rotation-free rectangular grids it produces anisotropic targets (Iceland3: 83 m × 30 m against a 50 m native grid); the aligned pairing reproduces Iceland3's native spacing within 0.2 %. Among the actual call sites it only affects the MATLAB-built Iceland3 grid, which is used for map plots.
5. **Smallest defensible upstream change:** fixed-cardinality, half-open `linspace` through one small validated helper, existing axis pairing kept, stacked on PR #3 (which edits the same six lines).

---

## 1. Independent execution of the research script

`python -I grid_contract.py` ran cleanly (exit 0, ~4 s). Output: `grid_contract_output.json`.

| Item | Script result | Independent result |
|---|---|---|
| Witness `(-21.756094684904106, -21.608574709821195, 492)` | arange 493, linspace 492 | Reproduced: 493 / 492 / 492 (arange / half-open / closed) |
| Randomized, 200,000 trials, `a ∈ [-30,-15]` | 9,858 mismatches (4.93 %) | 9,945 (4.97 %) with a different seed; same conclusion |
| Candidate count / geometry failures | 0 / 0 | 0 / 0 |
| Synthetic domain spacings (Iceland3, current pairing) | 83.03 m × 29.98 m | 83.29 m × 30.05 m on the regenerated roms-tools grid; agreement within 0.3 % |

**Corrections to the script's claims**

- **C1. The precision-limit witness breaks half-openness too.** For `a = 1.0`, `b = nextafter(a)`, `n = 4`, the half-open `linspace` returns `[1, 1, 1, 1+ulp]`. The last value **equals `b`**. The script reports only the monotonicity failure.
- **C2. `linspace` is sometimes the less representable of the two.** At `a = 338`, `b = a + 3·ulp`, `n = 4`, `arange` gives 4 strictly increasing values while half-open `linspace` repeats one. Neither primitive guarantees representability; only a post-check does.
- **C3. The witness uses negative longitudes; roms-tools grids store longitude in [0, 360)** (Iceland grids ≈ 320–353°E). Re-running at the roms-tools magnitude (`a ∈ [320, 350]`) gives the same rate, 4.96 %. The conclusion transfers.
- **C4. Iceland0 rotation is modelled here** (section 6), which closes the script's stated limitation.

## 2. Counterexample and randomized experiments: mathematical characterization

NumPy sizes `arange` as `ceil((stop − start)/step)`. With `d = fl(b − a)` and `s = fl(d/n)`:

> **count = n + [fl(d / s) > n]** ∈ {n, n+1}

- **Exact predictor:** 0 disagreements across 600,000 trials in three magnitude bands (negative longitude, 0–360 longitude, latitude).
- **Scale invariance:** the defect depends only on the mantissa of `d` and on `n`, not on `a`. It cannot produce `n−1`.
- **The extra point lies outside [a, b] in about half of mismatches.** Over the three bands: 14,793 points below `b`, 14,884 above `b`, 10 equal to `b`. NumPy fills `arange` with `start + i·Δ`, where `Δ = (start+step) − start`, so the rounding compounds with `i`.

**Dependence on n.** The rate depends only on the odd part of `n`:

| n | 3, 5, 9, 17, 33, 65, 129, 257, 1025 (2^k+1) | 384, 512, 640 | 514 | 386 | 642 | 7 | 13 | 255 |
|---|---|---|---|---|---|---|---|---|
| mismatch rate | 0 | 0 | 0 | 5.2 % | 1.3 % | 9.2 % | 7.6 % | 14.1 % |

The zero rate for `n = 2^j·(2^k+1)` is an **empirical observation**: it held in up to 400,000 samples per `n`, but it has no proof here.

**Prefix agreement.** On the first `n` points, half-open `linspace` and `arange` differ by at most 1,190 ulps (≈ 4×10⁻¹² degrees, sub-millimetre). Replacing one with the other therefore preserves values for every practical purpose, but the arrays are not bit-identical.

## 3. Nominal versus actual rho-grid dimensions

Sources: forge blueprints `setup/Iceland{0..3}/*.forge_blueprint.yaml` (`domain.grid_kwargs`), `setup/README.md`, and roms-tools `Grid.from_file` (`grid.nx = ds.sizes["xi_rho"] - 2`, `grid.ny = ds.sizes["eta_rho"] - 2`; roms-tools 5.4.0 `setup/grid.py:826–827`). Grids were regenerated with roms-tools' own horizontal-grid routine.

| Domain | Nominal nx × ny | Actual `xi_rho × eta_rho` | Δx native | rot | lon range (°E) | Used by `roms_regrid` call sites? |
|---|---|---|---|---|---|---|
| Iceland0 | 512 × 512 | 514 × 514 | 2,495.8 m | −20° | 320.69–352.95 | No |
| Iceland1 | 512 × 384 | 514 × 386 | 749.9 m | 0° | 333.34–341.46 | No |
| Iceland2 | 512 × 512 | 514 × 514 | 200.0 m | 0° | 336.61–338.79 | Yes (`sf6_model`; `bgc_analysis` via `Iceland2_NEW…grid.nc`) |
| Iceland3 | 640 × 384 | 642 × 386 | 50.0 m | 0° | 337.99–338.65 | Only as MATLAB `Iceland3_grid_MAT.nc` (`site_description`, `sf6_observations`); dimensions of that file unverified |

**Confirmed:** rho dimensions = nominal + 2 on both axes, and longitudes lie in [0, 360) for roms-tools grids.

**Caveat:** the blueprints record roms-tools `4.1.2.dev4+g983245d79`, so last-bit differences in `lon_rho`/`lat_rho` against these regenerated grids are possible, and those bits decide whether the count defect fires.

**Regenerated-grid counts:** `arange` returns exactly the requested count on all four domains in both pairings. Under random ±2,000-ulp perturbations of the bounds, the mismatch rates are:

| Axis | Rate |
|---|---|
| Iceland1 lon/386 | 5.4 % |
| Iceland3 lat/642 | 6.1 % |
| Iceland3 lon/642 (aligned pairing) | 7.7 % |
| 514-point axes | 0 % |

## 4. Notebooks that call `roms_regrid`

Eight notebooks import `roms_regrid` (a ninth, `setup/Iceland2/passive_tracer_setup.ipynb`, has the import commented out). Only four call it; the others use roms-tools `ROMSOutput.regrid`, which has its own target contract. `roms_regrid_u` and `roms_regrid_v` have **no call sites** at the baseline.

| Notebook | Calls | Grid | Downstream use and implicit assumptions |
|---|---|---|---|
| `sf6_model` (cells 9, 14, 15, 17, 18) | `roms_regrid(grid, dye)`, `roms_regrid(grid, mask_rho)` | `Iceland2_grid.nc` (514×514) | `.sel(lat=…, method='nearest').sel(lon=…, method='nearest')` at observation points with lon shifted `+360`; `mask.lon/lat` for `contourf`. **Assumes:** unique, monotone axes; 0–360 longitudes; observation points inside the domain. |
| `bgc_analysis` (cell 16) | `h`, `mask_rho` | `Iceland2_NEW_customriver…grid.nc` (514×514) | Map `contourf(h.lon, h.lat, h)` and `mask.where(mask != 1)`. **Assumes:** plotting axes only. |
| `site_description` (cell 5) | `h`, `mask_rho` | MATLAB `Iceland3_grid_MAT.nc` | Site map. **Assumes:** plotting axes only. |
| `sf6_observations` (cells 6, 14) | `mask_rho` | MATLAB `Iceland3_grid_MAT.nc` | Mask for plotting. |

**Assumptions the call sites never state:**

- **Target dimensions:** no caller checks `len(lon)` or `len(lat)`; any count is accepted.
- **Spacing:** no caller relies on a specific spacing; nearest-neighbour sampling silently absorbs it.
- **Endpoints:** no caller relies on `lon_max`/`lat_max` being present.
- **Axis uniqueness:** `.sel(method='nearest')` needs unique, monotone axes. A duplicate-valued axis raises `InvalidIndexError: Reindexing only valid with uniquely valued Index objects` (verified).
- **Unmapped points:** xESMF 0.9.2 (source read, `frontend.py:415–419`) fills target points outside the source domain with **0** when the target dataset has no mask and `unmapped_to_nan` is left at its default. `roms_regrid` meets both conditions. Out-of-domain target cells therefore read as depth 0 m, land (mask 0) and dye 0. This finding comes from reading the source; xESMF/ESMF was not executed.

## 5. Three coordinate-generation contracts

Measured on the regenerated grids; distances use the spherical metres-per-degree value at the centre latitude.

| | `arange` (existing) | `linspace`, half-open | `linspace`, closed |
|---|---|---|---|
| Count | n or n+1 (rounding-dependent) | exactly n | exactly n |
| First point | a | a (exact) | a (exact) |
| Last point | ≈ b − h, or ≈ b (sometimes > b) | a + (n−1)(b−a)/n < b | b (exact) |
| Spacing | ≈ (b−a)/n | (b−a)/n | (b−a)/(n−1) |
| Values vs existing | — | ≤ 1,190 ulp (sub-mm) | interior shift i·h/(n−1), up to one full cell at the far edge |
| Edge symmetry | min sampled; strip of width h at max unsampled | same as existing | both bbox edges sampled |
| Out-of-domain share, Iceland3 (current pairing) | 0.61 % | 0.61 % | 1.02 % |
| Out-of-domain share, Iceland2 | 2.11 % | 2.11 % | 2.49 % |
| Degenerate `a == b` | raises `ZeroDivisionError` | **silent** constant axis | **silent** constant axis |
| NaN or inf bound | raises `ValueError` | **silent** NaN/inf axis | **silent** NaN/inf axis |
| `n = 0` | raises | silent empty axis | silent empty axis |

**Reading:**

- **Half-open `linspace`** is the behaviour-preserving repair: same first point, same spacing, same intended count.
- **Closed `linspace`** is a semantic change. It moves points by up to one target cell, which can change which observation cell `.sel(method='nearest')` picks. It also adds an edge row and column that are mostly outside curvilinear domains: those cells receive 0 under the xESMF default.
- **A fourth option for maintainers:** cell-centred, `a + (i + ½)(b−a)/n`, is symmetric and stays strictly inside the bounding box.
- **For reference:** roms-tools' own `ROMSOutput.regrid` follows a fourth convention again. It is spacing-driven, endpoint-inclusive and snapped to integer degrees. On Iceland3 it uses 1,929 × 965 points, 50 m × 115 m spacing, and 94 % of the target lies outside the domain.

## 6. Rectangular and rotated grids

The sweep uses an Iceland3-shaped grid (642 × 386 rho points, 50 m native) at four rotations. Spacings are in metres, half-open contract.

| rot | Current pairing (lon←eta, lat←xi) | Aligned pairing (lon←xi, lat←eta) | Out of domain |
|---|---|---|---|
| 0° | 83.3 × 30.0 | **50.1 × 50.0** | 0.6 % |
| −20° | 95.1 × 45.3 | 57.2 × 75.3 | 42 % |
| 45° | 94.0 × 56.5 | 56.5 × 94.0 | 53 % |
| 90° | **50.1 × 49.9** | 30.1 × 83.1 | 0.7 % |

On the blueprint grids:

| Grid | Current pairing | Aligned pairing | Out of domain |
|---|---|---|---|
| Iceland1 (750 m native) | 1,044 × 573 m | 784 × 762 m | — |
| Iceland0 (−20°, square) | identical in both pairings | identical in both pairings | 37.7 % (bbox target) |

**Reading:**

- **Which pairing is right depends on rotation.** Pairing counts with index-space dimensions is meaningful only when the grid axes line up with longitude and latitude: the aligned pairing at 0°, the current pairing at 90°.
- **At intermediate rotations neither pairing matches native resolution,** and a bounding-box target spends 40–55 % of its points outside the domain.
- **A rotation-invariant contract is spacing-driven:** choose Δ in metres, then n = ceil(extent / Δ). That is what roms-tools does.
- **The three rotation-free blueprint grids (Iceland1–3)** have angle 0 and nearly meridional `xi = const` columns (Iceland3: longitude varies by 2 native cells along a column). For them the aligned pairing is the one consistent with native resolution.

## 7. Is the axis reversal demonstrably incorrect?

**Demonstrated:**

- On rotation-free rectangular grids the current pairing yields anisotropic targets, inconsistent with the native grid: Iceland3 along-fjord (E–W) spacing is 1.67× coarser than native, and N–S spacing 1.66× finer.
- The aligned pairing reproduces native Δx and Δy within 0.2 % on Iceland3, 1.5 % on Iceland2 and 2–5 % on Iceland1, where a larger domain lets meridian convergence widen the bounding box.
- roms-tools' own regridder targets native resolution.
- The `step = span / len(dim)` idiom indicates that the author intended the native count.

**Still open:**

- The target resolution of a diagnostic regrid is an analysis choice, and bilinear regridding is valid at any target resolution.
- The code documents no intended resolution.
- On the square grids behind most call sites (Iceland2, 514 × 514) the two pairings are identical, so those results are unaffected.
- The MATLAB Iceland3 grid's dimensions and orientation are unverified.

**Classification:** probable defect that needs **maintainer clarification**. Its demonstrable effect at the baseline is confined to plots built on the MATLAB Iceland3 grid. It belongs in a separate issue or question, outside the cardinality fix.

## 8. Minimum validation requirements

Executable reference: `target_axis_spec.py`. The G1–G4 guarantees held on 100,000 random cases × 2 endpoint modes, and every edge case below was rejected.

| Requirement | Why (evidence) |
|---|---|
| **V1.** `n` is an integer ≥ 2 | `n = 0` gives a `ZeroDivisionError` today and a silent empty axis after a bare `linspace` swap; `n = 1` leaves spacing undefined |
| **V2.** The source `lon_rho`/`lat_rho` arrays are all finite (check the arrays, not just min/max) | xarray `.min()`/`.max()` skip NaN by default, so `[[338, NaN], [338.5, 339]]` → (338, 339) silently |
| **V3.** Bounds are finite | NaN or inf gives `ValueError` under `arange` today and silent NaN/inf axes under `linspace` |
| **V4.** `b > a` strictly | `a == b` gives `ZeroDivisionError` today and a silent constant axis under `linspace` |
| **V5.** Post-check: strictly increasing, all finite, and for half-open `x[-1] < b` | Neither primitive guarantees representability (C1, C2); duplicate axes break `.sel(method='nearest')` |
| **V6.** (Assumption, documented) no longitude wrap within [a, b]; the same 0–360 convention as the observations | roms-tools grids are 0–360; notebooks add `+360` to observations; the MATLAB grid's convention is unverified |

---

## Classification

| ID | Finding | Class | Evidence |
|---|---|---|---|
| D1 | `arange` cardinality is n or n+1, set by rounding | **Confirmed defect** (low impact: one extra edge row or column) | Witness; exact predictor over 600k trials |
| D1a | The extra point can lie outside the source bounding box | **Confirmed** (consequence of D1) | ~50 % of mismatches have the extra point above `b` |
| D1b | D1 fires on the production Iceland1/Iceland3 grid files | **Unconfirmed** (needs the files) | 0 on regenerated grids; 5–8 % under ulp perturbation |
| R1 | A bare `linspace` swap converts loud failures into silent ones | **Requirement on any fix** | Edge-case table, section 5 |
| C1, C2 | Research-script half-open and representability claims | **Corrections to the research record** | Section 1 |
| Q1 | Axis pairing lon←eta, lat←xi | **Interpretation; maintainer clarification** | Sections 6–7 |
| Q2 | Endpoint convention (half-open, closed or cell-centred) | **Interpretation** | Section 5 |
| Q3 | Count-driven vs spacing-driven target for rotated grids | **Interpretation** | Section 6 |
| Q4 | Out-of-domain target cells filled with 0 (xESMF default) | **Interpretation**, source-read only | Section 4 |
| Q5 | `roms_regrid_u/v` `+0.5` index shift vs ROMS staggering | **Open, out of scope**; functions are uncalled | Section 4 |

## Recommendation: smallest defensible upstream contribution

**What to change.** One private helper in `analysis/roms_regrid.py`, used by all three functions in place of the six `np.arange` calls. It keeps:

- the current axis pairing;
- half-open semantics: first point and spacing stay the same, values agree within ≤ 1,190 ulps;
- loud failure on bad input (V1–V5):

```python
def _target_axis(vmin, vmax, n):
    vmin, vmax = float(vmin), float(vmax)
    if n < 2 or not (np.isfinite(vmin) and np.isfinite(vmax) and vmax > vmin):
        raise ValueError(f"cannot build a target axis from ({vmin}, {vmax}, n={n})")
    axis = np.linspace(vmin, vmax, num=n, endpoint=False)
    if not (np.all(np.diff(axis) > 0) and axis[-1] < vmax):
        raise ValueError("target spacing is not representable")
    return axis
```

**Also include:**

- **A regression test** in the style of PR #3 (mock xESMF; no ESMF needed). It should build a synthetic grid whose lon bounds are the witness values with `len(eta_rho) = 492`, then assert `len(ds_out.lon) == 492`. It fails at baseline (493) and passes with the helper. Add one test per V-requirement.
- **A V2 array-finiteness check** at the top of each function, or a documented assumption instead (the reviewer's call).

**Sequencing.** PR #3 (`rlt-hvf-001`, `0318f15`) edits the same six lines, because the unit strings share them. Stack this change on PR #3, or wait for it to merge, to avoid a textual conflict.

**Keep out of this PR and raise separately as questions:**

- Q1, axis pairing. Changing it alters the output shape and resolution of existing figures.
- Q2, endpoint convention.
- Q4, `unmapped_to_nan`. It changes values from 0 to NaN.
- Q5, u/v staggering.

## Limitations

- Grids were regenerated with roms-tools 5.4.0. The production NetCDF files and the MATLAB-built `Iceland3_grid_MAT.nc` were unavailable, so D1b stays open.
- xESMF/ESMF is absent from pip. Coverage is geometric (point-in-polygon on the rho-point perimeter), and the 0-fill behaviour comes from reading xESMF 0.9.2 source.
- The `2^k+1` immunity pattern is empirical.
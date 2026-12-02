I'll pin the candidate, diff it against its baseline, run the metadata test against both implementations, and then work through the research questions. This audit is read-only.

## RLT-HVF-001: independent adversarial verification

### Verdict: **PASS** at `0318f158b3bbd0c29a57e7b9b09caeed6af98936`

The production correction is exact and limited to metadata. It is covered by a regression test that fails on the original code and passes on the candidate. Two problems with how the test is run (findings T1 and T2 below) should go into the PR description. Neither changes the verdict on the correction itself.

I made no commits or pushes, opened no issues and submitted no PRs. The clone is clean at the candidate commit.

### 1. Pinning and baseline

- **Candidate:** `0318f15` (adds the test), whose parent is `2cd98ca` (the units fix), whose parent is `54e3f5f`.
- **Baseline:** `54e3f5f`. It is both the merge-base and the current `CWorthy-ocean/hvalfjordur-recipes` `main`.
- **Original source:** at the baseline, `analysis/roms_regrid.py` is blob `bfa8530c…`, which matches the blob you gave. The candidate's blob is `1c1cc6de…`.
- **Other upstream branches:** every upstream branch carries the same `bfa8530c` blob. The candidate merges cleanly with the active branch `iceland2-10min-velocity`.

### 2. Scope of the production change

A token-level comparison of the two versions shows the same number of tokens. Only six string tokens differ, and each is an exact swap of `degrees_north` and `degrees_east`, two per function. The diff touches only `analysis/roms_regrid.py`, plus the new file `tests/test_roms_regrid_metadata.py`.

### 3. CF and xESMF requirements

- **CF conventions:**&#x20;
  - The recommended unit of longitude is degrees_east. [cfconventions](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.0/build/ch04s02.html)
  - The recommended unit of latitude is degrees_north. [cfconventions](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.1/build/ch04.html)
  - CF says software should recognise a longitude coordinate by a string match between the given unit and one of the acceptable forms of degrees_east. [cfconventions](https://cfconventions.org/Data/cf-conventions/cf-conventions-1.0/build/ch04s02.html)

  The candidate's values are the CF-recommended ones.
- **xESMF:** in xESMF 0.9.2, `_get_lon_lat` first looks for variables literally named `lon` and `lat`. It only falls back to cf-xarray when those names are absent. Because these targets are named `lon` and `lat`, xESMF never reads the units when building the regridding weights, so the weights are the same either way. xESMF then copies the target coordinates, attributes included, onto its output. So the original bug was in the output's metadata, not in the regridded values.

### 4. The regression test on both implementations

| Environment                                        | Original (`bfa8530c`)                          | Candidate (`1c1cc6de`)                                |
| -------------------------------------------------- | ---------------------------------------------- | ----------------------------------------------------- |
| pip: xarray 2026.9, numpy 2.5, scipy, xESMF absent | 3 failed (`'degrees_north' == 'degrees_east'`) | 3 passed                                              |
| conda-forge: xESMF 0.9.2 / ESMF 8.9.1              | 3 failed                                       | 3 passed                                              |
| pip **without scipy**                              | —                                              | **1 passed, 2 failed** (`ModuleNotFoundError: scipy`) |

### 5. Coverage of all three functions

Line coverage of `roms_regrid.py` is 100%, and each function is called exactly once. The staggered preprocessing for u and v (the `.interp`, `.rename` and `.isel` steps) runs during the test, but the test only checks metadata.

The mutation results show what the test actually catches:

| Mutant                                                    | Result                                |
| --------------------------------------------------------- | ------------------------------------- |
| Only `roms_regrid` fixed (u and v left as original)       | **caught**: u and v fail              |
| Units removed                                             | **caught**: 3 fail                    |
| `degree_east`, which CF also accepts                      | 3 fail (the test is stricter than CF) |
| u staggering removed or sign flipped; v slice removed     | missed                                |
| Method changed to `conservative`                          | missed                                |
| lon spacing taken from `xi_rho`; lon values shifted by +1 | missed                                |

### 6. Everything else unchanged

I checked this independently with an instrumented mock across 20 cases: all three functions, grid shapes 4×6, 386×642, 514×514 (with rotation 0° and −20°) and 37×53, and data with and without extra `time`/`s_rho` dimensions.

- **What was compared:** the source grid, the target coordinate values and dimensions, the method (`bilinear`, no keyword arguments), the data passed to the regridder, and the returned object.
- **Result:** with attributes stripped, every compared item is identical between original and candidate.

With real xESMF across 8 cases, the output values are bitwise identical, coordinate values are equal, and the output dimensions are the same.

### 7. Is the mocked constructor enough?

**Yes, for this narrow contract.** The units are decided entirely before the constructor is called, and xESMF passes them through to the output unchanged. With real xESMF I tested the returned coordinates directly:

- **Original:** output `lon.units = degrees_north`, and `cf_xarray` resolves `.cf['longitude']` to the **`lat`** variable. That is a concrete downstream consequence of the bug.
- **Candidate:** `.cf['longitude']` resolves to `lon` and `.cf['latitude']` to `lat`.

### 8. Test placement and dependencies

- **T1 (new convention):** this is the repository's first `tests/` directory and first pytest test. No CI runs it; `deploy.yml` only builds the docs. The upstream branches keep checks as standalone scripts, for example `setup/check_nest_bracketing.py`.
- **T2 (undeclared dependencies):** the test needs pytest, numpy, xarray **and scipy**. `requirements.txt` lists only the docs tools. Without scipy, the u and v cases fail on the candidate for a reason unrelated to the fix.

Suggestion: state the run command and its requirements in the PR description, and leave it to the maintainers whether to adopt the `tests/` layout.

### Research questions (production code untouched)

**R1 and R2, spacing taken from the swapped dimension. Confirmed behaviour; whether it is a defect is a hypothesis.** The number of longitude points comes from `len(eta_rho)` and the number of latitude points from `len(xi_rho)`. Iceland1–3 have `rot: 0`, so xi runs east–west. For an Iceland3-shaped grid (386×642, native spacing 50 m) the target comes out at about **83 m in longitude and 30 m in latitude**: coarser than native east–west, finer north–south. Square grids such as Iceland2 (514×514) come out at about 50 m in both directions. Whether this was intended is a question for the authors.

**R3, output size and endpoints. Confirmed.** `np.arange(min, max, (max−min)/N)` excludes `max`, so the target stops one step short of the eastern and northern edges. Because of floating-point rounding it also returns **N+1** points in 9,858 of 200,000 random trials (4.9%). Example: `a=-21.756094684904106, b=-21.608574709821195, N=492` gives 493 points. The output always has shape (lat, lon) with sizes of about (`xi`, `eta`).

**R4, matching u and v points to rho points. Confirmed under the standard ROMS C-grid convention (`u[i]` lies between `rho[i]` and `rho[i+1]`).**

- **What I did:** set each u value to its true rho-index position, `i+0.5`.
- **What the function produced:** at rho columns 0–6 it placed the values `[1, 2, 3, 4, 5, 6, NaN]`, so every value is shifted **one full rho cell** east and the last column is NaN. v shows the same pattern with a one-cell northward shift. The same happens when `xi_u` has no coordinate values, which is typical of raw ROMS output.
- **Likely fix:** interpolate at `xi_u − 0.5`, or keep rho columns 1…L−1. This needs confirming against the authors' own output conventions.
- **Impact:** `roms_regrid_u` and `roms_regrid_v` have **no callers** anywhere in this repository, so the defect is latent.

**Scientific interpretation questions for the authors:**

- Regridding grid-relative u and v onto lon/lat without rotating them by `angle` matters for Iceland0, which has `rot: −20`.
- Bilinear interpolation of `mask_rho` produces fractional mask values.

### Limitations

- I used synthetic, analytically generated grids, not the Anvil grid files.
- xESMF behaviour was verified for version 0.9.2 only.
- The C-grid convention used in R4 is the standard ROMS one; I did not check it against this project's actual output files.
- The CF citations come from the CF 1.0 and 1.1 texts; later versions keep the same recommended units.

### [C]Worthy AI policy, relevant to a later PR

- **Disclosure:** the policy asks for one line in the PR description, in the form "AI disclosure: none" or "AI disclosure: \<tool>; \<what it did>". It also asks you to remove AI trailers such as `Co-authored-by` from commits before pushing. Both candidate commits are already free of AI trailers.
- **Accountability:** the contributor must be able to explain the change and check that results are scientifically sensible. Tests must be able to fail if the code is wrong; the baseline failures in item 4 show this.
- **Human-written discussion:** replies and review discussion must be written by a person. AI output shared in a reply should be quoted, with its source and the contributor's own view added.

### Reproduction

bash

```bash
git clone https://github.com/thinkthoughts/hvalfjordur-recipes.git repo
git -C repo checkout 0318f158b3bbd0c29a57e7b9b09caeed6af98936
for t in base cand; do mkdir -p $t/analysis $t/tests
  git -C repo show 0318f15:tests/test_roms_regrid_metadata.py > $t/tests/test_roms_regrid_metadata.py; done
git -C repo show 54e3f5f:analysis/roms_regrid.py > base/analysis/roms_regrid.py   # blob bfa8530c
git -C repo show 0318f15:analysis/roms_regrid.py > cand/analysis/roms_regrid.py   # blob 1c1cc6de
pip install xarray numpy scipy pytest cf_xarray     # real xESMF: micromamba create -c conda-forge xesmf
(cd base && python -m pytest -q -rf tests)   # expect 3 failed
(cd cand && python -m pytest -q -rf tests)   # expect 3 passed
python -I scripts/audit.py $PWD/base $PWD/cand    # sections 2, 6, 7 and R1–R4
python -I scripts/mutants.py cand/analysis/roms_regrid.py <mutant> > mut/analysis/roms_regrid.py
```

I've attached `audit.py` and `mutants.py`.

Sources:

- [\[C\]Worthy AI policy](https://github.com/CWorthy-ocean/.github/blob/main/AI_POLICY.md)
- xESMF 0.9.2 source: `xesmf/frontend.py`, `_get_lon_lat` and the output-coordinate handling in `Regridder.__init__`
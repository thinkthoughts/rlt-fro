# RT-6G.1 — Polar source-subdomain correspondence

Observed 2026-12-03. Submitted [PR #751](https://github.com/CWorthy-ocean/roms-tools/pull/751), open, non-draft, unmerged, no issue or inline review comments at observation.

Baseline: ede4fe6282c501e0b7d13dcc86b4b10e09609f47
Verified candidate: e327edd7f21ce31cd047a1e305476640db5a27d4
Submitted: 12d0542583de36c280404c88fbddcdc25c5746d8
Five-correction control: 3cee10f0e617bd6dae0a5b5f638de36a6a481ea4
Six-correction treatment: 4ef0d2a7e34fdc6d8bc8b03a0eeb8b4ac14e51b6

Operator-executed VPS checks: archive checksum matched recorded digest, input manifest and bundle checks passed. Candidate 24 tests passed per mode, 20 expected baseline failures and four controls; polar study and 14 negative controls passed. Study reports 208 cases, 32 baseline failures, zero candidate failures, 160 completed baseline cases preserved byte-for-byte.

Original runner exited 1 twice: fetch into checked-out branch; then unsupported merge-tree --write-tree on Git 2.34.1 (exit 128, misclassified as conflict). Detached baseline clone and independent ordinary merges established all five pairwise merges clean. Incremental patch comparison exit 0. Original runner did not complete its final integration gate or produce a verified final RESULTS manifest; independent checks supplement rather than replace that record.

Expanded eager treatment 206 passed/3 skipped. Initial expanded Dask treatment 194 passed/12 failed/3 skipped (temp_unique core-dimension multiple chunks). Controlled A/B single test 1/1 each; analysis module 29 passed/2 skipped each; expanded control 182 passed/3 skipped and treatment 206 passed/3 skipped, both exit 0. Original failure not reproduced; cause unresolved.

Independent multidimensional probe initially asserted exactly 360 columns, incorrectly excluding periodic buffer points. Revised probe requires unique numerical coordinates, strict ordering, full physical meridian coverage and exact data/mask/time/depth correspondence. All 16 cases pass per isolated and integrated tree (32 total), both poles, longitude conventions, eager/Dask, and lateral rechunking options. 363 numerical coordinates represent 360 meridians in these fixtures. Supplementary manifest 14/14 files OK; failed observations retained. Submission tree comparison exit 0, Ruff lint and format passed, clean worktree.

Scope: synthetic topography and shared subdomain-selection data, not every forcing class end-to-end or production grids. Conflicting source endpoints, exact-pole conventions, geographic interpolation and unique-unsorted input policy remain unresolved. No full upstream CI or maintainer acceptance asserted.

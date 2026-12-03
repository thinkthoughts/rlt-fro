# RT-6E.1A.1 — Non-horizontal variable correspondence

Observed December 3, 2026. Independent RLT-FRO research; no affiliation or endorsement implied.

- Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
- Original candidate: `e445bef14824226f347b84f2e8bed1d56b5ac104`.
- Corrected and replayed: `7b83867dcef3a8f83c5e3faaad9edac1bfc35e26`.
- Submitted formatted successor: `fb76e3fba8c996acaf5352aa56f88553416f4329`.
- Local composition with RT-6D: `7b8687fa05e641aaff04ee1cf91a24f5eceb89fe`.
- [Upstream PR #745](https://github.com/CWorthy-ocean/roms-tools/pull/745): open, non-draft, unmerged, zero issue and inline review comments at observation.

## Scoped verification

The original candidate separates non-horizontal variables before lateral regridding but reattaches them before vertical processing. An independent operator-executed probe using the East Pacific restart fixture found that a non-horizontal synthetic s_rho layer reference passes alone but fails alongside zeta or temp because xgcm receives additional lat/lon dimensions in its target data. The correction excludes pass-through variables from vertical processing and only initiates it for eligible horizontal variables.

The three probe cases passed after correction. Permanent regression tests rejected the original candidate (two failures and one pass) and passed after correction and formatting. The two targeted upstream test files passed in eager and Dask modes (57 passed, 3 skipped each). Skips: absent-xESMF configuration and two FFmpeg-dependent tests; plotting produced an open-figure warning. The committed corrected candidate passed the portable runner and strict baseline snapshot comparison. Composition with PR #744 passed the same targeted suites in both modes; composition remains a separate local branch. The submitted successor includes a test formatting commit; three focused cases passed after formatting.

Evidence basis: operator-reported VPS execution and GitHub head/status observation. Python 3.13.18, xESMF 0.9.2, ESMF 8.9.1. Full upstream CI, external independent review, actual production-domain and physical validation remain outstanding. No Lean proof or scientific acceptance is claimed.

## Related research, not submitted

Claude reports RT-6E.2 original afcdff7c HOLD (394/2000 affected float64 boundary mismatches); r1 7dd6b579 PASS against exact rational reference (0/16000 mismatches), and RT-6E.3 seam correction 205b74db PASS (17 affected of 52 study cases). Both await independent VPS replay and existing upstream regression tests. RT-6E.3B 7c338d7e HOLD as a geometric specification proposal; RT-6F investigation underway. These are research reports, not accepted contributions.

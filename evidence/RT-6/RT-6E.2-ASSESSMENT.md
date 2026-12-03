# RT-6E.2 r1 — Target longitude bounds

Observed December 3, 2026. Independent RLT-FRO research.

- Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
- Original candidate: `afcdff7ce7894e8586843777d2224a839106f114` (HOLD).
- Reproduced correction: `7dd6b579404e593ebc74e696140c8f3b9a89950c`.
- Consolidated submission: `edbbdabc42373f77f39b1e3436a0cc8e42dcc63e`, source-tree comparison exit 0.
- [PR #746](https://github.com/CWorthy-ocean/roms-tools/pull/746): open, non-draft, unmerged; zero issue and inline review comments at observation.

## Evidence

Operator-reported archive SHA-256 matched `b74157debe104459f43e2c0656e11d2b769b096e0cb6549c14afd16834fb5806`. Portable VPS runner verified input manifest, Git bundle, revisions and ancestry and exited 0 (ALL STEPS PASSED). Original candidate had 394 exact-bound mismatches; r1 had zero and no misclassified whole-circle cases in the study. Reported study scope: 16,000 randomized exact-reference cases, 52 real xESMF/ESMF domain/convention cases, nine corrected and 43 unchanged under NaN-aware numerical equality (not bytewise identity). Candidate-specific tests: 28 passed in each eager and Dask mode; two expected failures on original candidate. All packaged negative controls passed. Expanded suites at exact r1: 75 passed, three expected skips in each mode, exit 0. Skips: missing-xESMF test and two FFmpeg requirements; one matplotlib open-figure warning in each mode. Consolidated commit passed Ruff lint and formatting and git diff --exit-code against verified revision. Remote head matches submission.

## Boundaries

Whole-circle heuristic and wider Grid.straddle semantics remain outside the correction; no production-domain physical validation, external review, or full upstream CI established. Generated results-manifest confirmation has not been reported separately. RT-6E.3 seam correction passed the portable runner (21 tests each mode, eight expected failures on baseline); expanded upstream tests pending. E.3B remains HOLD as a specification proposal.

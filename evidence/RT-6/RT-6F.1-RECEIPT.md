# RT-6F.1 — Evidence received (2026-12-03)

Status: Claude-reported PASS; independent VPS reproduction and acceptance pending. No upstream PR.

Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
Candidate branch: `rlt-cstar/rt6f-bottom-mask-depth`; code `1f4ba8b3`, tests/release note `06eb9b17`. Package: `RT-6F.tar.gz`, containing REPORT.md, run_rt6f.py, scripts, bundle, manifest and run outputs.

Reported defect: target depth dimension lacks coordinate labels before interpolation, so the bottom mask compares positional indices to bathymetry. Candidate labels target depths before masking, retaining the strict depth < h rule.

Reported evidence: 45 analytic scenarios; zero mask mismatches after correction (baseline fails all 45); values finite in both trees byte-identical for 180 variable-scenarios; five regression tests reject baseline and pass candidate; 15 negative controls; eager/Dask and two ESMF builds agree bytewise. Exact-bottom ties excluded in the mask expectation.

Next: verify archive and generated evidence, reproduce exact revision, probe additional time records and inconsistent DataArray labels, run expanded upstream suites, check composition, authorship and formatting before submission. Existing upstream tests were blocked in the Claude environment by HTTP 403. Real model output remains untested.

HOLD: lateral-on-sigma mixing, surface policy, exact-bottom ties/float32 coordinates, plotting bottom mask. These remain separate specification or documentation proposals. No physical validation or upstream acceptance asserted.

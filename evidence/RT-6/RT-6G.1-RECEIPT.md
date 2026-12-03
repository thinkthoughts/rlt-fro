# RT-6G.1 — Evidence received (2026-12-03)

Status: Claude-reported PASS; independent VPS reproduction and acceptance pending. No upstream PR.

Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
Candidate branch: `rlt-cstar/rt6g-polar-subdomain`; code `77aa20a3`, tests/release note `e327edd7`. Package: `RT-6G.tar.gz`, containing REPORT.md, run_rt6g.py, scripts, bundle, manifest and run outputs.

Reported defect: periodic source padding and longitude wrapping can create duplicate longitude indices in choose_subdomain on whole-circle domains. Candidate conditionally retains the first copy per longitude in increasing order; already unique subsets unchanged.

Reported evidence: 208 synthetic topography cases including eager/Dask; 32 baseline failures plus a separate large-cap generation failure; zero candidate failures; 160 baseline-completed cases reported raw-byte identical; maximum analytic error 0.043 m; 24 new tests, 20 expected baseline failures and four controls; 14 negative controls. Reported composition with #744, #745, #746, RT-6E.3 and RT-6F.1; 78 offline tests pass per mode. The #744/#745 conflict requires selecting eligible variables from ds.data_vars rather than the user selection alone, consistent with previously reproduced RT-6E.3 composition.

Next: independent replay, evidence integrity, duplicate-column correspondence and forcing-consumer scope, expanded upstream tests, composition, authorship and formatting. Upstream tests blocked in Claude environment by HTTP 403. Real global datasets and non-topography forcing remain untested.

HOLD: exact-pole row consistency, geodesic interpolation policy, unique but unsorted longitude robustness. No physical validation or upstream acceptance asserted.

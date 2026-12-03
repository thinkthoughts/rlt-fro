# RT-6E.3 — Staggered longitude correspondence

Observed December 3, 2026. Independent RLT-FRO research; no affiliation or endorsement implied.

- Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
- Reproduced candidate: `205b74db561c241b23a07418babe114333c8792e`.
- Consolidated submission: `853f0061f336d252c8de7aa695552dab5d2db1f1`; source-tree comparison exit 0.
- Local composition: `ec93454a4ac23ae99d636106f5332398774a2d6f`.
- [PR #747](https://github.com/CWorthy-ocean/roms-tools/pull/747): open, non-draft, unmerged at exact submitted head; zero issue and inline review comments at observation.

## Verification

Operator-reported portable VPS runner PASS, input and generated results manifests verified (exit 0). Candidate-specific eager/Dask tests: 21 passes each; eight expected baseline failures. Seam correction in 17 of 52 study cases, 35 unaffected cases exact under NaN-aware numerical equality, not raw-byte equality. Supplied staggered coordinates preserved; latitude construction unchanged. Expanded isolated suites at pinned revision: 146 passed, three expected skips in each mode (87.89 s eager, 158.72 s Dask). Composition with #744, #745 and #746: reused previously tested vertical-variable selection logic to reconcile #744/#745 conflict; all combined tests passed (177 passed, three expected skips each; 82.41 s eager, 160.88 s Dask). Total 646 successful test executions across four expanded suites. Skips concern missing-xESMF configuration and two FFmpeg-dependent tests; matplotlib open-figure warning in each suite. Ruff lint and format checks pass; submission tree identical to verified candidate.

## Boundaries

This correction addresses shortest longitude arcs for reconstructed staggered coordinates, not a general spherical midpoint specification. E.3B remains HOLD; high-latitude geometry limitations and broader Grid.straddle policy remain open. Full upstream CI, independent external review, production-domain and physical validation remain outstanding.

## Next candidate

RT-6F.1 bottom-mask correction (Claude-reported PASS, commit 06eb9b17) awaits independent VPS reproduction. Four physical-method, surface-mask, precision and plotting proposals remain HOLD. Do not treat a Claude report as an independent acceptance gate.

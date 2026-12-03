# RT-6F.1 — Physical-depth bottom-mask correspondence

Observed December 3, 2026. Independent RLT-FRO research.

- Baseline: `ede4fe6282c501e0b7d13dcc86b4b10e09609f47`.
- Verified candidate: `06eb9b1754e263cda038e77e8c4c340c7b3b9f1e`.
- Consolidated submission: `15ca6d8c637f30cd23f026fd22604e84dc300d11`; source-tree comparison exit 0.
- Local composition: `3cee10f0e617bd6dae0a5b5f638de36a6a481ea4`.
- [PR #749](https://github.com/CWorthy-ocean/roms-tools/pull/749): open, non-draft, unmerged at exact submitted head; zero issue and inline review comments at observation.

## Verification

Operator-reported VPS reproduction exit 0; input manifest, bundle and generated results manifest verified. Five new tests passed per eager/Dask run; all five rejected baseline. The packaged gate passed across 45 analytic scenarios, with zero corrected bottom-mask mismatches excluding ambiguous exact-bottom ties, byte-identical values finite in both trees across 180 variable-scenario combinations, and 15 negative controls.

Additional independent probes: 20 input representation cases covering deep/shallow bathymetry, eager/Dask, five input types including conflicting labels, and both time records; eight changing free-surface cases covering four bathymetries and both modes with both time records. All 28 passed on isolated and integrated trees (56 probe executions). Expanded isolated suites: 52 passed, three expected skips per mode (63.51 s eager, 124.55 s Dask). Combined with PRs #744–#747: 182 passed, three expected skips per mode (89.18 s eager, 163.34 s Dask). Total 468 successful expanded regression test executions. Ruff lint and formatting passed, and submitted tree matches the verified candidate.

## Boundaries

Synthetic fixtures skip missing Cs_r/Cs_w attribute checks; plotting warning and xESMF memory-layout performance warning observed. Expected skips concern missing-xESMF configuration and two FFmpeg-dependent tests. Lateral-before-vertical interpolation, above-surface masking, exact-bottom ties and float32 precision, and plotting bottom mask remain separate HOLD proposals. Full upstream CI, external review and production-domain validation remain outstanding. No physical validation or upstream acceptance asserted.

## Next

RT-6G.1 polar source-subdomain correction awaits independent VPS reproduction.

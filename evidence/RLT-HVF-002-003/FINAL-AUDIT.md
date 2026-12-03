# RLT-HVF-003 — Final independent implementation audit

Candidate: `73042d00481770e549f6b2ccddab9c88b6273403`
Parent: `0318f158b3bbd0c29a57e7b9b09caeed6af98936`
Evidence baseline: `106a90610ca512b79677eaecdbc74705b6360001`

**Verdict: PASS for implementation correctness (independent Claude audit, supplied by contributor December 2, 2026).** Not upstream acceptance or physical validation.

- Two changed files: production +35/-33, tests +119. Existing units, pairing, interpolation method and stagger preprocessing preserved.
- 39 tests pass in pip and conda environments. Conda: NumPy 2.5.5, xarray 2026.9.0, xESMF 0.9.2, ESMF 8.9.1.
- 13/14 mutations rejected; expected redundant output-finiteness guard survives; no unexpected outcomes. With finite a<b, first point a, strict increase and final point below b imply finiteness. 20,000 injected nonfinite probes and 200,066 extreme ranges found no decision differences for that mutant. Count and first-point guard mutations are detected through mocked linspace, not demonstrated real NumPy failures.
- Reference comparison: identical decisions and arrays on 285,726 ordered-bound cases.
- Real xESMF on four synthetic grids and three regridders: 12 comparisons, five parent excess-point cases corrected; shared coordinate differences <=5e-13 degrees, shared value differences <=1e-11, identical shared NaN patterns.
- Intentional behavior change: source-coordinate NaNs now raise instead of being skipped during reductions. Numeric coordinate and no-longitude-wrap assumptions remain; dtype coercion hardening is outside scope. Degenerate dimensions fail in both versions.
- Additional mutations surviving: stagger offset sign, omitted stagger interpolation, discarded regridder return (identity mock). These unchanged paths remain outside verified scope and inform HVF-004.
- Actual production NetCDF grids, MATLAB Iceland3 grid, production-version xESMF and notebook end-to-end execution unavailable. Production manifestation unconfirmed. Axis pairing, staggering, endpoint convention and mask semantics remain scientific questions.

## Evidence provenance

Contributor-supplied archive: RLT-HVF-003-audit-probes.tar.gz
SHA-256: `64d76944f40180e699c16259ca8c555e08e4a64cbc25de2d7f31900a561dfeaa`

Archive listing and digest independently inspected in the ChatGPT working container; raw archive not yet deposited in this repository. Contains README, probe scripts, compared source copies, raw JSON/text outputs and incidental Python bytecode. Results above transcribed from contributor-supplied audit report; not independently replayed by ChatGPT.

Freeze candidate; no further production changes or upstream submission until metadata PR #3 resolved or maintainers indicate preference. Revalidate against eventual upstream base before submission.

# RLT-GPU-002A r1 — Independent assessment

2026-12-03. Submitted upstream PR #92: https://github.com/CWorthy-ocean/roms-marbl-gpu/pull/92
Final head: 77a34828aa9f920ee63c8efc24c9b8a1aa4cef30
Baseline: dae6c1a185de4e63f889e7cc0638ba3892ce8230
Original A: 20d46b8b15165ac8ca5de2359c9f1ade8abfa622
Original B: 9139891e1122b2e21d7f48b8e34fd13302514138

Operator-executed VPS verification: manifest 11/11 and bundle checksum PASS; incremental bundle required baseline history. Original runner initially failed fetching a checked-out branch; detached baseline checkout and isolated Git 2.56.1 resolved this without modifying runner. Python 3.13.18, NumPy 2.3.5, netCDF4 1.7.5.1.post1. Full runner exit 0; four original merge combinations PASS; original integrated cross-tool disagreements reduced from 3 to 0. Archive recheck demonstration used fixtures only.

Revised A: fixed S/U array difference descriptions falling through to np.isnan. Five shared-function exceptions and six CLI difference crashes reproduced; corrected 12 shared-function and 9 CLI probes matched expectations. Permanent 16-test suite PASS; original A rejected with six errors and six CLI subtest failures. Revised original acceptance: 35 pairs, 105 cases, 38 baseline deviations, 67 unaffected stdout outputs, zero failures; gate requested exact stdout correspondence with original A. Fourteen revised negative controls PASS using temporary B integration. Original 15 result hashes and supplementary manifest verified; all seven submission files matched sealed source and final tree identity passed. README distinguishes exact internal integer arithmetic from rounded formatting and potentially overflowing floating-point magnitudes.

GitHub confirms exact head, open, non-draft, unmerged and mergeable. No acceptance established. Record selection, missing-variable policy and original exit status preserved. Float32 reference conversion is representation comparison. GPU compilation, physical parity, archive recheck, compound/vlen numeric support and performance unverified.

002B: original independent reproduction and temporary corrected A integration PASS; final dependent interface assessment pending. GPU-001B separately verified, fork draft operator-reported; not counted as upstream submission.

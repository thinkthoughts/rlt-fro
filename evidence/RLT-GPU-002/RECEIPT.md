# RLT-GPU-002 — Evidence received (2026-12-03)

Claude-reported PASS; independent VPS acceptance pending. Comparison tooling only; no GPU physics or performance validation.

Baseline dae6c1a185de4e63f889e7cc0638ba3892ce8230.
002A 20d46b8b15165ac8ca5de2359c9f1ade8abfa622: shared stored_bits.py for bitwise_day.py, bitwise_day_f32.py, gpu_bitwise_pair.py. Independent of GPU-001. Corrects stored-bit equality after endian normalization, NaN mismatch reporting, integer overflow/precision and shape errors. Preserves existing record, missing-variable and float32 reference-cast policies.
002B 9139891e1122b2e21d7f48b8e34fd13302514138: dependent exit-status interface (0 identical, 1 differ, 2 error). Default stdout unchanged from A.

Reported 35 fixture pairs, 105 tool-fixture cases, exactly 38 baseline deviations, 67 unaffected stdout outputs byte-identical; 14 negative controls; 286 integrated cross-tool checks with no disagreement; two environments match after absolute-path normalization where needed. All four pairings with 001A/B reportedly clean. Archive RLT-GPU-002.tar.gz and report received. Runner requires Git >=2.38; VPS Git 2.34.1 requires explicit portability accommodation before replay. Verify manifest, pinned blobs, exact revisions, ancestry, numerical and interface gates independently.

HOLD: shared cmp_nc.py refactor (depends on 001A and 002A); archive recheck requires Derecho output access. Prior published claims are not disproved by weaker predicate alone. Float32 comparison policy concerns cast representation, not original stored bits of both files. No upstream push or PR yet.

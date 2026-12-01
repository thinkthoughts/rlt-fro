# RLT-ROMS-003e — Operator-reported formal verification replay

Date: December 1, 2026.

Proof commit: 02c0b31e5918191f7e6c7149561275ab59144689
Verifier commit: 8e4772fd5cabac85c3b91adf4d6af2a4b99129d0
Registration commit: 381fdce860a8b7632df9a3ade530912e7108c757
Lean: v4.19.0, commit 6caaee842e94
Mathlib: c44e0c8ee63ca166450922a373c7409c5d26b00b

## Reported evidence

The operator reported build exit 0, statement integrity exit 0, and fourteen axiom inspections each listing propext, Classical.choice and Quot.sound. The six primary theorems are SM09.prove01 through SM09.prove06. The saved verifier then returned exit 0 in a fresh extracted project. Under the verifier's registered gates this entails six theorem correspondence checks, fourteen accepted axiom reports, nine pinned dependency identities and source integrity checks. The operator separately reported all eight top-level evidence checksums OK:

- audit.log
- build.log
- cache.log
- certificate.json
- lake-version.log
- lean-version.log
- source-sha256.json
- verify.py

This is a report of operator-supplied terminal output, not a copy of certificate.json or the raw logs. Those files remain on the operator VPS at ~/rlt-research/roms003e-replay-001. Their contents and individual digest values have not been independently inspected for this publication.

## Reproduction and scope

See lean/README.md and the pinned verifier commit. The replay uses a fresh local project and trusted published Mathlib cache rather than rebuilding all dependencies from source. Exact registered propositions and definitions remain unchanged. Formal verification covers the stated real-valued model, not a machine-checked translation from Fortran or IEEE floating-point semantics.

RLT-ROMS-002 operator numerical replay PASS; RLT-ROMS-001 Integration-001 exact benchmark FAIL. No tolerance or scientific acceptance policy was changed. Independent replay, full dependency-source rebuild, physical correspondence and upstream acceptance remain open. No third UCLA-ROMS PR is implied.

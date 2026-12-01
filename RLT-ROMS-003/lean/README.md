# RLT-ROMS-003a — Lean statement registration

Initial project scaffold. No compilation or theorem proof has yet been verified.

Lean v4.19.0 and mathlib c44e0c8ee63ca166450922a373c7409c5d26b00b (v4.19.0) were selected as a fixed, matching release pair, not as the latest release. The dependency manifest is adapted from that mathlib revision's lockfile with inherited dependencies. Its Lake compatibility and exact checkout identities must be checked on first replay.

Use an existing trusted elan installation. From this directory:

```bash
lean --version
lake --version
lake exe cache get
lake build
git diff --exit-code -- lake-manifest.json lean-toolchain lakefile.toml
```

Do not run lake update before the first replay; that could alter dependency identities. Cache retrieval may require significant disk and network resources. If unavailable, report the blocker; do not silently change pins.

SM09/Definitions.lean registers both surface expressions and both bottom expressions, including expm1 as a mathematical definition. SM09/Claims.lean registers six propositions corresponding to SPECIFICATION.md. The joint limit uses the nonnegative quadrant, including its axes. A successful build would certify elaboration only, not truth of the six propositions. No sorry, admit, or custom axioms have been introduced. Proof development and exact statement/axiom audit follow a successful build.

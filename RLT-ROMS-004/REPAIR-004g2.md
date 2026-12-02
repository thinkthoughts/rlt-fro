# RLT-ROMS-004g-2 — Strengthened registered evidence identity

The frozen 004f gate at cf86b05 passed local consolidation but accepted seven of fourteen adversarial mutations in 004g-1. Its scope was narrower than the stronger policy. The operator reported the historical assessment manifest passed. No original evidence or frozen scripts are changed.

The new gate separates local reference registration from subsequent verification. Registration requires the seven reported manifest populations (2598 entries), frozen gate replay, direct pinned Lean source hashes and definition bytes, registered axiom/dependency correspondence, exact regression identities and matcher rechecks, and fresh recomputation of recorded numerical results against the registered 80-digit reference. It records complete manifest maps including all four full Make output digests. Verification requires an explicit previously recorded reference SHA-256 and exact manifest maps. This is trust-on-registration of local operator evidence, not independently authenticated provenance. Changing both reference and externally supplied digest defeats identity protection; do not register from an untrusted mutant set. The reference is not published or independently witnessed by this script.

The comparative audit repeats all fifteen original cases against both frozen and strengthened gates, demands the exact seven historical mismatches, and requires zero strengthened mismatches. This tests reference-bound rejection, not all semantic guards independently. No fresh compiler or Lean kernel execution; no full build or scientific benchmark acceptance.

Register in a new directory:

    python3 RLT-ROMS-004/certificate_004g.py register --evidence-root "$HOME/rlt-research" --reference "$HOME/rlt-research/roms004g2-reference-001.json" --out "$HOME/rlt-research/roms004g2-register-001"

Record the printed REFERENCE SHA256 separately, then run the comparative audit with that exact digest:

    python3 RLT-ROMS-004/audit_004g2.py --evidence-root "$HOME/rlt-research" --reference "$HOME/rlt-research/roms004g2-reference-001.json" --reference-sha256 <recorded digest> --out "$HOME/rlt-research/roms004g2-audit-001"

Both output directories must be new. Exit 0 requires acceptance; audit exit 3 means completed HOLD. Python 3.10+ and mpmath required. Execution pending. Independent acceptance remains open.

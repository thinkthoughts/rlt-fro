# RLT-ROMS-004h-2 — Execution-backed correspondence assessment

Frozen 004h-1: 4abea0089d044b76ac51f652fb2f77d7e48a3155. Operator reported HOLD with three mismatches: changed_make_outside_region, substituted_build_log, false_boundary_report. Original evidence unchanged and checksums PASS.

Replay the pinned 004e-1a Make leaf experiment and 003e Lean verifier once in fresh directories. Verify their manifests. H1 compares four complete generated translation units byte for byte, not just CSF regions. H2 requires fresh successful Lean execution, exact certificate metadata agreement and a registered terminal Lake success marker in the historical build log. A copied or fabricated success marker could still pass; historical log authentication is explicitly not established. H3 recomputes all 3535 boundary differences and exact report bytes. These are differences at distinct inputs, not error bounds or continuity proofs.

Repeat the fifteen frozen 004h-1 cases without comparing to the historical registered reference. Require the same three prior mismatches and zero repaired mismatches. Fresh replay errors or clean comparison mismatch abort, not a negative-control rejection. Fresh Make output and fresh Lean top-level records are preserved; the Lean project and dependency cache remain locally present but excluded from the outer manifest, consistent with 003e scope.

    python3 RLT-ROMS-004/audit_004h2.py --roms "$HOME/rlt-research/ucla-roms-ur002" --evidence-root "$HOME/rlt-research" --out "$HOME/rlt-research/roms004h2-audit-001" --sudo

Requires Docker, Lean/Lake, mathlib cache access, Python 3.10+, mpmath and sufficient disk space for fresh replays. New output required. Exit 0 means repaired expectations satisfied; exit 3 means completed HOLD. Execution pending. No full ROMS compilation, simulation, independent reviewer or authenticated provenance implied. Exact scientific benchmark remains FAIL.

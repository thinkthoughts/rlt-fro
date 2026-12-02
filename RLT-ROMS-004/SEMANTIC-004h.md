# RLT-ROMS-004h-1 — Reference-independent semantic assessment

Frozen strengthened gate: 7dec14e6055feb39b140e72805da8d253d2362c6. Operator-reported 004g-2 registration and comparative audit passed; both evidence manifests passed. Registered reference SHA-256: ab3ded2d6a3b6318d9be7f2d33db32d1da568b62a253ab01c5e9960a60ca4b19.

This audit deliberately never loads or compares that reference. It checks self-consistent outer manifests, then calls the actual frozen snapshot and semantic_checks functions, followed by the frozen 004f gate for survivors. It does not invoke registration or create replacement references. Original evidence is copied, never modified, and checked before and after. No independent reviewer, fresh Lean execution or compiler run is implied.

Fifteen cases: clean control; numerical and Lean artifact omissions; same-count substitution; coordinated Lean definition and all associated reported digests; coordinated wrong numerical outputs in both components with both manifest layers updated; duplicate regression rows; false provenance, dependency and axiom metadata; changed Make guard; false context observation; changed Make source outside CSF; substituted build log; false boundary report. All fourteen negative controls are expected to reject under the stronger policy; the last three can reveal explicitly narrower existing coverage, not necessarily errors in the earlier reference-bound gate.

Each result records the rejection stage and reason. Every outer manifest must be consistent, including mutant manifests. The coherent numerical mutation also updates the inner results manifest, so a rejection can be attributed to the recomputation rather than stale nested digests. Exact benchmark FAIL remains unchanged.

    python3 RLT-ROMS-004/audit_004h.py --evidence-root "$HOME/rlt-research" --out "$HOME/rlt-research/roms004h-audit-001"
    (cd "$HOME/rlt-research/roms004h-audit-001" && sha256sum -c --quiet SHA256SUMS)

Python 3.10+ and mpmath required. Exit 0 indicates completed assessment, including HOLD; unexpected execution failures abort. New output directory required. Execution pending.

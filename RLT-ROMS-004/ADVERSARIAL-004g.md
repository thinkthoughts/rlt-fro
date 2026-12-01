# RLT-ROMS-004g-1 — Adversarial assessment of local evidence consolidation

Frozen gate: cf86b0537665054d8521c4224a567d9a67644f09. The operator reported 004f PASS, seven manifests containing 2,598 entries, four Make regions rechecked, certificate checksums PASS and JSON/RSS parsing PASS.

This is an author-developed adversarial assessment, not independent acceptance. The stronger registered audit policy requires the clean control to accept and all fourteen synthetic mutations to reject. Some mutations deliberately exceed 004f's narrow documented scope: an accepted mutation may demonstrate a missing obligation for a stronger certificate, rather than invalidate the historical local consistency result.

| ID | Registered probes |
|---|---|
| CERT-00 | Clean control |
| CERT-01 | Missing manifested report |
| CERT-02 | Report edit with stale checksum |
| CERT-03 | Pinned checker edited and rehashed |
| CERT-04 | Required report, numerical results, Lean build log omitted and unlisted |
| CERT-05 | Incorrect Lean digest; coordinated changed definition and report digests |
| CERT-06 | Numerical results altered; duplicate regression rows; false historical context status; changed Make guard and digest; extra routine outside registered Make region |
| CERT-07 | False independent reproduction, benchmark and scope statements in embedded Lean certificate |

Execute the frozen public entry point for each case in a disposable workspace of manifest-listed file copies. Original evidence is never linked or modified; all seven original manifests are checked before and after. Preserve changed mutant bytes, per-case logs, certificate outputs, outcomes and assessment checksums. Exit zero means assessment completed; HOLD means one or more stronger policy expectations failed. Unexpected setup failures abort. This does not authenticate provenance against an adversary able to substitute all records.

    python3 RLT-ROMS-004/audit_004g.py --evidence-root "$HOME/rlt-research" --out "$HOME/rlt-research/roms004g-audit-001"
    (cd "$HOME/rlt-research/roms004g-audit-001" && sha256sum -c --quiet SHA256SUMS)

No Docker or Lean build is required; repeated checksumming and a temporary copy of all manifested evidence are required. Original 004f certificate, research results and exact benchmark FAIL remain unchanged. Execution pending.

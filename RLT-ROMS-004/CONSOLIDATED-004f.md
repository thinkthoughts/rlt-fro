# RLT-ROMS-004f — Consolidated correspondence record

December 1, 2026. Operator-reported replays through 004e-1a passed their registered repaired gates and evidence integrity checks. The local consolidation procedure is newly registered; execution pending. No raw VPS evidence has been independently inspected by the author of this report.

| Stage | Result and boundary |
|---|---|
| 002 | 116,756 standalone evaluations, four functions; each baseline 6,868 nonfinite, each candidate zero; candidate max error 9.68624644174491142e-16 against 80-digit reference; finite registered grid only. |
| 003 | Six real-valued Lean claims, fourteen axiom reports, nine dependency identities; cached dependencies, not full rebuild. |
| 004a | Four pinned regions, 39 negative mutations, four positive controls. |
| 004b | HOLD: 16/40 adversarial policy mismatches; 004b-1 eight compiler observations matched, baseline model only. |
| 004c | Repaired region gate: 107 expectations (39 original, 40 adversarial, 28 extra); no registered mismatch. |
| 004d-1 | HOLD: two declaration mismatches out of sixteen observations. |
| 004d-2 | Compiler confirms real*8 and real(kind=8) registered properties; eight disabled controls rejected; 16 context and 10 declaration expectations plus 107 prior = 133. |
| 004e-1 | Setup stopped on symbolic link. |
| 004e-1a | Four actual CI leaf preprocessing targets accepted; 40 symbolic links omitted per revision and recorded. Explicitly staged Rivers_ana context, not full outer build. |

The 004f generator checks seven existing evidence manifests, selected report populations and statuses, selected preserved script bytes against pinned Git objects, Lean definition cross-link and four Make-generated regions against the declaration matcher. Historical 004b-1 compiler observations and integration benchmark FAIL are retained as operator-reported results, not ingested or rerun by this gate. The 133 count includes the 107 region expectations; do not add them again. Checksums are integrity checks, not authentication or independent reproduction.

Run from rlt-fro with all seven local replay directories retained:

    python3 RLT-ROMS-004/certificate_004f.py --evidence-root "$HOME/rlt-research" --out "$HOME/rlt-research/roms004f-certificate-001"
    (cd "$HOME/rlt-research/roms004f-certificate-001" && sha256sum -c SHA256SUMS)

The procedure does not rerun Lean or numerical evaluation, verify general Fortran semantics, authenticate the operator, establish full build correspondence, or validate physical outcomes. Exact scientific benchmark acceptance remains FAIL from integration-001. No tolerance change or upstream submission is implied. Public summaries remain operator-reported until independent reproduction.

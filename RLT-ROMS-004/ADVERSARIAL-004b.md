# RLT-ROMS-004b — Adversarial assessment of frozen 004a

Initial harness; execution pending. Frozen checker: fdab4246bf822329dbbae07daead990a34b1fb3d.

Preserve the operator-reported 004a result: four pinned functions, 39 rejected mutations, four positive controls and eight verified evidence checksums. This author-side assessment exercises the matcher directly outside the exact Git-blob gate, not the pinned CLI itself.

## Hypotheses

F1: fixed-form OpenMP conditional compilation sentinels (!$, c$, *$) may be discarded as comments even when executable in a compiler mode recognizing them. Insert an assignment immediately before function termination. Compiler confirmation remains pending.

F2: a comment ending in backslash may be preprocessing-sensitive. Record acceptance as a conservative policy mismatch, not confirmed compiler behavior.

F3: extraction alone cannot establish active preprocessor context. A synthetic disabled wrapper is a scope control, not a full-file gate bypass. Record actual prefix directives.

F4: reject directive, label, tab and semicolon probes; accept ordinary comments and case changes. Forty probes, four context controls, and the original 39 negative regressions. The Lean byte lock remains in force.

## Run

    python3 RLT-ROMS-004/audit_004b.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004b-audit-001"
    (cd "$HOME/rlt-research/roms004b-audit-001" && sha256sum -c SHA256SUMS)

Exit 0 means assessment completion, not checker acceptance. Surviving unsafe probes yield HOLD_REGION_MATCHER. The raw fixtures and findings are saved. The generated driver permits subsequent standalone GNU Fortran compilation of baseline and sentinel fixtures with and without -fopenmp; predicted baseline -0.25 and sentinel override 0 with OpenMP, pending execution.

No independent audit, checker repair, scientific acceptance, or upstream submission is implied.

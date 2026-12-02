# RLT-ROMS-004i — Maintainer review and external reproduction

December 1, 2026. Independent RLT-FRO research for UCLA-ROMS and related [C]Worthy ocean modeling infrastructure. This publication consolidates operator-reported results; the underlying VPS evidence has not been independently inspected or reproduced by an external reviewer. No maintainer endorsement or release acceptance is implied.

## Decision requested

Review UR-2 as a numerical-stability candidate, separately from UR-3 compilation compatibility and UR-4 failure propagation (upstream PRs #112 and #113 submitted). Determine whether the SM09 algebraic rewrite and C expm1 binding are appropriate for supported compilers and model configurations, and what scientific benchmark policy should govern a proposed numerical change. No UR-2 upstream PR is submitted by this record; no tolerance or reference benchmark is changed.

## Source and execution identities

- UCLA-ROMS baseline: 053513016e14d7dbae03ec73477c4e728fa778f7
- UR-2 candidate: afc9c1055309e93937db78a374d443f3d4d7be5a
- Lean proof: 02c0b31e5918191f7e6c7149561275ab59144689
- Frozen execution-backed audit: d9c5a7260979b6f5973effc0f97afcade164a985
- GNU CI image: ghcr.io/dafyddstephenson/roms_gfortran_build_env@sha256:461bc586f351f1b6f8121f910f0e35571f22fcdbfd2d6104b3c66d52684a6eea
- Lean 4.19.0, commit 6caaee842e94; mathlib c44e0c8ee63ca166450922a373c7409c5d26b00b.

## Technical finding

The original positive-parameter surface expression (1-cosh(a*s))/(cosh(a)-1) is mathematically equal to -(sinh(a*s/2)/sinh(a/2))^2. The bottom expression (exp(b*u)-1)/(1-exp(-b)) is represented by expm1(b*u)/(-expm1(-b)). Existing zero-parameter branches are retained. The real-valued claims include equality, endpoints, bounds, order and limits within the registered domain. The Lean theorem statements are in RLT-ROMS-003/lean; the manually registered source mapping and restricted matcher are in RLT-ROMS-004.

GNU standalone finite grid: 29,189 inputs per implementation (101 vertical coordinates, 17 surface and 17 bottom parameters). Each baseline had 6,868 nonfinite outputs and maximum finite absolute error 0.177995846320734312; each candidate had zero nonfinite outputs and maximum absolute error 9.68624644174491142e-16 against the 80-digit reference from binary64 inputs. Candidate model and Tools-Roms lists agreed; registered standalone threshold 2e-15. The 3,535 boundary comparisons are differences at distinct inputs, not reference errors. The original numerical replay manifest was described as fifteen entries in earlier site summaries; the consolidated gate verified sixteen (including the boundary report and both nested manifests).

## Evidence progression

| Stage | Operator-reported result |
|---|---|
| 003e | Six claims, fourteen axiom inspections, nine dependency identities |
| 004a/b | Initial region PASS; 16/40 adversarial mismatches; eight baseline-only compiler observations |
| 004c | 107 registered region expectations satisfied |
| 004d-1 | HOLD: two of sixteen context mismatches |
| 004d-2 | 133 expectations satisfied including the earlier 107 |
| 004e-1/1a | Initial archive staging refusal; repaired leaf Make replay 4/4 |
| 004f | Local consolidation PASS; seven manifests, 2,598 entries |
| 004g-1 | HOLD: seven mismatches / fifteen cases |
| 004g-2 | Reference-bound PASS: 15/15; 116,756 recorded values and 107 region expectations rechecked |
| 004h-1 | Reference-independent HOLD: three mismatches / fifteen cases |
| 004h-2 | Fresh Make and Lean replay; four complete unit byte matches; 3,535 boundary differences recomputed; 15/15 semantic expectations satisfied |

004h-1 remaining findings: changed source outside CSF region; substituted historical build log; false boundary report. 004h-2 rejected these through full generated unit comparison, fresh proof replay plus a historical terminal success-marker content check, and exact recomputation of the boundary report. Historical success markers can be forged; a fresh proof result does not authenticate the old log. All fourteen registered negative controls were rejected, not all possible attacks. Original evidence remained unchanged; registration, comparative, semantic and execution-backed manifests reportedly passed.

## Independent reproduction protocol

Use a clean trusted Linux host with Python 3.10+, mpmath 1.3.0, Git, Docker and Lean/Lake 4.19.0. Allow sufficient disk for cached mathlib and two generated ROMS trees. Inspect scripts and pins before executing. Run Docker without sudo when permitted by local policy; otherwise add --sudo only with reviewer authorization. No credentials or historical private artifacts are required for the first-stage reproduction. Use fresh output directories.

    git clone https://github.com/thinkthoughts/rlt-fro.git
    git -C rlt-fro checkout --detach d9c5a7260979b6f5973effc0f97afcade164a985
    git clone https://github.com/thinkthoughts/ucla-roms.git ucla-roms
    git -C ucla-roms fetch origin rlt-ucla/ur-002
    cd rlt-fro
    R="$(cd ../ucla-roms && pwd)"
    E="$HOME/rlt-external-review-001"
    mkdir "$E"
    H=RLT-ROMS-002/test_ur002.py
    python3 "$H" prepare "$E/ur002-replay-001" --repo "$R" &&
    python3 "$H" execute "$E/ur002-replay-001" &&
    python3 "$H" verify "$E/ur002-replay-001"
    python3 RLT-ROMS-003/lean/verify.py "$E/roms003e-replay-001"
    python3 RLT-ROMS-004/check_correspondence_004c.py --roms "$R" --out "$E/roms004c-replay-001"
    python3 RLT-ROMS-004/verify_004c.py --roms "$R" --out "$E/roms004c-gate-001"
    python3 RLT-ROMS-004/build_004e.py --roms "$R" --out "$E/roms004e-build-002"

Run each command only after the previous required gate passes. Preserve all exit statuses and manifests. For each completed output directory run sha256sum -c SHA256SUMS from that directory. Compare reported mathematical and numerical relationships and compiler-specific identities rather than requiring identical timestamps or progress logs.

The full historical 004h-2 audit additionally needs the two context records roms004d-context-001 and roms004d2-context-001. Reproduce them using the pinned context_004d.py and context_004d2.py instructions in CONTEXT-004d.md and DECLARATION-004d2.md; the first is expected to HOLD. Do not create dummy records or relabel fresh data as historical evidence. The consolidation gate encodes historical counts and paths; a legitimate environment-dependent difference must be reported, not forced to match. When all seven directory populations exist, run:

    python3 RLT-ROMS-004/audit_004h2.py --roms "$R" --evidence-root "$E" --out "$E/roms004h2-audit-001"

Expected prior mismatch population: three; repaired mismatches: zero; clean control accepted, fourteen negatives rejected. Exit 0 only for completed repaired acceptance, exit 3 for completed HOLD. Unexpected errors are not successful negative controls. Reviewer should inspect each case's rejection reason and record any toolchain or manifest deviations. This is a protocol to be tested by the reviewer, not a claim that an external clean-host run has occurred.

## Scientific acceptance boundary

Integration-001 (UR-2 + UR-3, 9faf58d) compiled and ran but the unchanged exact Rivers_ana diagnostic comparator returned exit 1. Aggregate diagnostic differences: kinetic energy 1 ULP; barotropic kinetic energy 1 ULP; maximum advective CFL 3 ULP; maximum vertical CFL 2 ULP. These do not establish per-timestep accuracy, physical validity, or causal attribution. Integration-002 (UR-3 + UR-4, excluding UR-2) passed the unchanged exact benchmark. No acceptance tolerance is adopted.

Open: full source-to-executable correspondence, Intel/other compiler compatibility, additional scientific examples, per-timestep and NetCDF validation, underflow/denormal notices, authenticated historical provenance and independent third-party reproduction. Request maintainer guidance before a UR-2 upstream submission.

## Review return

Please identify the exact checkout, environment, commands, exit codes, retained manifests and deviations; distinguish mathematical proof, numerical acceptance, representation correspondence and scientific validation. Provide a verdict for each obligation, not a single undifferentiated PASS. The operator's local evidence can be requested separately; it is not published by this report.

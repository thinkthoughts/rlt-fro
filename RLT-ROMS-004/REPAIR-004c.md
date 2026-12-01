# RLT-ROMS-004c — Restricted region matcher repair

Status: repair candidate; replay pending.

Frozen 004a: fdab4246bf822329dbbae07daead990a34b1fb3d.
Assessment 004b: b8e9bc2500c112fb781655b9ed315d5b6a452d80.

Operator-reported 004b: 16/40 policy mismatches, original 39 regressions reproduced, 48/48 evidence checksums. GNU Fortran 13.3.0 in the pinned GNU image: all eight observations matched predictions. Baseline returned -0.25 with and without OpenMP; each of !$, c$, *$ inserted return overrides returned -0.25 without OpenMP and 0 with OpenMP. Compiler log checksum OK. Raw logs remain on operator VPS; independent inspection pending. Line-splice behavior was not compiler-confirmed.

The separate 004c checker rejects unsupported characters and conditional/compiler directive sentinels before stripping comments, rejects all backslashes (conservative policy), and preserves LF physical lines on extraction. This intentionally restricts permitted inputs, not a complete grammar. Exact pinned full-file Git blob and Lean source identity checks remain. The original checker and audit are unchanged.

Run both the repaired pinned CLI and regression gate in new output directories:

    python3 RLT-ROMS-004/check_correspondence_004c.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004c-replay-001"
    python3 RLT-ROMS-004/verify_004c.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004c-gate-001"

Require exit 0 for both, then verify each SHA256SUMS. The gate compares frozen and repaired outcomes on all forty registered probes, requires the frozen 16 mismatches and repaired zero mismatches, repeats the 39 original mutations and four original positive controls, checks four pinned functions, and adds 28 negative probes across four fixtures. Four synthetic disabled-context controls deliberately demonstrate that extraction remains insufficient to establish active preprocessing context. Report context NOT_VERIFIED; no preprocessing proof or general semantics claim.

This is an author-side repair and regression gate, not independent acceptance. No change to Lean proof statements, Fortran source or scientific benchmark verdict.

# RLT-ROMS-004d-2 — Compiler-gated declaration correspondence

Candidate; execution pending. Prior 004d-1 operator result: HOLD, 14/16 expectations satisfied. Both enabled model MPC regions differed at the declaration only (real*8 to real(kind=8)). All eight disabled contexts rejected. Original output remains preserved; checksum verification was requested but has not yet been reported.

Re-execute the frozen 004d-1 preprocessing recipe in a fresh directory with the pinned GNU image. Require an explicit compiler probe, using the same MPI compiler wrapper and optimization flags, to establish matching kind, storage size, precision, range, radix, digits, c_double kind, and a sample bit representation. Require the distinct kind=4 negative control. This is compiler-specific evidence, not a general language or ABI proof.

Allow exactly the registered entire model statement sequence with one changed declaration at its known position and only in the MPC stage after the compiler gate. No global token aliasing; no changes to 004c. Replay 16 context expectations; test ten declaration negatives (kind 4, kind 16, changed guard, wrong stage, missing compiler gate, for each model revision); rerun the unchanged 107 registered region tests. The gate locks prior module bytes and records evidence checksums. Fresh preprocessing still reconstructs the CI context rather than reproducing the entire Makefile run.

    python3 RLT-ROMS-004/context_004d2.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004d2-context-001" --sudo

Exit 0 requires all registered expectations; exit 3 indicates HOLD after completed assessment. Setup or regression failures abort. Independent acceptance, full build context, general semantics, and scientific acceptance remain open. No new upstream submission is implied.

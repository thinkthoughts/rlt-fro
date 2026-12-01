# RLT-ROMS-004e-1 — Actual CI Makefile preprocessing targets

Candidate; execution pending. Prior 004d-2 operator result: 133/133 registered expectations satisfied, both preprocessing manifests checked successfully.

Prepare isolated committed archives of baseline and UR-2, verify pinned source/configuration blobs, overlay the CI makefiles as in the GNU workflow, and invoke actual mpc, set_depth.f and set_scoord.f targets. Use the pinned GNU image, regular GNU flags, explicit mpifort selection, and a bash pipefail override to avoid a hidden CPP failure. Stage Rivers_ana code_check inputs explicitly, rather than running the outer example make all target. The model and tools generated CSF regions must satisfy the unchanged 004d-2 declaration gate with fresh compiler evidence. Check staged source and makefile bytes against Git. Preserve complete staged trees, tool versions, make traces, outputs and checksums.

    python3 RLT-ROMS-004/build_004e.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004e-build-001" --sudo

Exit 0 requires four accepted generated regions; exit 3 denotes completed HOLD; setup failures abort and retain logs. The archive policy rejects symlinks and special files rather than following them; if encountered, inspect and register a safe staging policy before retrying. No full outer Makefile build, dependency regeneration, object compilation, simulation or scientific acceptance is claimed. Independent reproduction remains pending.

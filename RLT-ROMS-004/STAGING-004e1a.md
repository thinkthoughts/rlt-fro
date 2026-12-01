# RLT-ROMS-004e-1a — Archive staging correction

Operator's first attempt at f5159cdde46b31bffaec8d4c6edba85a2d3391cb stopped before Docker execution: Unsupported archive member: Examples/CDR/Makefile. Both pinned Git trees contain symbolic links. The original gate correctly refused them under its initial policy.

The revised script deliberately omits symlinks from the leaf-target experiment, records their exact path and target, checks their committed bytes and rejects absolute or escaping targets and symlinks in src, Tools-Roms and ci. No link is followed or extracted. Regular-file staging remains isolated. This is not a complete checkout; only the regular-file tree is preserved. The actual CI leaf targets and declaration correspondence gate are unchanged. Required staged files still undergo exact Git byte checks. Optional header glob handling now propagates real copy failures.

Retry in a fresh output directory, preserving the initial failed attempt:

    python3 RLT-ROMS-004/build_004e.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004e-build-002" --sudo

Execution and independent acceptance pending. The full build and scientific benchmark are outside this gate.

# RLT-ROMS-004d-1 — CPP/MPC context experiment

Initial experiment; replay pending. 004c at 830458453dd303a686059c4f3222c5604c593eee passed the operator's registered region tests (39 original negative mutations, 40 adversarial expectations, 28 extra negative probes) and both evidence manifests. Context remained NOT_VERIFIED.

This experiment reconstructs the Rivers_ana header context from pinned source objects and applies the GNU CI CPP flags and freshly compiled MPC to the complete model and Tools-Roms translation units for baseline and UR-2. It records five configuration/tool source blob identities per commit, the four Fortran blobs, CPP/compiler/MPI wrapper versions and executable hashes, MPC build and output identities. It uses the pinned GNU image from 002 and 004b-1. Both the model and tools CI build rules use CPP followed by MPC. The standalone legacy Tools-Roms Makefile is not the CI recipe.

Sixteen registered observations: two revisions, two source files, two preprocessing stages, enabled and disabled selection contexts. Require unique complete CSF region and acceptance by unchanged 004c in enabled contexts; require nonacceptance in disabled contexts. Disabled controls explicitly undefine SOLVE3D after the model header or replace the tools SM09 define. Retain raw CPP and MPC outputs and extracted regions. Do not silently normalize any new MPC transformation. A mismatch produces HOLD and exit 3; build/setup failures are separate. The assessment is intentionally exploratory: MPC may alter declaration style or continuation syntax.

Run from rlt-fro:

    python3 RLT-ROMS-004/context_004d.py --roms "$HOME/rlt-research/ucla-roms-ur002" --out "$HOME/rlt-research/roms004d-context-001" --sudo

Then inspect assessment.json and verify SHA256SUMS if generated. If container setup fails, inspect container.log; retain failed outputs and use a fresh directory for retry.

This is a reconstructed preprocessing experiment, not a replay of the entire make invocation or proof of general preprocessing semantics. Include-path environment and compiler flags are recorded; full dependency closure, exact build-generated inputs, semantic equivalence of MPC rewrites, independent reproduction and scientific benchmark acceptance remain open. No original checker, Lean proof, ROMS source or benchmark is modified.

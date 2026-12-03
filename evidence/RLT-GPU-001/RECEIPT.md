# RLT-GPU-001 — Evidence received (2026-12-03)

Status: Claude-reported PASS; independent VPS reproduction and acceptance pending. No upstream PR. Scope is comparison tooling, not GPU physics or performance.

Upstream: CWorthy-ocean/roms-marbl-gpu. Baseline: `dae6c1a185de4e63f889e7cc0638ba3892ce8230`. Candidate branch: `rlt-gpu/cmp-nc-verification`. Package: `RLT-GPU-001.tar.gz`; report, runner, scripts, Git bundle, manifest and outputs received.

## Candidate A — documented bit-for-bit contract

Revision prefix `7f3438b4`. Reported defects: numerical equality accepted as bit identity for signed zeros, distinct NaN payloads, differing storage types and packed data; one-sided NaN differences reported with zero magnitude; record-dimension handling crashes. Correction compares stored representations after byte-order normalization (file endianness alone is not a value-bit difference), reports NaN mismatches and detects record dimensions separately.

Reported 30 synthetic fixture pairs, 30 correct candidate verdicts, 22 unaffected text outputs byte-identical to baseline. Six pinned baseline verdict/crash failures and two misleading magnitude reports. Missing variables are listed and skipped as documented: initial silent-skip hypothesis partly refuted. Earlier tool verdicts alone do not establish stored-bit identity; no claim that archived production files actually differ.

## Candidate B — dependent interface addition

Revision prefix `0d7cb62a`, dependent on A. Exit codes 0 identical, 1 differ, 2 error; full JSON report; opt-in strict missing-variable and dimension-name checking. Original docstring does not specify exit status, so this is an interface extension. Default text reportedly byte-identical to A in 30 fixtures; all 60 default/strict verdicts consistent. Eleven negative controls passed; two Python environments reported equivalent output.

## Next independent gates

Verify archive, manifest, full pinned revisions and source provenance; run portable reproduction on VPS; check integer boundaries, NaN payload preservation and endian normalization, metadata/packing correspondence, empty record dimensions (not covered by supplied fixture), default/strict semantics, negative controls and compatibility. Decide separate submission scope; B depends on A. No GPU hardware needed for these tests. No GPU physics, performance or scientific acceptance claim.

HOLD: missing-variable default, attribute semantics, signed-zero acceptance policy. Sibling tools bitwise_day.py, bitwise_day_f32.py and gpu_bitwise_pair.py remain unchanged; RLT-GPU-002 investigation underway. Ocean-metrics research queued.

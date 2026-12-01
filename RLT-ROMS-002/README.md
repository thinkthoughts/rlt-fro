# RLT-ROMS-002 — Reproducible numerical verification

Status: historical operator-run experiment and saved harness replay PASS; independent reproduction pending.

Requirements: Git, Python 3.10+, mpmath (historical version 1.3.0), Docker and the pinned GNU CI image. Use a trusted checkout with both registered commits present. No source edits or package installation are performed by the harness.

```bash
H=/var/www/rlt-fro/RLT-ROMS-002/test_ur002.py
R="$HOME/rlt-research/ucla-roms-ur002"
E="$HOME/rlt-research/ur002-replay-002"
python3 "$H" prepare "$E" --repo "$R" &&
python3 "$H" execute "$E" --sudo &&
python3 "$H" verify "$E" &&
(cd "$E" && sha256sum -c SHA256SUMS)
```

The output directory must not exist before prepare. Use a new directory for each replay. Omit --sudo if Docker is accessible without it. The execution phase writes container-owned files; they are expected to be readable by the host user. If a stage fails, inspect its evidence before repeating in a new directory.

The harness extracts the first CSF function up to its standalone END statement from each pinned file. It compiles the extracted functions directly, not the full CPP/mpc model pipeline. Each receives identical binary64-roundtrip input values. The 80-digit reference is evaluated from the original formulas using the binary64 inputs. The candidate gate requires finite outputs, maximum absolute error <= 2e-15, and equality between both candidate output lists. Baseline counts are reported rather than required to match a particular compiler. Boundary analysis measures differences between zero and 1e-12, without imposing a tolerance or proving continuity. The checksum manifest protects local evidence against accidental changes, not malicious replacement or historical execution forgery.

The historical Linux experiment reported 6,868 nonfinite outputs and maximum finite error 0.177995846320734312 for each baseline, zero nonfinite outputs and maximum absolute error 9.68624644174491142e-16 for each candidate. Both candidate output lists agreed. All twelve historical evidence checksums and the separate boundary report checksum passed on the operator VPS. The raw historical files are not in this repository. The operator replayed the saved harness in a fresh directory, reproducing all four reported counts and maximum errors; all fifteen evidence checksums passed. Surface: 1,717 comparisons, maximum difference 3.3306690738754696e-16; bottom: 1,717 comparisons, maximum difference 1.2512213487525514e-13; joint: 101 comparisons, maximum difference 1.2501111257279263e-13. These are differences between distinct inputs, not reference errors. Raw replay artifacts remain on the operator VPS. The original Rivers_ana exact aggregate benchmark failure remains unchanged; see [RLT-ROMS-001](../RLT-ROMS-001/).


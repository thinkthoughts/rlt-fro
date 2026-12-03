# RLT-HVF-004 — Off-node geographic targets

Operator-reported VPS execution, December 2, 2026.
Script commit: 7e5600697d098e693ece62fbc34f278a7e9e673d.
Pinned preprocessing: 73042d00481770e549f6b2ccddab9c88b6273403.
NumPy 2.5.5, xarray 2026.9.0, xESMF 0.9.2, ESMPy 8.9.1.

12 cases, 36 evaluations completed. Each case uses 1517 geographic targets. All three methods returned finite results at every strict interior target (540 at 0 degrees, 309 at 30 degrees, 575 at 90 degrees). Memory-contiguity warnings are performance warnings.

## Strict interior RMSE and whole-target finite counts

| Component | Rotation | Field | Legacy RMSE | Native RMSE | Rho RMSE | Legacy finite | Native finite | Rho finite | Shared finite |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|
| U | 0 | affine | 3.000011521124091 | 1.2324630421993172e-5 | 1.2668784800325527e-5 | 1122 | 1190 | 1122 | 1020 |
| U | 0 | quadratic | 6.450551204696976 | 0.05233493576245887 | 0.10184122013136974 | 1122 | 1190 | 1122 | 1020 |
| V | 0 | affine | 1.999988478887938 | 1.271951350918479e-5 | 1.266878463021195e-5 | 1064 | 1140 | 1064 | 950 |
| V | 0 | quadratic | 0.8237628338035333 | 0.05323387455301546 | 0.07732859882462774 | 1064 | 1140 | 1064 | 950 |
| U | 30 | affine | 1.5980876662020125 | 5.185852563439991e-5 | 5.0973332738560895e-5 | 598 | 645 | 599 | 553 |
| U | 30 | quadratic | 4.169475167551389 | 0.052515773643109144 | 0.09576939591087513 | 598 | 645 | 599 | 553 |
| V | 30 | affine | 3.232039353873129 | 5.22264087283566e-5 | 5.0973332714185536e-5 | 565 | 627 | 566 | 503 |
| V | 30 | quadratic | 2.3628678755255104 | 0.052619746522005025 | 0.08346418326708012 | 565 | 627 | 566 | 503 |
| U | 90 | affine | 1.999988232193618 | 1.2762254979982699e-5 | 1.274003024771727e-5 | 1110 | 1184 | 1110 | 1036 |
| U | 90 | quadratic | 0.6991243416512035 | 0.053329296965388996 | 0.07751928551842105 | 1110 | 1184 | 1110 | 1036 |
| V | 90 | affine | 2.9999882321922358 | 1.2368596331992693e-5 | 1.2740030940656099e-5 | 1054 | 1156 | 1054 | 952 |
| V | 90 | quadratic | 0.945482575642328 | 0.052184725576177135 | 0.10209575598784784 | 1054 | 1156 | 1054 | 952 |

Raw JSON retained on VPS at ~/hvf-004-off-node.json. Table transcribed from operator log; no independent replay here.

## Analytic interpretation

Affine field f(x,y)=10+3x-2y in scaled geographic degree coordinates. For rotation theta, the one-cell displacement predicts U bias 3 cos(theta)-2 sin(theta), V bias -3 sin(theta)-2 cos(theta). Predicted pairs: (3,-2), (1.598076211,-3.232050808), (-2,-3). Observed strict interior legacy biases agree to approximately 1.2e-5. This supports the conditional one-cell displacement mechanism.

Both alternatives reduce strict-interior affine RMSE by over 30,000-fold in every case. Native faces have lower quadratic RMSE than interior rho in all six cases, and 47–102 more finite targets than legacy, or 46–102 more than rho. Counts alone do not prove valid physical coverage or set inclusion. On shared-finite targets native quadratic RMSE is also lower in all six cases.

## Decision boundary

Prefer native face coordinates as a research candidate for scalar component regridding; do not select a production fix yet. Full geographic velocity vector rotation is a separate operation. Native coordinates in this experiment are synthetic arithmetic midpoints. Actual production grid coordinate availability, mask semantics, target policy, boundary treatment, caller intent and scientific tolerances remain open. Legacy target replaced at constructor boundary and unmapped_to_nan explicitly enabled across all methods; not an end-to-end legacy run. Next: source/metadata inventory, actual native-coordinate availability, common-target masked cases and rotation specification. No production modification or upstream submission.

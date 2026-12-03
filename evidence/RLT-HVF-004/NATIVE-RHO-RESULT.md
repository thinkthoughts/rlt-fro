# RLT-HVF-004 — Real xESMF comparison

Operator-reported VPS execution, December 2, 2026. Script commit `7c2d67220969b1ea7cbd9517420cd6b426d09117`; coordinate specification `8ab912cdd6d0d5fd4a7a73ff5c6aa2fea475c26f`. NumPy 2.5.5, xarray 2026.9.0, xESMF 0.9.2; operator verified ESMPy 8.9.1 before execution. All twelve cases completed with finite output and matching shape. F_CONTIGUOUS warnings report performance implications.

Maximum absolute errors against analytic field, and maximum pointwise between-method differences:

| component | rotation | field | native | interior rho | between |
|---|---:|---|---:|---:|---:|
| U | 0 | affine | 1.718704579189989e-5 | 8.526512829121202e-12 | 1.7187053153122633e-5 |
| U | 0 | quadratic | 0.05001632769824482 | 0.04999999999991189 | 1.6327709417396363e-5 |
| U | 30 | affine | 0.0001295147370079519 | 9.947598300641403e-12 | 0.0001295147370079519 |
| U | 30 | quadratic | 0.04396315104800763 | 0.04375000001254392 | 0.00021315106319619304 |
| U | 90 | affine | 1.9264589923295716e-12 | 1.4210854715202004e-12 | 2.672528864877677e-12 |
| U | 90 | quadratic | 0.025000000001281997 | 0.025000000000878764 | 1.6355805598777806e-12 |
| V | 0 | affine | 1.5170087408478139e-12 | 1.4210854715202004e-12 | 2.5863755581667647e-12 |
| V | 0 | quadratic | 0.025000000000623857 | 0.025000000000879652 | 2.3518964553659316e-12 |
| V | 30 | affine | 0.00011233770786844843 | 8.526512829121202e-12 | 0.0001123377092895339 |
| V | 30 | quadratic | 0.031167213344171163 | 0.03125000001154987 | 0.00020066757901915366 |
| V | 90 | affine | 1.7187048492406376e-5 | 8.526512829121202e-12 | 1.7187046830624553e-5 |
| V | 90 | quadratic | 0.05001632769254849 | 0.05000000000445759 | 1.6327692639706015e-5 |

U native 8x9, interior 8x8, target 6x6, padded missing 16. V native 7x10, interior 6x10, target 4x8, padded missing 20. Raw output saved by operator at ~/hvf-004-native-rho.json; table transcribed from supplied console log, not independently replayed.

Interpretation: experiment successfully exercised actual xESMF, but does not establish a general ranking. Targets are interior rho source points, so rho regridding largely reproduces collocation values while native faces require actual interpolation. Quadratic errors match expected midpoint curvature contributions (U: 0.05, 0.04375, 0.025; V: 0.025, 0.03125, 0.05). Affine native residuals are consistent with interpolation in spherical geometry rather than planar degree coordinates; causal attribution remains a hypothesis. No tolerance acceptance criterion was set for these ESMF residuals. U/V target subsets differ, and the original implementation was not included in this real ESMF comparison. Next: use identical off-node geographic target points within all valid source domains; compare original and alternatives with explicit coverage and missing-value metrics. Production coordinates, masks, vector rotation, actual target-axis policy and notebook execution remain open. No production changes or upstream submission.

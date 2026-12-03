# RLT-HVF-004 — Initial synthetic correspondence result

Operator-reported VPS execution, December 2, 2026.
Research script commit: `df09100fad0fa19f0f2566e00ec70bbf02f12530`.
Compared implementation: `73042d00481770e549f6b2ccddab9c88b6273403`.
NumPy 2.2.6; xarray 2025.6.1.

All 18 assertions completed. For U and V, index origins 0, 0.5 and 1 and slopes -3, 0 and 4, current finite residual equals the slope; alternative negative offset residual is zero on finite interior points. U: 25 finite and 5 missing; V: 21 finite and 7 missing. Current missing edge is last; alternative missing edge first. Regridder return sentinel preserved in every case.

Conditional geometry: face k is halfway between rho k and k+1; unit-spaced increasing index labels. Positive half-index evaluation samples at rho k+1 but attaches to rho k. Negative evaluation samples at rho k, with first boundary missing. Constant fields conceal the offset error. This is a positional synthetic constructor-boundary experiment with mocked xESMF, not a production defect verdict.

Next: establish actual coordinate conventions from source and available grid metadata; compare direct native-face regridding and interior rho collocation; specify boundary handling, masks, and vector rotation separately. No production patch or upstream submission authorized by this evidence.

# RT-6 — ROMS-Tools velocity correspondence

Recorded December 2, 2026. Operator-executed VPS experiments, not an independent external audit. Baseline [ede4fe62](https://github.com/CWorthy-ocean/roms-tools/commit/ede4fe6282c501e0b7d13dcc86b4b10e09609f47); candidate [5a5fc482](https://github.com/thinkthoughts/roms-tools/commit/5a5fc48220549789e065595c07194d8e365d98d0). [Upstream PR #744](https://github.com/CWorthy-ocean/roms-tools/pull/744) open, non-draft, unmerged at registration.

## RT-6A/B — synthetic interior collocation and rotation

5×7 rho grid, 5×6 U and 4×7 V; constant and affine fields, eight constant angles and a varying angle. Complex multiplication supplied the analytical rotation reference. 18/18 passed, maximum absolute error 1.7763568394002505e-15, threshold 1e-12. Boundary padding, masks and physical validation excluded.

## RT-6C — wet/dry sensitivity

Synthetic dry rho point (2,2), neighboring wet point (2,3); wet U=2, V=3, angle zero. Dry face values 0, NaN, 1000 produced wet-point east/north (1,3), (NaN,NaN), (501,3). Rho mask applied after rotation. Characterization only: physical boundary policy and production manifestation unestablished.

## RT-6D — paired-variable depth correspondence

Actual upstream East Pacific grid and restart fixtures, xESMF 0.9.2, ESMpy 8.9.1, NumPy 2.3.5, xarray 2026.9.0. Requested depths 10, 50, 100 m. Explicit U,V request returned both on depth; U-only, V-only and temp/salt/U requests returned the automatically included partner on 100 native s_rho layers instead. Three failures, exit 1. One-line correction iterates over all selected dataset variables instead of the original request. Identical experiment: zero failures, six velocity comparisons passed, exit 0. Strengthened upstream tests: 15 passed, 13 deselected in 39.64 s; original implementation rejected in all three fixture configurations (3 failed, 25 deselected). Candidate patch restoration matched byte-for-byte. Full suite and external independent audit not performed.

## Operator-reported SHA-256

These are reported hashes of VPS files, not independently checked or uploaded file bytes.

| File | SHA-256 |
|---|---|
| rt6ab.py | 4b6fb941caefeabf0301c6adcc0483ecc8050596d1318c063dc4e048b83f3d29 |
| rt6ab.log | 704135cbd0b8ab38d4f661af5be73a079382366b364b848884932cbf7ebeec4c |
| rt6c.py | 916f41c7238faa04ce54c59976be61423da23dfbd9b7db35a5a46930e775c8bc |
| rt6c.log | bcab069c5797cc5e155dd597415c24b31ea6f0dd47deb022ad9c04dc9a0d743e |
| rt6d.py | 62822294f39f42a857fbb3939766a41178fda838b303d8b9c4f3b2473c85c0c9 |
| rt6d.log | cc59e7278f2ad613d0a53843bae3442540aa1095e2ca13e6e1b368064b57b229 |
| rt6d-candidate.log | 7b663fb20f727c94fbced95494907ccd10fc1154e04d0112fcb5794355f17746 |

## Scope and next work

[HVF application correspondence](../RLT-HVF-004/APPLICATION-CORRESPONDENCE.md) established that the inspected notebooks explicitly request both components. No impact of RT-6D on those notebooks has been established. No physical carbon removal outcome verified. RT-6E geographic interpolation and RT-6F physical-depth correspondence pending.

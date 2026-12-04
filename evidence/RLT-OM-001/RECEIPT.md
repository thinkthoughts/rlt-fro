# RLT-OM-001 — Ocean-metrics evidence received

December 3, 2026. Claude report and runner log received; independent acceptance pending. No upstream publication. Baseline fe6df829e20fc6b3307f50c6de8af976906ff197; integration b42749e1cb8fd50da1b7e160d1f680aacf2ea272. Archive RLT-OM-001.tar.gz; verify SHA256SUMS and pinned bundle on VPS.

| Candidate | Test commit | Candidate commit | Reported verdict |
|---|---|---|---|
| C1 crmsd cancellation | 3015cd72c2173d3f2d5d2c70159784152fec34b0 | cd7ce9f6ab856a68867d93460aba897affb65a8a | PASS |
| C2 deep mean finite-volume divisor | 3b8333d22aa0ed06cf3c89ce2ec37719e8d132b1 | 17f45387eb65233f6dba03c5e70a85940fc3ff20 | PASS |
| C3 integration units | 70a6babbd68e026365502a68185bf59c3304ec69 | cb5775a065cd0cdb54db46b599c90ce066cf342a | HOLD: missing coordinate units and offset-unit refusal policy |
| C4 longitude-seam spatial midpoint | 46cec18a97aae850c4dab0fdcb81fecc7b1e990d | 7305bdee4fa7c808d0f29ce12eb37e3b6abf3b98 | PASS |
| C5 depth-average missing cells | b1661a999aff8fb15817c76fe46c8ff8a7d0794d | f0ab8297a6ba21f4702c816b9360919b8b6c6001 | PASS |

Independent candidate branches, test commit first. Reported baseline rejection counts 8/2/4/5/3, 41 new tests total. Full default suite baseline 8801 passed, integrated 8842 passed, both 31 skips and same 69 xESMF-related failures (reported missing dependency). Runner PASS Git 2.34.1 and 2.43.0; four runner tampering controls detected; Ruff 0.17.5 clean. Slow tests incomplete; xESMF and other pre-commit hooks not verified. Replay with real xESMF where feasible, separately assess C4 wide/disconnected longitude-domain policy and C1 precision/masks; integrate only accepted candidates excluding C3 HOLD. No physical ocean or CDR validation.

Specification questions: Q1 inventory NaNs/coverage; Q2 duration-weighted time means; Q3 intensive-field sum units; Q4 area-weight fallback warnings; Q5 seam-crossing select boxes; Q6 health thickness without interfaces; Q7 coastal KE velocity convention. C3 refusal choices remain separate HOLD. Source report notes Sterbenz subtraction argument conditional on operands within factor two; not a general proof for all input values.

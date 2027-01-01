# The Reading Level Test of Volkan Dagli’s Open Source Repositories

**RLT-DAGLI · pilot report v0.1 · 1 January 2027**

Research lead: Dan Hawkley, RLT-FRO. AI-assisted independent research. This report consolidates existing public evidence; the v6.1 archive has yet to be independently inspected or replayed.

## 1. Pre-RLT inputs

| Public input | Source and scope |
|---|---|
| Paper 7 v6.0 | [Frozen DOI](https://doi.org/10.5281/zenodo.25433516); numerical evidence, manuscript correspondence and exact proof audit |
| Paper 7 v6.1 | [DOI](https://doi.org/10.5281/zenodo.25873642); [GitHub snapshot](https://github.com/pCwOrM/fractal-neural-synthesis/tree/d54db9650470ec4d8e55d40e556982981782e1b8/lean) at `d54db9650470ec4d8e55d40e556982981782e1b8`; release announced by Volkan on January 1 |
| Lean-TR-Law | [Source](https://github.com/pCwOrM/lean-tr-law); scoped computational-law checks |
| Mutalai | [Source](https://github.com/pCwOrM/mutalai); scoped citation and retrieval review |

Private repository material is excluded.

## 2. RLT findings

| ID | Finding | Evidence / scope |
|---|---|---|
| BH-01 | 1,491 telemetry values reproduced, 20 Lean theorems replayed across three checkers; 31/31 VPS checks. | [001A/B report](https://github.com/thinkthoughts/fractal-neural-synthesis/blob/dfe7a960524152cb61501f454c49002d25661b24/rlt/bh-001-report/AUTHOR-REPORT.md) |
| BH-02 | 49/49 VPS checks; overlap predicts entropy under the tested rational Cayley rotation law. No measurable YBE advantage at fixed perpendicular axes; Haar control gap disappears. H5 NOT ESTABLISHED and iSWAP mixed. | [Report](https://github.com/thinkthoughts/fractal-neural-synthesis/blob/dfe7a960524152cb61501f454c49002d25661b24/rlt/bh-001-report/AUTHOR-REPORT.md) |
| BH-03 | Scaled inner-product identity for arbitrary even register width and depth. With S positive under stated assumptions, finite-dimensional normalization gives unitarity. Exact Gaussian-integer model; floating-point error and entropy are separate. Eight headline theorems, 42 helpers, 73/73 VPS acceptance and seven wrong versions rejected. | [PR #10](https://github.com/pCwOrM/fractal-neural-synthesis/pull/10), [acceptance](https://github.com/thinkthoughts/fractal-neural-synthesis/tree/9dde6347433251dcfb83685c2509186f7fd09f4a/rlt/bh-001c-r2-acceptance) |
| BH-04 | Author revised and announced v6.1, included the contributed proof, addressed determinant and matVec correspondence, and reported additional results. GitHub source text of the contribution matches accepted candidate; upstream CI passed. | [README and sources](https://github.com/pCwOrM/fractal-neural-synthesis/tree/d54db9650470ec4d8e55d40e556982981782e1b8/lean), [Lean CI](https://github.com/pCwOrM/fractal-neural-synthesis/actions/runs/53189202918), [paper DOI](https://doi.org/10.5281/zenodo.25873642); independent v6.1 archive replay NOT_RUN |
| LAW-01 | 396 original written theorems, 8,203 differential cases, 86/86 checksums; axiom-report gate corrected in PR #2; merged revision replay 51/51 tests. | [RLT law record](https://rlt-fro.now/RLT-LAW-001/), [PR #2](https://github.com/pCwOrM/lean-tr-law/pull/2); qualified legal review and full separate-kernel coverage remain separate |
| MUT-01 | 77 targeted controls: 45 PASS, 31 FAIL, 1 BLOCKED; reference validity and claim-to-text correspondence distinct. | [Issue #1](https://github.com/pCwOrM/mutalai/issues/1); next scope awaits agreement |

## 3. v6.1 changes and author-reported evidence

- `BlackHoleV61.lean`: 20 headline theorems; authors report unpruned A8 determinant, scaled integer-orthogonal matVec norm/purity invariance and exact glue-code multiplicities. `PublishedCircuitUnitarity.lean`: eight headline theorems and 42 helpers, contributed by RLT. Upstream README advertises zero Classical.choice across 28 headline theorems plus a public helper. Inventory and headline counts differ.
- The author reports the gate-axis braid-residual formula, mean Bloch rotation angles 1.106 versus 2.207 rad (Cayley versus Haar), +0.441 nats at n=10, L=8, and stratified ensemble R² 0.8184 versus 0.0183 for Haar. These are author-reported new results, not independently accepted RLT findings.
- The author reports exact 1,000-step Q[i] arithmetic, physical-equation and uncertainty corrections and disclosure of guided-trajectory overshoot. Physical claims remain separate from the proof and computed record.
- Source text correspondence and upstream green CI checked 1 January. The Zenodo DOI was supplied by Volkan and is listed in the repository; direct archive access was unavailable in this review.

## 4. Reciprocal verification and next steps

The authors accepted the v6.0 review, audited and merged PR #10, and attributed the contribution. The v6.1 publication announcement explicitly acknowledges Dan Hawkley and RLT. This is distinct from independent acceptance of v6.1 or a claim of coauthorship.

[RLT-BH-001D registration](https://github.com/thinkthoughts/fractal-neural-synthesis/blob/a8293019e65f7ee46e8aa77700039b3e8ed30085/rlt/bh-001d/REGISTRATION.md): proposed; execution NOT_RUN. Freeze archive and exact claims, independently replay both proof modules, examine paper-to-theorem alignment, derive/check the reported braid identity with its precise hypotheses, reproduce statistical comparisons, and review literature. Maintain separate records for mathematical relationships, numerical measurements and physical interpretation.

[Conversation status](https://github.com/thinkthoughts/rlt-fro/blob/main/RLT-DAGLI/conversation-status/2027-01-01.md) · [Paper 7 project](https://rlt-fro.now/RLT-BH-001/) · [RLT-RV](https://github.com/thinkthoughts/rlt-rv).

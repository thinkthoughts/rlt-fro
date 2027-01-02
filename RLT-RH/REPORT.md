# The Reading Level Test of the Riemann Hypothesis

**RLT-RH · research entry point · 1 January 2027**  
Research lead: Dan Hawkley, RLT-FRO. AI-assisted research with Claude and ChatGPT.

## Research context

The Riemann Hypothesis concerns the nontrivial zeros of the Riemann zeta function. This entry point organizes the related investigations across manuscripts, source registrations and verification records. The [historical preliminary external-proof audit](/RLT-RH-001/) concerns a different test subject from the December structural reformulation in the RLT repository. Both records are preserved; no external RH proof was used or assessed in the structural reformulation.

## Reading points and results

| Reading point | Result | Evidence |
|---|---|---|
| Convention and written expression | Local definitions of left4, lift5, left5; v2 remains the source of record for the frozen Lean statements. | [v2 LaTeX](https://github.com/thinkthoughts/rlt/blob/e558a7640abb811b8ea940d86c0dd0340ba32cf3/research/rlt-rh-001/sources/rh_invariance_projection_v2.tex) |
| Proved relationship | R3: `Z = left5 Z ↔ RiemannHypothesis`. R4 bridges the strip and Mathlib-style forms using registered N1 and N2. Truth of either side remains an obligation. | [Exact Lean statement](https://github.com/thinkthoughts/rlt/blob/e558a7640abb811b8ea940d86c0dd0340ba32cf3/research/rlt-rh-001/companion/RLTRH001/Bridge.lean); [S6](https://github.com/thinkthoughts/rlt/blob/deb7485f1ee8e0cc8119ec158bdd59569ef3f939/research/rlt-rh-001/ACCEPTANCE.md) |
| Structural deduction | P(A) = A ∩ C, where C is the critical line. P(P(A)) = P(A) follows by intersection idempotence. This holds without zeta facts; Z = P(Z) is the RH-specific question. | [Math Note 01](https://github.com/thinkthoughts/rlt/blob/deb7485f1ee8e0cc8119ec158bdd59569ef3f939/research/rlt-rh-001/MATH-NOTE-01.md); hand proof, outside the twelve S6 statements |
| Complementary selectors | Q(A) = A ∖ P(A); A = P(A) ⊔ Q(A); both maps idempotent, mixed compositions constant-empty. Q(Z) = ∅ is equivalent to R3's left side. | [Math Note 02](https://github.com/thinkthoughts/rlt/blob/82b669b78c4c448176edb443a5d97af17726a313/research/rlt-rh-001/MATH-NOTE-02.md); new hand proof, no Lean replay yet |
| S6 replay | Accepted scope-qualified: 12 statements, 33/33 amended controls, 49 evidence manifest entries verified. Native Lean and raw OxiLean/pinned Nanoda replay succeeded; strict OxiLean comparison FAIL / NOT ESTABLISHED, interrupted run BLOCKED, full RLT-RV deferred. Shared Lean dependencies disclosed. | [S6 acceptance](https://github.com/thinkthoughts/rlt/blob/deb7485f1ee8e0cc8119ec158bdd59569ef3f939/research/rlt-rh-001/ACCEPTANCE.md) |
| S7-R1 | Registry source correspondence and regression accepted; independent VPS 414/414 PASS; CI PASS. Kernel and frozen evidence unchanged. | [S7-R1 acceptance](https://github.com/thinkthoughts/rlt/blob/deb7485f1ee8e0cc8119ec158bdd59569ef3f939/research/rlt-rh-001/S7-ACCEPTANCE.md) |
| v3 | Author accepted revision 2 after editorial review and CI. Supplementary seven Lean statements remain developer evidence. Registry developer and CI checks PASS; independent operator VPS 414/414 PASS, registry merged in PR #27. | [Accepted manuscript PDF](https://github.com/thinkthoughts/rlt/blob/3e5094f2bc36dbf7363992bccf43d4b1683782af/research/rlt-rh-001/manuscript-v3/rh_invariance_projection_v3.pdf); [v3 acceptance](https://github.com/thinkthoughts/rlt/blob/45953a354ff504c4b35d3345cfaa981c1d6c1eb4/research/rlt-rh-001/V3-ACCEPTANCE.md); [registry CI](https://github.com/thinkthoughts/rlt/actions/runs/53095667258); [V3 registry acceptance](https://github.com/thinkthoughts/rlt/blob/88bef1f5bd471529ec7419f8e7669fe677d42a96/research/rlt-rh-001/V3-REGISTRY-ACCEPTANCE.md); [PR #27](https://github.com/thinkthoughts/rlt/pull/27) |

The mathematics is abstract; replay evidence documents computation rather than physical measurement. No new mathematical or machine execution is claimed by this page.

## Publication and next obligations

- Registry candidate `0cf4c6d4046fcb27f6259bcc757b9ccbf05f94f2`: 414/414 independent VPS regression PASS. Registered and merged at `48a671fea81396e097a54f23f5b681b8603d8a2e`.
- Publish the exact accepted PDF (SHA-256 `9fa53bbe5cd716bfd4f3c47983c78e1d7b559137935fd3a4d85caea2cb8c8573`) at the mathematical sites following registration.
- Keep prior manuscript versions, S6 and S7-R1 records, and the separate preliminary audit intact.
- Keep strict comparison and full RLT-RV assurance open, and record new mathematical investigations separately.

[Conversation status](conversation-status/2027-01-01.md) · [translatePi.ai/RH](https://translatepi.ai/RH) · [rh.translatePi.ai](https://rh.translatepi.ai/) · [RLT repository](https://github.com/thinkthoughts/rlt)

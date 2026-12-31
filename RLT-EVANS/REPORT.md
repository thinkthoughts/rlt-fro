# The Reading Level Test of John Evans' Open Source Repositories

**RLT-EVANS · pilot report v0.2 · 31 December 2026**  
Research lead: Dan Hawkley, RLT-FRO. Independent research with AI assistance; not human peer review or an author-endorsed report. This is a consolidated reading of the existing RLT evidence, not a new mathematical or computational execution.

**Result in brief:** RLT reproduced the released PreLean computations, independently examined their underlying mathematical relationships and statement contracts, developed scoped formal results and an alternative geometric proof, audited the later Stage 056 Lean release, and checked a bridge between the Ericksen and monoclinic classification premises. The transverse review reproduced the computational evidence under stricter controls and produced a sealed mathematical investigation of how the monoclinic, transverse and orthotropic classifications relate, including a conditional reduction to 39 monoclinic trial laws. The mathematical review and original joint Stage 056 integration remain open.

## 1. Pre-RLT research intake

“Pre-RLT” denotes the source material at intake to our review, regardless of whether it includes Lean. We retain the author's names and pinned source.

| Upstream material | Pinned input / scope |
|---|---|
| [Monoclinic PreLean](https://github.com/johndtuesday/Incompressible_Monoclinic_Classification_PreLean) | `ad1b2a08ae97b99386fe137b9d7bff0e97853fe7`; manuscript, manifests, computational checks and declaration plan |
| [Monoclinic Stage 056](https://github.com/johndtuesday/Incompressible_Monoclinic_Classification) | `f3ee6f1cbee971b332490dfb650b1ba795d7d4a1`; complete release examined, targeted fresh Lean cone |
| [Ericksen classification](https://github.com/johndtuesday/Ericksen_Classification) | `01f45c0de702b718703aeade8366584ecc1d0c2b`; scoped analysis and composition of the shared isotropic theorem, not a whole-repository audit |
| [Transverse PreLean](https://github.com/johndtuesday/Incompressible_Transversely_Isotropic_Classification_PreLean) | `6e3f80b2442050d3077cdab017c21ac150a6e907`; baseline and strict computational replay, manuscript dependency map, sealed cross-classification mathematical investigation |

The common research question is which universal deformations and material layouts can be sustained in equilibrium for every admissible constitutive law under the stated mechanics assumptions. The source papers, released results and geometric design motivations remain the author's work. The compressible classification and the announced later transverse Lean work are not audited by this report.

## 2. Reading levels

| RLT layer | Application here |
|---|---|
| Convention | Local charts, pressure germs, isochoricity, regularity, geometric constraints and the distinction between a logical axiom and a mathematical premise. |
| Written expression | Compare the manuscript's statements with exact formal targets, compare the C³ and smooth-law predicates, and expose the scope of proof and computation records. |
| Proved relationship | Reproduce calculations, derive force relationships independently, check scoped Lean lemmas, verify a bridge using upstream theorems, and test contracts adversarially. |
| Physical record | No experimental material measurements were supplied or evaluated. Physical validation remains UNSUPPORTED; mathematically universal equilibrium does not establish the real behavior of a particular manufactured material. |

## 3. Findings register

### Monoclinic PreLean

| ID | Type | Finding and result | Evidence / limit |
|---|---|---|---|
| E01 | Reproduction | 43 baseline checks passed: 498 manifest entries, 24 replay groups, 31 commands, 55 register rows. Eight negative controls behaved as intended. | [001A report](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001a/rlt/monoclinic-001a/REPORT.md); same upstream code and SymPy, not a classification proof. |
| E02 | Evidence accounting | The 55 rows contain 52 distinct calculations; nine rows compare stored arrays. Review reads saved outcomes; replay runs computations. Timing fields defeat raw transcript-digest equality. | [001A observations](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001a/rlt/monoclinic-001a/REPORT.md#observations); these qualify interpretation, not mathematical errors. |
| E03 | Independent derivation | Derived force identities and explicit examples: oblique nonzero force, a perpendicular witness for the distinct third test, an obstruction to constant-coefficient reasoning when the opening varies, and a pressure-period obstruction. | [001B](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001b/rlt/monoclinic-001b/README.md); B1–B10 scoped PASS. Overlapping formulas agreed with upstream; B8 oblique witness remains open. |
| E04 | Dependency reading | Traced the three Appendix L questions concerning turn/tilt, moving-center drift and the contact/component reasoning. Independently reconciled selected algebraic and modular checks. | [001C](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001c/rlt/monoclinic-001c/README.md); transport of multiplicities, branch descent and valuation transitions remained unsupported by independent proof. |
| E05 | Statement correspondence | Froze five key targets: Theorem 11.2, Section 12 isotropic input, Theorem 14.1, Table 10, and Theorem 28.1, including 50 proposed interfaces. | [001D](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001d/rlt/monoclinic-001d/README.md); proposition templates in this stage uncompiled, not a proof. |
| E06 | Formal relationship | Five scoped Lean lemmas, including the zero-divergence plane-family result under explicit derivative-rule inputs, with polarization and component-divergence results. | [001F](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001f/rlt/monoclinic-001f/README.md); Init-only proof; Mathlib-real derivative instantiation and external kernel replay NOT_RUN. |
| E07 | Mechanical examples | Twelve exact synthetic atlas points, stress-channel checks, local pressure formulas and explicit witnesses excluding two inadmissible extensions. Two alternate RLT-RV command checks passed. | [001F](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/rlt-monoclinic-001f/rlt/monoclinic-001f/README.md); examples are not general necessity, both computational methods were developed by one author, no physical data. |
| E08 | Mathematical contribution | Real moving-frame and curvature argument for spherical exclusion (Theorem A.2); scoped Lean formalization, symbolic identities and mutation controls. Referee-style AI audit led to corrections and a two-page note. | [003B report](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/559059627898563df275395f361c882ab58d20a9/rlt/monoclinic-003b/RELEASE-REPORT.md), [note](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification_PreLean/blob/559059627898563df275395f361c882ab58d20a9/rlt/monoclinic-003b/Spherical-Exclusion-Theorem-A2.pdf). The project page records a separate VPS replay of 190 declarations, 27 rejected proof mutations and 21 symbolic checks. The negative curvature extension is not fully formalized and does not enlarge Evans's classification. No priority claim. |

### Stage 056 and Ericksen bridge

| ID | Type | Finding and result | Evidence / limit |
|---|---|---|---|
| E09 | Reproduction and architecture | All 556 manifest entries matched; 24 calculation groups reproduced; a fresh 83-module cone for Theorem 11.2 yielded byte-identical archived objects. Whole-release architecture and major theorem dependencies inventoried. | [001E-A baseline](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/28e7fd4f524c5db15ff266bed321ad9a6712523d/rlt/monoclinic-001e-a/REPORT.md), [bounded VPS acceptance](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/278b8c1c3897ca1a2f4079d41da89719bcb39432/rlt/acceptance/MONOCLINIC-001E-A-VPS-RECORD.md); other major theorems rely on archived runs. |
| E10 | Evidence accounting | Two examples described as outside the index were already indexed; 182,654 safe-root entries represented 175,044 distinct names; a reported reachable-constant total was fixed text, not independently recounted. | [001E-A report](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/28e7fd4f524c5db15ff266bed321ad9a6712523d/rlt/monoclinic-001e-a/REPORT.md); no proof count correction inferred. |
| E11 | Mathematical bridge | Smooth-law balance plus isochoricity is equivalent to the C³ incompressibility condition through six polynomial energies and their pressure germs. The Appendix J dimension input is discharged using the existing upstream theorem; interior regularity remains explicit. | [001E-B B05](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/889ac508a38de25a34373a3d108b42390e9567fd/rlt/monoclinic-001e-b/ATTEMPT-004.md); eight checked Ericksen-side declarations. |
| E12 | Interface and verification | Two additional Lean theorems connect Ericksen necessity with the actual Stage 056 SmoothIsotropic source definition relocated in isolation, and supply the premise conditional on interior regularity. Ten adversarial controls were refused at the expected proof line; B07 bounded acceptance passed. | [B07 record](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/97d1f03ab2bcc3e3a33c5374fc42a6f304fd67d6/rlt/monoclinic-001e-b/ATTEMPT-007.md), [custody](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/ca6e006bd19e086647e8c8bd6d58c194e7d14661/rlt/monoclinic-001e-b/B07-EVIDENCE-CUSTODY.md); ten total bridge declarations, no new axioms; same VPS with reused upstream objects. Original Ravel consumer and joint integration NOT_RUN. |

### Transverse PreLean

| ID | Type | Finding and result | Evidence / limit |
|---|---|---|---|
| E13 | Reproduction | 25 records reproduced byte-identically at developer level. A stricter replay found and tested the boundary between actual execution and stored output. | [001A report](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/59088bc3d34c78f6521fb33b01df0d83d924066a/rlt/TRANSVERSE-001A/REPORT.md); T-A08 acceptance NOT_RUN in the evidence reviewed here. |
| E14 | Verification method | Strict replay's 125 registered steps matched expected outcomes, including 13 positives, 46 rejections, 5 refusals, 12 isolation results, 21 liveness checks, 25 sensitivity checks, and 3 limits. | [001B report](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a8e4bcee79cd42b517f5a6347094ea17539c5b77/rlt/TRANSVERSE-001B/REPORT.md); T-B11 acceptance NOT_RUN in the reviewed record; isolation is not detection, replay does not establish classification correctness. |
| E15 | Cross-classification relationship | Written proof that monoclinic universality restricts to transverse universality for either line, the normal, and admissible in-plane directions with angle-dependent coefficients. A partial converse holds in the undeformed body with constant opening; an explicit variable-opening example refutes the unrestricted converse. | [001C proofs, §2](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/PROOFS.md#2-restriction); exact reconstruction and pressure-equivalence argument on the whole incompressibility constraint. Human mathematical review T-C11 pending. |
| E16 | Finite-law sufficiency | The 44 monoclinic trial laws have effective linear rank 40. Four square terms can be removed by linear algebra; a further nonlinear argument proposes that y₂ can also be removed, so 39 suffice. An explicit example establishes the reported necessity of y₇ within the original list. | [001C proofs, §1](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/PROOFS.md#1-the-finite-list); 40-law sufficiency relies on M11.2; 39-law sufficiency also relies on the printed proof and M28.1. Minimum cardinality remains open; T-C11 pending. |
| E17 | Geometric relationship | In the undeformed body, a qualifying tangent line on concentric spheres completes to an orthotropic frame. The report identifies the spherical equation with classical orthogonal equiareal patterns and derives radial independence. | [001C proofs, §3](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/PROOFS.md#3-spheres-and-orthotropic-frames), [literature](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/LITERATURE.md); local smooth fields; the literature establishes prior work; T-C11 pending. |
| E18 | Cross-classification relationship | Conditional written proof that an orthotropic frame is universal exactly when its three lines are individually transverse-universal, for the constitutive classes and placements considered. | [001C proof C3.7](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/PROOFS.md#35-c37-from-x37-proved-conditional-on-theorem-t131-table-t6); the converse depends on Evans's T13.1/Table T6, including the repeated-stretch and smooth-join cases. Supplementary checks were exploratory after freeze. T-C11 pending. |

The [sealed 001C mathematical report](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/REPORT.md) records T-C01–T-C10 as complete; T-C11 (human mathematical review) remains NOT_RUN. It includes written arguments, exact symbolic checks, controls, literature, explicit limitations and the corrections proposed for the earlier meeting brief. T-A08 and T-B11 remain separate independent acceptance obligations. The report claims no priority over the cited literature.

## 4. Reciprocal verification and source ownership

The recorded PASS statuses refer to scoped work, not a single aggregate score for John Evans or his repositories. The PreLean note, symbolic checks, RLT-RV command evidence, Lean checks and operator VPS runs have different trust boundaries. The recent bridge acceptance rechecked three prior archive digests and fresh pinned source worktrees on the operator VPS; it did not rerun the full upstream dependency build or a separate kernel. Reported independent derivations and AI audits do not substitute for human review.

The two full Lean projects have 2,467 overlapping public Ericksen names. The small isolated relocation preserves the actual interface body and uses an import-only adapter; a joint-library build remains unexecuted. [Shared-source integration plan](https://github.com/thinkthoughts/Incompressible_Monoclinic_Classification/blob/ca1debda1f2df02f37c9f374ac1de00d6f424a1c/rlt/monoclinic-001e-b/B04-INTEGRATION-PLAN.md).

## 5. Findings across repositories

The isotropic classification is a shared input for placement necessity, rather than a result needed by every layout theorem. The verified bridge is a candidate way to share this input without silently changing the regularity class. A future combined build could avoid duplicate source ownership and clarify downstream dependence in transverse and monoclinic classification. No full joint integration or unconditional classification is reported.

## 6. What RLT adds

- Independent reproducibility and evidence interpretation, before or after formalization.
- Explicit mathematical statement contracts, derivations, counterexamples and scoped proof contributions.
- A readable findings register and preserved evidence enabling others to challenge or replay checks.
- Specific cross-repository mathematical and architectural questions.

Next: discuss the proposed source-sharing interface with John, choose a bounded joint consumer check, compare A.2 correspondence and review the 39-law and orthotropic arguments against his classifications. T-A08/T-B11 acceptance, T-C11 human mathematical review, physical correspondence and full independent kernel verification are distinct remaining obligations.

## 7. Existing project and evidence pages

[Current conversation status](https://github.com/thinkthoughts/rlt-fro/blob/main/RLT-EVANS/conversation-status/2026-12-31.md) · [001C mathematical report](https://github.com/thinkthoughts/Incompressible_Transversely_Isotropic_Classification_PreLean/blob/a2a931a86f90b0bee6f4c3f9a67ec6867f4891b3/rlt/TRANSVERSE-001C/REPORT.md) · [Monoclinic PreLean research](/RLT-MONOCLINIC/) · [Stage 056 bridge research](/RLT-MONOCLINIC-LEAN/) · [Report template](../RLT-REPORT-TEMPLATE.md) · [RLT-RV](https://github.com/thinkthoughts/rlt-rv)

The two-page note is a linked deliverable of E08, not the whole RLT report. All findings summarize existing records and do not modify the source papers. Branch links in the pilot are navigational links to existing reports; the scoped upstream pins are stated above. This pilot should be reviewed and evolved before it becomes the standard public presentation. The earlier v0.1 report remains available in [Git history](https://github.com/thinkthoughts/rlt-fro/blob/73c4bec72fb89d6b20e507e60c4b18a0e947ab97/RLT-EVANS/REPORT.md).

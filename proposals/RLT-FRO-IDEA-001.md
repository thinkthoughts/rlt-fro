# Reading Level Test — Verification Infrastructure for Mathematics, Computation and Science

**RLT-FRO-IDEA-001 · Working draft v0.1 · December 1, 2026**

**Status: In progress — not submitted.** Proposed independent Focused Research Organization; no funding, affiliation or endorsement by Convergent Research is established.

**One-line summary:** Develop open-source verification infrastructure connecting mathematical claims, kernel-checked proofs, scientific software implementations and reproducible experimental evidence.

## The infrastructure gap

Scientific software translates mathematical relationships into executable calculations and ultimately into claims about observed systems. Each translation introduces a distinct verification obligation. A valid theorem may describe the wrong implementation; a numerically accurate component may fail an existing integration benchmark; a successful simulation may lack independent physical validation.

Proof assistants, numerical libraries, continuous integration and reproducibility tools address parts of this problem. What remains to be established is a practical, reusable infrastructure connecting their evidence: exact source identities, written assumptions, formal statements, proof dependencies, numerical measurements, implementation correspondence and scoped acceptance decisions. Today these relationships often require bespoke investigation and review for each software project.

Reading Level Test (RLT) proposes to develop that infrastructure as a public good, with maintainers and scientific researchers as its primary users.

## Proposed technical program

The FRO would deliver an open, versioned claim-and-evidence specification, a small independently checking proof kernel for supported logical fragments, and adapters to existing systems such as Lean. It would develop reproducible numerical and source-correspondence checks, adversarial regression harnesses, and reports suitable for code review and continuous integration. It would not attempt to replace mature proof assistants, scientific software or domain experts.

Every record would distinguish the claim being checked, the evidence available, the acceptance criterion and the limits of the result. Physical measurements and scientific interpretation remain independent obligations. The software and documentation would enable downstream maintainers to reproduce a result, identify an unsupported claim, and review a correction without accepting a broad certification of the entire system.

## Existing demonstration

RLT's ocean-modeling research provides an initial use case. At pinned UCLA-ROMS revisions, operator-reproduced experiments examined an SM09 numerical-stability correction: six mathematical obligations checked in Lean, 116,756 standalone numerical evaluations against an 80-digit reference, 133 registered region and context expectations, four complete regenerated Fortran translation units, and fifteen execution-backed adversarial expectations. The original exact integration benchmark remains FAIL for the numerical correction, despite improved bounded numerical accuracy. Independent third-party reproduction remains pending.

Two separate contributions addressing GNU Fortran compilation and failure propagation have been submitted upstream. Their acceptance is distinct from the research verification verdicts. Other exploratory work on proof-certificate checking, quantum error correction and formal statement fidelity provides possible additional test cases, not commitments by external partners.

Evidence: [RLT-ROMS-004](https://rlt-fro.now/RLT-ROMS-004/), [UCLA-ROMS integration record](https://rlt-fro.now/RLT-ROMS-001/), [RLT source](https://github.com/thinkthoughts/rlt).

## Proposed milestones and success criteria

The following is a preliminary three-year engineering plan, subject to discovery with prospective users and funders.

| Phase | Proposed measurable deliverables |
|---|---|
| Year 1 — Establish | Publish v1 claim-and-evidence specification and reference verifier; release an ocean-modeling demonstrator with independently replayable proof, numerical and source records; obtain at least one external clean-host review. |
| Year 2 — Generalize | Release adapters for at least two distinct scientific software workflows beyond the initial demonstrator; conduct adversarial tests against registered failure modes; evaluate reviewer effort, replay cost and false acceptance against explicit baselines. |
| Year 3 — Transfer | Deliver stable interfaces, versioned reference cases, integration guides and training; demonstrate independent operation in at least three external workflows, subject to partner participation; agree on maintenance and governance with downstream users. |

These are proposed targets, not completed results or confirmed partnerships. Early discovery would establish baselines and determine whether the targets and time horizon are realistic. Success requires independently inspectable evidence and downstream adoption, not merely theorem counts or the number of submitted pull requests.

## Why a Focused Research Organization?

The proposed work is an engineering-intensive, cross-disciplinary infrastructure effort. It combines formal methods, scientific computing, software reliability, reproducibility and product adoption. Individual research projects can demonstrate methods, but sustained shared engineering and maintenance are needed to make them useful across research teams.

A dedicated, time-bound nonprofit FRO could coordinate this work, publish open tools and reference datasets, and transfer mature components to existing scientific communities. A prospective team would include technical leadership, proof and specification engineers, scientific software engineers, domain specialists and developer-facing adoption support. Team size, budget, staffing and institutional arrangements require further scoping. No existing organization or named collaborator is represented as committed.

The objective is to reduce the cost of establishing reliable correspondence between mathematical claims, executable software and scientific evidence, enabling researchers to inspect and improve the infrastructure on which their work depends.

---

**Working draft notes (exclude from final submission):** Confirm the infrastructure gap with maintainers; assess overlap with existing verification initiatives; refine scope, measurable baselines, budget, team and sustainability plan; verify all referenced results and current PR statuses. Select NSF Tech Labs and UK residency preferences, funder-sharing consent and personal contact details only at submission. Review the current privacy notice. Do not include confidential or unfiled IP. Render the approved proposal as a 1–2 page PDF before submission.

Convergent Research: [About FROs](https://www.convergentresearch.org/about-fros) · [Get involved](https://www.convergentresearch.org/get-involved).

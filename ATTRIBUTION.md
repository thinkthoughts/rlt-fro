# Contribution Attribution Policy

**Version 1.1 · 2026-12-02**  
**Canonical policy:** this repository document. [Published reading page](https://rlt-fro.now/attribution/).

## Principle

**Specification → Implementation → Verification → Attribution.**

Scientific contributions begin with specifications. Identify the accountable human researcher, the research method actually used, the originating mathematics and sources, the people and tools that performed each step, and the evidence for each verification claim.

**Standard RLT attribution:**

> Dan Hawkley — research and software contributions using Reading Level Test (RLT).

Dan Hawkley is the researcher and contributor. **Reading Level Test (RLT)** is the research framework and methodology. **RLT-FRO** names the research program and publication context; it is not a separate person and should not be presented as an incorporated entity without evidence.

## 1. Originating research and specifications

Identify the person or group responsible for the problem formulation, definitions, equations, assumptions, intended correspondence and acceptance criteria. Use the standard RLT attribution when Dan Hawkley's contribution actually uses RLT.

Respect upstream authors, maintainers, collaborators, original code and established mathematics. Naming RLT-FRO does not establish authorship of their work.

## 2. Mathematics and literature

Cite relevant original papers, formal statements, theorems, sections, specifications and research records. Cite an RLT paper when its content materially supports the work, not as a signature on unrelated changes.

Distinguish mathematical identities, formal theorems, engineering requirements and empirical scientific assumptions. Label background references as background.

## 3. Implementation and contributors

Record repository, file/function, base and candidate commit identifiers, change objective, responsible people and reproducible tests. Distinguish **proposed**, **submitted**, **under review**, **accepted** and **merged**; submission is not acceptance.

## 4. AI assistance and human accountability

Disclose each AI system that materially helped with research discussion, implementation, test design, execution, review, documentation or PR preparation. Describe its actual role accurately. Tool-assistance disclosure does not replace source citations, human attribution or evidence.

Do not claim that the human personally ran tests when the records show tests were executed by an AI-assisted session. Do not call an audit fully independent if the auditor helped author the implementation; describe its actual separation and adversarial method.

Follow each recipient repository's applicable contribution and AI disclosure policy, including requirements for commit trailers, PR descriptions and reviewer replies.

## 5. Verification boundaries

- **Formal:** identify theorem, prover, kernel, assumptions and checked artifacts; claim kernel verification only when completed.
- **Source and compilation:** record version, toolchain, flags and outcomes, including failures.
- **Numerical:** record inputs, reference methods, errors, tolerances, comparisons and whether independent replay occurred.
- **Physical:** separate measured observations from simulations, bookkeeping conventions, mathematical proofs and unsupported extrapolations.

Unreproduced benchmarks, unavailable inputs and unresolved acceptance decisions remain explicit.

## 6. Minimum contribution record

1. Originating specification and accountable researcher(s).
2. Relevant papers, theorems, research records and upstream sources.
3. Change description, repository and pinned base/candidate commits.
4. Research method actually used, implementers, testers, reviewers and AI roles.
5. Verification methods, results, limitations and unresolved issues.
6. Upstream PR status and observation date.

## 7. Example: UCLA-ROMS

**Research attribution:** Dan Hawkley — research and software contributions using Reading Level Test (RLT). See [RLT-ROMS-001](RLT-ROMS-001/).

**Engineering contributions:** [CESR-lab PR #112](https://github.com/CESR-lab/ucla-roms/pull/112) addresses Fortran preprocessing and compilation; [PR #113](https://github.com/CESR-lab/ucla-roms/pull/113) addresses failure propagation and diagnostic logs. No kernel proof of these code changes is asserted.

**Evidence and tools:** Credit Claude and ChatGPT according to their actual contribution to each PR. Preserve recorded build and comparison environments. The independent audit could not retrieve Git LFS benchmark inputs; earlier operator-reported Rivers_ana benchmark results remain attributed separately.

## 8. Reuse and status records

This Markdown document is the **source-of-truth policy**. The [website attribution page](https://rlt-fro.now/attribution/) presents it for readers. Other RLT sites can link here and publish application-specific supplements. Upstream contribution, citation and AI disclosure policies continue to apply.

For status definitions use [CONTRIBUTIONS.md](CONTRIBUTIONS.md); for individual records see [contributions.json](contributions.json). Research source: [thinkthoughts/rlt](https://github.com/thinkthoughts/rlt).

PR-specific supplement: [AI Policy — RLT Pull Requests](AI_Policy_RLT_Pull_Requests.md) · [Reading page](https://rlt-fro.now/ai-policy-rlt-pull-requests/).

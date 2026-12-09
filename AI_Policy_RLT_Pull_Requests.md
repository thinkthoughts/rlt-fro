# AI Policy — RLT Pull Requests

**Version 1.0 · 2026-12-09**

Canonical supplement to the [Contribution Attribution Policy](ATTRIBUTION.md). Applies to pull requests prepared through Reading Level Test (RLT). Recipient repository rules take precedence; if AI-assisted contributions are prohibited, do not submit them.

## 1. Human accountability

Dan Hawkley directs the RLT research program and is accountable for submissions made under his account. RLT is a research methodology, not a person or an assertion of organizational affiliation. AI systems assist with specified tasks; they do not independently authorize submissions or maintainer acceptance.

## 2. Disclose actual AI roles

Identify each materially involved AI system and its role: specification discussion, source inspection, implementation, test design, execution assistance, review, documentation or PR preparation. Preserve applicable co-author trailers and upstream attribution. Do not describe AI-generated work as exclusively human-written or claim personal execution without evidence. Do not imply independence where reviewers share prior conclusions, implementation work or test design. Distinguish a separate replay environment from an independent discovery or blinded review.

## 3. Verify before submission

Pin the baseline and candidate source; state the defect and intended change; preserve relevant tests, negative and positive controls, toolchain and dependency identities, actual outcomes and limitations. Use reproducible evidence where feasible. Separate mathematical proof, source correspondence, numerical comparison, simulation and physical observation. A checksum establishes artifact identity, not correctness; a clean merge establishes compatibility of source changes, not passing integration tests. Record skipped, expected-failure and separately executed tests explicitly. Do not claim unperformed verification.

## 4. Keep upstream contributions focused

Prefer one defect or coherent change per PR. Explain the reproduction, proposed behavior, tests and relevant limitations. Cite original sources and upstream authors. Provide concise AI disclosure in the PR itself, plus a link to this policy for methodology; a policy link alone does not satisfy recipient disclosure requirements. Do not add research artifacts to an upstream patch unless relevant and welcome. Respect maintainer decisions, licensing and repository-specific contribution rules.

## 5. Minimum PR disclosure

> Research and contribution: Dan Hawkley, using Reading Level Test (RLT). AI assistance: [systems and actual roles]. Verification: [pinned source, executed checks and limitations]. Policy: https://github.com/thinkthoughts/rlt-fro/blob/main/AI_Policy_RLT_Pull_Requests.md

Replace all placeholders with contribution-specific facts. Link the relevant research record when available. No AI-generated claim is accepted solely on the basis of model agreement.

## 6. Example — RLT-MARQOV-001

Claude assisted with the original assessment, harness and patch; ChatGPT assisted with review, replay procedures, candidate verification design and PR preparation; Dan directed the work and executed the supplied VPS commands. The separate VPS replay reused the original harness, with a candidate-specific verifier pin, rather than constituting a blinded independent discovery. Both baseline and candidate passed 10,800 differential comparisons each; the candidate suite recorded 2,533 passes plus one separately passed proxy test, 21 skips and two expected failures. Lean results concern specified mathematical relationships, not a proof of the entire SDK or physical quantum hardware. Candidate commit: `ce175c1335630a5789f86b30ca0ec0bdcd8884e6`. Integration CI on the newer upstream main was not yet verified at publication of this policy.

## 7. Status and revisions

Submission is not acceptance. Use [CONTRIBUTIONS.md](CONTRIBUTIONS.md) for status definitions. Preserve historical verification records and record corrections explicitly. This policy is versioned in Git; website copies are reading versions, not independent authorities.

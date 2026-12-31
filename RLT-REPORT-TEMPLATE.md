# Reading Level Test report template

**Version:** 0.1 · working template · 31 December 2026  
**Purpose:** communicate what RLT found, not merely which implementation, theorem prover or paper was reviewed. Apply this template to open research repositories, software, formal mathematics and other reproducible research.

## Input and output

**Pre-RLT input** is the pinned upstream material as encountered by the independent RLT review: source, manuscript, specifications, proofs, computational artifacts or records. “Pre-RLT” is a relative workflow label used by RLT, not a claim that the author has not previously verified the work or a renaming of their repository. Preserve the input and credit its author.

**RLT output** is a separate report, evidence register and (when appropriate) companion artifacts. RLT may reproduce a result, derive a relationship, find a discrepancy, prove a formal statement, test a checking procedure or identify an unresolved boundary. None of these requires editing the author's paper.

## Report structure

# The Reading Level Test of [author / project's] [scoped source collection]

- Research lead and contributors; AI assistance and review roles.
- Report version/date, exact upstream scope and links, source pins, included/excluded repositories.
- One-paragraph result summary: the findings that matter to a reader, and the largest remaining limitation.

### 1. Pre-RLT research intake

What was supplied, what the research claims, what evidence already exists, which definitions and assumptions are adopted. Preserve the distinction between the author's results and RLT's work. Do not use historical source counts as fresh verification counts.

### 2. Reading levels and method

Use the four RLT layers to explain the scope of the investigations:

| Layer | What is being read or checked | Report evidence |
|---|---|---|
| Convention | Definitions, notation, units, domain, explicit assumptions and source context | Pinned definitions, statement contract, input inventory |
| Written expression | Exact formulation and scope of claims; manuscript-to-code or data correspondence | Statement map, substitutions, counterexamples, scope controls |
| Proved relationship | Mathematical or computational support for the written relationship | Derivations, proof checks, computation receipts, dependencies and replay |
| Physical record | Correspondence to measured or observed reality, if applicable | Measurement provenance, units, uncertainty, empirical validation |

A result may span several layers. Do not give a numerical reading-level score or imply that a proof establishes physical truth. For inapplicable layers use NOT_APPLICABLE with a reason; for missing evidence record NOT_RUN, BLOCKED or UNSUPPORTED with scope. Verification and validation remain distinct.

### 3. Findings register (the main result)

One row per substantive finding, not one row per command. Use stable IDs and versioned evidence links. A stage label is provenance, not a substitute for a readable result.

| Finding | Type | Evidence and scope | Verdict | Benefit / limitation |
|---|---|---|---|---|
| [ID and result] | Reproduction / independent derivation / formal relationship / discrepancy / boundary / control / contribution | [source pin, exact statement, method, evidence] | [scoped status] | [what is established and what is not] |

A separate note, formal lemma, executable harness, patch or graph is a deliverable attached to a finding; it is not the full report.

### 4. Reciprocal verification and trust

For each evidence route, distinguish developer execution, operator replay, separate-machine replay, different checker/kernel, and independent human review. Describe dependencies and reuse. Record actual control expectations, refusals, failures, omissions and evidence custody. Do not aggregate unlike metrics or call an expected acceptance/refusal a mathematical proof. Separate explicit hypotheses from kernel axioms.

### 5. Findings across repositories

Explain cross-project connections or differences in assumptions/distributions. Distinguish a verified bridge from an architectural proposal, exploratory comparison or untested implementation. Include an exact statement or a short intelligible example when helpful.

### 6. What RLT adds and what remains open

Group reproducibility, mathematical contributions, evidence-accounting findings and unresolved questions. Describe the next measurable obligation and acceptance boundary. Say whether physical evidence, full builds or human review were actually available.

### 7. Evidence and attribution

Link the original work, RLT evidence registers, reproducible instructions, pinned artifacts and custody records. Preserve failed attempts. Declare known limitations, deviations and contributor roles. Never imply upstream acceptance, collaboration, priority, or institutional endorsement without evidence.

## Presentation rules

- Lead with findings in human-readable language; place code, logs and detailed obligation tables in appendices or linked evidence pages.
- Report the scope of each verdict. Avoid blanket ratings of an author or repository.
- Preserve upstream material and prior reports; update the RLT report as a new revision with a dated change record.
- A single author-level report may aggregate several scoped repository reviews. It must not imply comprehensive coverage of repositories that were not examined.
- Research status is independent of outreach; no claim of acceptance based on contact alone.

Pilot: [The Reading Level Test of John Evans' Open Source Repositories](RLT-EVANS/REPORT.md).

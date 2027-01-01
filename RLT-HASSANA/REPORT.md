# The Reading Level Test of Hassana Labs’ Quantum Circuit Research

**RLT-HASSANA · context v0.1 · 1 January 2027**  
Research lead: Dan Hawkley, RLT-FRO. AI-assisted research, developer evidence sealed; independent acceptance NOT_RUN. This is a consolidated reading of the existing evidence, not a new execution or author-endorsed result.

## Intake and research question

Maggie and Leon Chlon, [*Proof-Gated Agents Discover Full-Distance Quantum Error-Correction Circuits*, Zenodo v1](https://doi.org/10.5281/zenodo.25296188), report exact fault distances 12 and 18 for gross and two-gross X/Z memory circuits and 5 for a real-T magic-state cultivation circuit. RLT examines the exact written claims, formal statements, fault conventions, circuit-to-model correspondence and scope of machine evidence.

- [Pinned upstream Lean repository](https://github.com/leochlon/full-distance-bb-lean/tree/7583c7b356fb837e9d3c5e14358b39ad2acf2207)
- [Pinned circuit dataset](https://huggingface.co/datasets/leochl/full-distance-bb-circuits/tree/e276eced5f7669fec8c98246bdf7e214f78ffada)
- [RLT preregistration](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/PREREGISTRATION.md), [Amendment-001](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/AMENDMENT-001.md)
- [001A intake](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001A-INTAKE-002.md), [manifest](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001A/ARTIFACT-MANIFEST.json)
- [001B sealed developer results](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001B/RESULTS.md) (candidate `6703eb7eb542184498a589510bdf0385cebd9ea3`, pre-execution freeze `a3b28fa1edf4c702affd2092680ac8c82a850306`).

## Reading levels

| Layer | Application |
|---|---|
| Convention | Fault alphabets, distinct locations, noise placement and accepted logical failure. |
| Written expression | Source bytes, published claims, exact Lean statements and the distinction between model tables and circuit semantics. |
| Proved relationship | Library object reproduction, axiom audit, checker replay, witness evaluation and complete individual effects. |
| Physical record | Circuit models and computational receipts are evaluated here. Hardware measurements are a separate obligation. |

## Results and evidence boundary

| Finding | Developer record and scope |
|---|---|
| Artifact intake | 158 Git files, 50 dataset files and manuscript acquired and hashed. Four BB circuit hashes match every hash-bearing publisher record. Separate review verified the evidence seals and reacquired eight circuit/witness files with matching hashes. Owner archive remains pending. |
| Library proof replay | 91/91 modules compiled to byte-identical publisher objects (66 gross, 25 two-gross); 24 selected targets accepted by Lean, Nanoda and OxiLean (outside its pinned header). Dependency completeness NOT_ASSESSED. Mathlib cache and exporter version disclosed. |
| W — legal witnesses | Six witnesses passed: two 12-fault witnesses for each gross basis and one 18-fault dataset witness for each two-gross basis. These supply upper bounds within the circuit model, not lower bounds. |
| E — complete effects | Each alternative mapped; RLT and Stim sets agree. Stim is also the publisher extractor. Comparison to the withheld Lean tables BLOCKED. |
| N — numerical count | Four distinct nonzero column counts match: 44,352 each gross; 268,942 / 267,146 two-gross X/Z. Count agreement alone leaves column identity and map coverage open. |
| A2 — noise placement | FAIL all four as registered. Gross has 67 TICKs and 68 counted layers; zero placement violations reported. Two-gross has 2,304 extra idle locations per file outside the frozen rule; supplementary check reports 6,912 zero-effect alternatives per file. Original verdict retained. |
| Controls | 17 control IDs ran as expected after corrected replay; five wait on withheld materials. Count-preserving detector exchange changes effects; location omission and CNOT reversal survived a set-only check but were detected by other checks. Statement and axiom policies rejected inappropriate claims. |
| Deviations | Initial replay driver failed to compile two controls; original record preserved, corrected full run recorded. Supplementary work chosen after freeze remains supplementary. |

Full tables, per-checker scope, and resource measurements: [001B results](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001B/RESULTS.md), [resource estimate](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001B/RESOURCE-ESTIMATE.md).

## Claims that remain open

H1 gross physical distance 12, H2 two-gross physical distance 18, H2-F fault-model distance 18, and H3 real-T cultivation distance 5 are **BLOCKED**. The concrete two-gross circuit bridge is absent from the materials inventoried; the cited theorem is `ExactDistance RawX.model 18 ∧ ExactDistance RawZ.model 18`. The original H2 physical claim remains intact. RA-1, equivalence of the cultivation reset alphabets, is **UNPROVED**.

Missing evidence: 134,030 generated files for the advertised gross/two-gross builds (about 0.69 GB); concrete two-gross bridge; full real-T proof package and source binding. The manuscript and dataset count reset alternatives differently. Gross dataset/Lean witness sets differ and were tested separately. See [correspondence requirements](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001A/CORRESPONDENCE-REQUIREMENTS.md).

## Next gate

Execute the [owner archive procedure](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001B/ARCHIVE-PROCEDURE.md) and [independent acceptance](https://github.com/thinkthoughts/full-distance-bb-lean/blob/6703eb7eb542184498a589510bdf0385cebd9ea3/rlt/RLT-HASSANA-001/001B/ACCEPTANCE.md) on frozen inputs; adjudicate A2 without rewriting the original. Request missing materials when authorized; register resource limits for a pilot before full certificate replay. New bridge proof construction and cultivation execution are not yet authorized. Separate hardware claims would require experimental evidence.

[Conversation status](conversation-status/2027-01-01.md)

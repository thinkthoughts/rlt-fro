# The Reading Level Test of Higher Category Formalization’s Open Source Repositories

**RLT-HCF · initial report v0.1 · 1 January 2027**  
Research lead: Dan Hawkley, RLT-FRO. AI-assisted independent research. This report consolidates recorded HTT evidence and establishes the context for proposed RLT-HA-001A. No new proof execution or human source verdict was performed for this report.

## 1. Pre-RLT research intake

Higher Category Formalization develops Lean formalizations of Jacob Lurie's Higher Topos Theory (HTT) and Higher Algebra (HA), among other projects. Its public findings register distinguishes reports of source discrepancies from mathematical and implementation evidence. The original mathematics, formalizations and upstream reviews belong to their respective authors and contributors.

| Repository / reference | Scope and pin |
|---|---|
| [Higher Topos Theory upstream](https://github.com/higher-category-formalization/higher-topos-theory) · [RLT fork](https://github.com/thinkthoughts/higher-topos-theory) | Historical PR #1986 candidate `280e3573f495e30c0a20d8ab776b432878d447ef`, base `6a9de5772cae0e0707afff758f9b370d7a184f06`; bounded exact-head replay. |
| [Higher Algebra upstream](https://github.com/higher-category-formalization/higher-algebra) · [RLT fork](https://github.com/thinkthoughts/higher-algebra) | Fork main and upstream main both `ee4b1374390ea66988f0f8821793f05d5fcaeb3a` at the 1 January intake; new study proposed, not yet executed. |
| [Shared Lean formalizations](https://github.com/higher-category-formalization/lean-formalizations) · [RLT fork](https://github.com/thinkthoughts/lean-formalizations) | Dependency context; no separate whole-library assessment. |
| [Coordination Hub](https://github.com/higher-category-formalization/synthetic-and-analytic-higher-categories) | Work-unit, review and integration coordination; reference only. |
| [Findings register](https://github.com/higher-category-formalization/.github/blob/c722ed3d1bf66baf367dbe6fe934555c20ba4afa/profile/FINDINGS.md) | Organization profile document, not a separate mathematical codebase; pinned at `c722ed3d1bf66baf367dbe6fe934555c20ba4afa`. |

The register snapshot lists 219 preliminary HTT reports (34 with recorded human source checks) and 49 HA reports (0 with recorded human source checks), plus 10 HTT Lean implementation reports. These are upstream inventory and review-progress figures, not RLT verification counts or an estimated error rate.

## 2. Reading levels and method

| Layer | Reading here |
|---|---|
| Convention | Definitions, universes, size conventions, assumptions, exact source edition and dependency pins. |
| Written expression | Compare the printed statement or proof passage, reported discrepancy, Lean specification and elaborated theorem type. Keep literal, corrected, conditional and specialized forms distinct. |
| Proved relationship | Check what the proof establishes; native Lean replay, independent checker outcomes and explicit negative controls are separate records. |
| Physical record | NOT_APPLICABLE to the scoped abstract mathematics. Build logs and export hashes are computational evidence, not measurements of a physical phenomenon. |

Follow the [RLT report template](https://github.com/thinkthoughts/rlt-fro/blob/918c0fddef7b53701c48d17b49d8cbfa3a9daf39/RLT-REPORT-TEMPLATE.md).

## 3. Findings from the historical HTT study

| ID | Type | Finding | Evidence and scope |
|---|---|---|---|
| HCF01 | Reproduction | HTT PR #1986 warning-fatal targeted build: 19,735 jobs; full native build: 27,361 jobs; native audit and registered mechanical checks passed. | [VPS checkpoint](https://github.com/thinkthoughts/higher-topos-theory/blob/4ed575053dffc1bb1046023291ba54a7f6a54edb/research/rlt-htt-001a/VPS-CHECKPOINT.md). Warm-start exact-base cache, changed outputs removed; not a cache-free build. |
| HCF02 | Statement correspondence | Headline mappings for HTT 5.5.3.13 and 5.5.3.14 and named provider interfaces checked within the Book's fixed universe convention. | [Source correspondence](https://github.com/thinkthoughts/higher-topos-theory/blob/4ed575053dffc1bb1046023291ba54a7f6a54edb/research/rlt-htt-001a/SOURCE-CORRESPONDENCE.md). Partial source-applicability assessment; no complete semantic audit. |
| HCF03 | Independent checker disagreement | Genuine Lean 4.36.0 export: OxiLean reported 69,114 verified, 84 rejected, zero unsupported. All 84 rejections traced to one inherited Mathlib declaration, 83 propagated; 23/28 named targets verified. | [VPS checkpoint](https://github.com/thinkthoughts/higher-topos-theory/blob/4ed575053dffc1bb1046023291ba54a7f6a54edb/research/rlt-htt-001a/VPS-CHECKPOINT.md). Native replay passed. Full independent proof acceptance not established. |
| HCF04 | Checker reproduction | Isolated Mathlib witness: 554 verified and one rejected under the original export; the matched Lean 4.37.0-rc1 Mathlib run reproduced one rejection (545 verified). Fresh native compilation succeeded. | [Investigation report](https://github.com/thinkthoughts/rlt-rv/blob/41a1c67822c687ed075b8d991b0a3d350b25da42/docs/RLT-OXI-HTT-001-OPAQUE-HINT-REPORT.md). Version skew is insufficient to explain the isolated result. |
| HCF05 | Minimal counterexample to checker completeness | Native Lean accepted two safe definitions and proofs differing in reducibility hint and declaration names. Under strict matched headers, OxiLean verified the regular-hint export (5/5) and rejected the opaque-hint theorem (4 verified, 1 rejected). | [Original fixture and exports](https://github.com/thinkthoughts/rlt-rv/tree/479af2cab853e39130c7567e64a44e2f80f92fd5/docs/rlt-oxi-htt-001); [upstream issue #9](https://github.com/cool-japan/oxilean/issues/9), open without comments at the 1 January recheck. Suspected reduction discrepancy; no patch tested. |
| HCF06 | Verification boundary and stopping rule | A separate negative-control identity criterion did not pass; the full independent verification gate remained incomplete. A separate upstream reviewer had already reported exact-head PASS for local correctness and source applicability, so RLT stopped rather than duplicating the review. | [Exact-head stop record](https://github.com/thinkthoughts/higher-topos-theory/blob/4ed575053dffc1bb1046023291ba54a7f6a54edb/research/rlt-htt-001a/EXACT-HEAD-STOP.md). This does not establish an HTT proof defect. |

Upstream [PR #1986](https://github.com/higher-category-formalization/higher-topos-theory/pull/1986) merged 27 December 2026 at the tested head; merge commit `216d3e0c7a702096b411429ecd0a5c5a79e688af`. RLT did not author the PR or submit a duplicate review. The historical candidate replay is not a fresh replay of the merged tree.

## 4. Connection between the repositories

The HA intake documents specify Lean 4.36.0 and a single direct dependency on HTT at `4d9f02a3e067a81d4ee297dd304b4a8c05ef37fe`; its pinned Mathlib revision `fc4f59e577feb1a4956671bc04ac18aaaf8cd842` is the same revision used in the historical HTT replay. See [HA dependency baseline](https://github.com/thinkthoughts/higher-algebra/blob/ee4b1374390ea66988f0f8821793f05d5fcaeb3a/docs/dependencies.md). HA's specification and proof libraries separate source statements from proved relationships. The shared Mathlib pin makes the checker discrepancy relevant to future verification planning, not evidence that any HA declaration triggers it. Use the HA pin rather than substituting the earlier HTT candidate.

## 5. What remains open: proposed RLT-HA-001A

First freeze the HA source, exact edition (Higher Algebra, 18 September 2017), the selected source reports, the corresponding catalog entries and statement/proof paths, human-review protocol and evidence/stop criteria. Review the live Hub decisions and scope exceptions. Proposed initial unit: one of the [three source passages](https://github.com/higher-category-formalization/.github/blob/c722ed3d1bf66baf367dbe6fe934555c20ba4afa/profile/REVIEW-HA.md) invited by the maintainers, preferably Corollary 2.3.1.7, printed p. 245, on the smash-product unit ([Hub #4442](https://github.com/higher-category-formalization/synthetic-and-analytic-higher-categories/issues/4442)). Final sample selection and execution require a separate registration and approval.

- Human source check: Dan reads the source before seeing the issue's explanation; his own reason, scope and consent remain distinct from AI assistance.
- Report correspondence: compare the printed wording, issue and guide separately; record supported, partial, disputed or inconclusive at the claim level.
- Formal correspondence: if a matching Lean declaration exists, compare hypotheses, universes, statement and proof separately. Freeze the selection before running tests. Record unavailable declarations or dependencies explicitly.
- Replay: run scoped native and independent checks where available, recording exporter/checker compatibility, full dependency closure and controls. Measure resources before large builds.
- No changes to formalization, coverage ledger, dependency lock, Hub work claims, upstream submissions or human-credit record are authorized by this initial report. Upstream code work follows the contributor/claim protocol.

## 6. Attribution and evidence

The upstream researchers and contributors own the source work. RLT's historical contribution is the separately scoped reproduction and checker investigation, with [upstream issue submission record](https://github.com/thinkthoughts/rlt-rv/blob/87bf1c5870de9cd3342de43b2494fa4511baeb71/docs/RLT-OXI-HTT-001-UPSTREAM-ISSUE.md). No affiliation or endorsement is implied. HA source correspondence and independent acceptance are NOT_RUN; the prior HTT verification boundary is preserved.

[Conversation and next steps](conversation-status/2027-01-01.md).

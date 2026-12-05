# Backend integration gaps — Document Comparison 0.1

Status: documentation of **gaps only**. This phase is NLP-side. **Nothing was sent to the Backend, no Backend API or schema was introduced or modified, the Backend repository was not touched (and not re-inspected for this phase), Stage 07's rich Output was not flattened to the Backend's mock, and no integration is claimed.** The facts about the Backend below come from the readiness audit (`for Final doc comparison & Humen review/reports/HUMAN_REVIEW_READINESS.md`) and from `OUTPUT_BACKEND_INTEGRATION_GAPS.md`; they were **not re-verified** now.

Labels: **[FACT-AUDIT]** reported by the audit, not re-checked · **[GAP]** · **[OPEN]** owner/Backend-lead decision.

## 1. What exists on the NLP side
`cmp-0.1` result JSON (+ Markdown report) per pair, produced offline from two `out-0.1` files. It is an **internal provisional** shape ([`COMPARISON_CONTRACT.md`](COMPARISON_CONTRACT.md)): three separate axes, outcomes `MATCH / MISMATCH / MISSING_VALUE / AMBIGUOUS / NOT_COMPARABLE / REQUIRES_REVIEW` next to the project's four result categories, evidence ids bound to the SHA-256 of each PDF, no approval.

## 2. Gaps
| # | Gap | Why it blocks integration | Status |
|---|---|---|---|
| B1 | **No agreed interface.** No endpoint, queue, file hand-off or schema accepts a comparison result; the Backend–AI contract is not agreed and `BACKEND_AI_INTEGRATION_PROPOSAL.md` is still a proposal (Q7) | nothing to send to | [OPEN] |
| B2 | **No NLP ingress** on the Backend side [FACT-AUDIT]; Output (`out-0.1`) itself has no adapter either | the inputs of the comparison cannot arrive from the Backend, and results cannot go back | [GAP] |
| B3 | **The review slice is hard-wired** [FACT-AUDIT]: a fixture `IV-01` and a quantity 100→101 "carton"; no route | a real comparison result has nowhere to be shown or reviewed | [GAP] |
| B4 | **Flat 12-field `extraction_result`** vs rich Output: field projection (canonical `total_value`, quantity scope/units, weight semantics, evidence storage, `UNREADABLE` mismatch) is unresolved | flattening would drop the `trust`, `reason_codes`, units, evidence ids the comparison depends on | [GAP] (see `OUTPUT_BACKEND_INTEGRATION_GAPS.md`) |
| B5 | **Pair vocabulary mismatch:** the Backend speaks Invoice ↔ **Packing List** and `COMMERCIAL_INVOICE`/`PACKING_LIST`; NLP has `packing_slip` and `invoice` and the five closed pairs; the owner decided no automatic `packing_slip` → `PACKING_LIST` mapping (Q8) | a pair id cannot be translated without a decision | [OPEN] |
| B6 | **Relationship ownership.** The comparison needs a declared link. The Backend has a `VersionScopeLink` concept for invoice ↔ packing [FACT-AUDIT]; who creates a link, who confirms it, and how it reaches the engine (an attestation list, a Backend link record, or a human-confirmed candidate — audit decisions 1/3) is undecided. The engine accepts only a fixture manifest or an audit-set claim today | without it the engine refuses (`RELATIONSHIP_UNRESOLVED`) by design | [OPEN] |
| B7 | **Document version.** Output carries a content digest only (`application_document_version = null`); a comparison's freshness after a correction (rule C3) needs a business version and `output_id`/digest comparison on the Backend side | stale results cannot be detected end to end | [GAP] |
| B8 | **Human review is not implemented**: who may review/correct, whether a human may set a refused document's type, how a correction re-triggers a comparison, where decisions are stored (the Backend, not NLP) | `REQUIRES_REVIEW` has no consumer | [OPEN] |
| B9 | **Evidence storage/viewing:** results cite Stage 06 evidence ids and artifact links on the NLP file system; the Backend stores evidence as `UNAVAILABLE` [FACT-AUDIT] | a reviewer cannot open the evidence from the Backend | [GAP] |
| B10 | **Partial results and refusals** have no Backend representation (`not_run`, `insufficient_data`, `NOT_COMPARABLE`) | a refusal would look like a failure or be dropped | [GAP] |
| B11 | **Security / privacy / scale** (auth, storage of PDFs and results, size, concurrency) were not considered in this phase | cannot be judged | [OPEN] |

## 3. What would have to happen first (a proposal, not a plan)
1. The owner and the Backend lead agree **whether** the Backend wants comparison results and in which shape (B1, B4, B5, B10).
2. Decide how a link is established and who owns it (B6) and which business version identifies a document (B7).
3. Only then: an adapter on the NLP side **after written agreement**, and a minimal real review slice on the Backend side (B3, B8, B9).
Until then `cmp-0.1` stays an internal result and the comparison runs offline from the command line.

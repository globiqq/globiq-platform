# Stage 07 Output — Backend integration gaps and outstanding decisions

**Status: RECORDED, NOT RESOLVED** (2026-12-04). This file lists what stands between the finished internal `out-0.1` and any Backend integration. **Nothing in it is decided, approved or implemented here.** Per the owner's decisions Q7 and Q8 and the Stage 07 brief: no adapter, no Backend ingress, no change to the Backend or Frontend repositories, no mapping between `packing_slip` and `PACKING_LIST`. These open questions **block Backend integration where stated** but **do not block, and did not block, the independent Stage 07 Output**.

**Basis and its limits.** The Backend facts come from the read-only inspection recorded in [`OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md`](OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md) **Addendum A** (sections 20–28; Backend repository `globiq-platform`, `main` at `16957c76b738da5186c2810795c1c306503bbf48`, not fetched, remote branches not examined) and in [`BACKEND_AI_INTEGRATION_PROPOSAL.md`](BACKEND_AI_INTEGRATION_PROPOSAL.md). **The Backend repository was not re-inspected during the Stage 07 implementation**, so a newer Backend revision may differ. Every Backend statement below is therefore "as recorded on 2026-12-04", not a live fact.

**What Stage 07 does about the Backend:** nothing. `out-0.1` keeps the full NLP result (item tables, evidence metadata, missing/ambiguous states, all references). It is **not** reshaped to the Backend's flat 12-field schema and contains no Backend vocabulary (`COMMERCIAL_INVOICE`, `PACKING_LIST`, `value_state`, `PRESENT` …). The only slots that point towards the Backend are three echo-only nulls (`attempt_id`, `document_version_id`, `processor_profile_revision`), which the NLP side never generates.

---

## 1. Unresolved mappings named by the owner

| # | Question | Why it is open | Output's current behaviour (preserving) | Who decides | Blocks |
|---|---|---|---|---|---|
| **G-1** | **Which extracted total is the canonical `total_value`?** | NLP keeps four distinct totals (`subtotal`, `total_before_tax`, `total_after_tax`, `total_value`), each with its own meaning and source; the Backend has one `total_value`. | all four stay separate candidates with their own evidence; none is chosen, merged or renamed | owner + Backend lead (semantic) | Backend integration only |
| **G-2** | **Quantity scope and units** | The Backend has one `quantity` (and a `uom` attribute) per document; NLP has a quantity **per item row**, the unit as a **separate cell**, and scope-specific fields (ordered / shipped / received …). Joining unit to quantity needs the NLP row alignment. | every cell keeps its table/row/column identity; the unit is never fused into the quantity; `alignment` is carried per row | owner + Backend lead | Backend integration only |
| **G-3** | **Net / gross / total weight semantics** | The Backend has `net_weight` and `gross_weight` as single values with no scope slot; NLP weights depend on scope (item vs whole shipment) and on a supported total-weight conversion to kg (Stage 05 Q1). An invoice does not cover weights at all ("not covered", not "missing"). | raw value, interpreted value (kg), unit, rule id and reason are kept; "not covered" is listed under `not_covered.coverage` | owner + Backend lead | Backend integration only |
| **G-4** | **Backend evidence storage constraints** | As recorded: the Backend schema allows `AVAILABLE` evidence with page and snippet, but the database check forces every candidate to `UNAVAILABLE` with the fixed reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF` (false for a real PDF). The Backend has no slot for evidence ids, reference ids, boxes, location precision, multiple references or check results, and no state for `location_partially_verified`. | all of it is delivered in full per candidate | Backend lead (BD-3 in the proposal) | **Backend integration** |
| **G-5** | **`UNREADABLE`: Backend schema/code mismatch** | As recorded: the Backend *code and database* accept `UNREADABLE` (with the fixed reason `FIELD_DECODER_UNREADABLE`) but the *JSON schema* lists only five states. NLP `unreadable` must never be mapped to `MISSING` or `UNAVAILABLE`. | `extraction_state: unreadable` is kept and flagged (`VALUE_UNREADABLE`) | Backend lead | Backend integration (for any document that has an unreadable value) |
| **G-6** | **No result ingress** | As recorded: the Backend runs a fixed in-process mock ("No result ingress"); there is no route that accepts an NLP result, no producer identity and no real PDF processing. The pipeline name is pinned to `mock-syn-v1`. | Output is a file with a documented shape; nothing is sent anywhere | Backend lead (BD-1, BD-2) | **Backend integration** |
| **G-7** | **Partial-result behaviour** | The Backend attempt lifecycle is `REQUESTED → COMPLETED | FAILED`; there is no partial status, and `COMPLETED` would hide the part that failed while `FAILED` would discard what was delivered. | `processing_outcome: partial` exists with the excluded parts listed (`PAGE_*`, `CANDIDATE_NOT_PROCESSED`) | Backend lead (BD-10) | Backend integration |

## 2. Other confirmed incompatibilities (Addendum A, section 22; unchanged)

| ID | Gap | Output's current behaviour |
|---|---|---|
| D-1 | 2 Backend families (`COMMERCIAL_INVOICE`, `PACKING_LIST`) vs 6 NLP types | the canonical NLP type is kept (`invoice`, `packing_slip`, …) |
| D-2 | one value per key vs item rows | every row and cell is kept |
| D-5 | `invalid` / `unsupported` interpretation and `not_processed_failed` have no safe Backend state (`PRESENT` would overstate, `AMBIGUOUS` would be false) | statuses kept and flagged |
| D-8 | `partial` has no Backend equivalent | see G-7 |
| D-9 | schema allows a number but code accepts only an integer; decimals must travel as strings | NLP interpreted values are decimal **strings** already |
| D-10 | NLP "not covered" ≠ Backend "not applicable" (the Backend accepts `NOT_APPLICABLE` only for `PACKING_LIST` × {`total_value`, `currency`, `incoterms`}) | `not_covered` is listed separately and never turned into a state |

(D-3 = G-4, D-4 = G-5, D-6/D-7 = G-6.)

## 3. Packing slip ≠ packing list (decision Q8)

NLP `packing_slip` is **not** treated as equivalent to Backend `PACKING_LIST`: `document_types.json` says a packing slip is not automatically a packing list; `packing_list` is a separate, unsupported NLP type with no samples; no owner alias decision exists for it. **No adapter mapping between the two families exists or is proposed.** Output keeps `packing_slip` as `packing_slip`. The pair "Invoice ↔ Packing List" that the Backend's first slice assumes is not a pair NLP supports; NLP's closed pair is Invoice ↔ Packing **Slip**. Resolving this needs explicit semantic approval (owner decision D-PL, options in Addendum A §25). **Blocks:** any packing-related Backend integration or demo.

## 4. The only candidate mapping that is supported

`invoice` → `COMMERCIAL_INVOICE` (owner alias decision of 2026-11-20). Even this is **not implemented**, and when it is, it must preserve source identity (digest, document id, evidence ids), field semantics (G-1…G-3) and validated values (no value is turned into something the NLP stages did not say). The Backend must also agree, because Proforma Invoice is a separate NLP type with no Backend family. **Backend lead agreement is required first** (Q7).

## 5. Decision register (all OPEN)

| Ref | Decision | Needed from | Blocks Stage 07 Output? | Blocks Backend integration? |
|---|---|---|---|---|
| Q7 | Review and written response of the Backend lead to the proposal (the owner approved *preparing* it for review only; nothing was sent) | Backend lead | no | **yes** |
| D-PL / Q8 | Is a `packing_slip` a `PACKING_LIST`? Currently **no** | owner (semantic) | no | yes (packing) |
| G-1 | canonical `total_value` | owner + Backend | no | yes |
| G-2 | quantity scope and units | owner + Backend | no | yes |
| G-3 | net / gross / total weight semantics | owner + Backend | no | yes |
| G-4 | truthful evidence storage (page, snippet, reason; evidence ids; partially verified) | Backend lead | no | yes |
| G-5 | `UNREADABLE` in the schema | Backend lead | no | yes |
| G-6 | result ingress, producer identity, real `pipeline_version` | Backend lead (+ Founder/QA review of the interface) | no | yes |
| G-7 | partial-result behaviour | Backend lead | no | yes |
| BD-6 | the single-row rule (an invoice with one line only?) for a first slice | owner + Backend | no | yes |
| — | which Backend values go into `attempt_id` / `document_version_id` / `processor_profile_revision` and whether they must match something | Backend lead | no | yes |
| — | whether any adapter lives on the NLP side (recommended in Addendum A, **not approved**) and its test strategy | owner + Backend | no | yes |

## 6. What a future adapter could rely on in `out-0.1` (information, not a design)

Per candidate: raw value verbatim; interpreted value as a decimal string with its status; the extraction state; an `evidence_id` and the exact SHA-256 it is bound to; page and quote from the first reference (`evidence.references[0].as_given`); `evidence_status` and its checks; the document type and `processing_outcome`. What a projection to the 12-field flat schema would **lose** is listed in Addendum A §24.5 (13 items: level/scope, row identities and every row after the first, evidence ids and boxes, interpretation status/rule/reason, the currency object, reasons for missing/unavailable, not-covered vs unavailable, classification details, page statuses, partial outcome, versions, attention lists, ~32 further NLP fields). **Collapses that must never happen:** unreadable → missing; not covered → missing; invalid/unsupported → present or ambiguous; partial → completed without a flag; partially verified → available; unavailable → not applicable; a refusal → a source failure.

## 7. Boundary statement

This task changed **no** file in `globiq-platform` or any Frontend path, sent nothing to the Backend lead, created no adapter, no ingress and no Backend-shaped schema, and did not alter `BACKEND_AI_INTEGRATION_PROPOSAL.md` beyond a dated status note at its top. Stage 07 is **Implemented — Pending Manual MVP Acceptance**; Stage 06's acceptance status is untouched.

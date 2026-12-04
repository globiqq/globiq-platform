# Backend ↔ NLP Integration Proposal — Document Agent extraction result

**Date:** 2026-12-04 · **Status: PROPOSAL for discussion. Nothing here is agreed, approved or implemented.** It does not change any Backend, Frontend or NLP file, and it does not decide anything for the Backend. The Backend lead decides the Backend side; the NLP owner decides the NLP side; this document only puts the facts and a smallest-change option on the table.

> **Status update 2026-12-04 (after the NLP owner's Stage 07 decisions Q7 and Q8).** The NLP owner approved *preparing* this proposal for cross-team review **only**. It has **not** been sent to the Backend lead by this task and nothing in the Backend repository was changed. It stays a proposal: the Backend lead must review and respond before any adapter or ingress is implemented, and the existing Backend schema is maintained until a jointly approved versioned contract replaces or extends it. The NLP side has meanwhile built an **independent** internal result, `out-0.1` (`OUTPUT_CONTRACT.md`), that is deliberately **not** shaped to the Backend's 12-field schema; no adapter exists. The `packing_slip` → `PACKING_LIST` question (D-PL) is answered *no automatic mapping*; the only supported candidate mapping is `invoice` → `COMMERCIAL_INVOICE`, still subject to Backend agreement. The unresolved integration questions are recorded in `OUTPUT_BACKEND_INTEGRATION_GAPS.md`. The text below is otherwise unchanged. In the Stage 07 implementation the optional pass-through slot is named `processor_profile_revision` (the owner's wording) rather than `family_profile_revision`.

**Written for:** the Backend lead (to decide what, if anything, to change on the Backend side), with the NLP owner as the sender. English, engineering level.

**Data note.** Everything on both sides is synthetic. No statement here is about real-world accuracy, and no claim of production readiness is made.

**Label legend.** **[V]** verified in a file on 2026-12-04 (path given) · **[N]** not verified · **Required** = needed for a first integration slice · **Optional** = a future improvement; not requested now.

---

## 1. Current Backend contract: version and location **[V]**

| Item | Value |
|---|---|
| Repository / revision examined | local clone of `globiq-platform`, branch `main`, `16957c76b738da5186c2810795c1c306503bbf48` (merge of PR #56, 2026-12-03). The clone was not fetched; other remote branches were not examined **[N]** |
| Result schema | `docs/09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/contracts/schemas/extraction_result.schema.json`, `$id` `https://schemas.globiq.invalid/conditional/stage6/v0.1/extraction_result.schema.json`, SHA-256 `13cd86ed36ae3225…`; the other two copies in the Backend docs are byte-identical |
| Request schema | same folder, `extraction_request.schema.json`, `9cfb70112d1a555e…` |
| Status words used by the Backend itself | "Candidate contract for synthetic MVP only; no endpoint/production approval"; transport "not decided" |
| Prose | `…/docs/06_BACKEND_AI_DOCUMENT_PROCESSOR.md`; ownership: `docs/08-mvp-implementation/source-package/shared/03_OWNERSHIP_AND_INTERFACES.md` |
| Code | `apps/api/src/globiq/capabilities/trade_execution/documents/` (`mock_extractor.py`, `extraction_models.py`, `extraction.py`, `models.py`) |

This proposal pins to schema v0.1 by that hash. If the Backend revises the schema, this proposal must be re-read against the new version.

## 2. NLP Output contract (what the NLP side will hold)

The NLP side is building an **internal, provisional** per-document result, `out-0.1`, assembled read-only from its Stages 01–06 (proposed; the owner has not yet authorised it). It is **richer** than the Backend schema and is **not** a Backend or Ragab–Asmaa contract. In short it carries, per candidate:

* the raw value exactly as read; the interpreted value (decimals as strings) with its status, rule and reason; the currency state;
* two separate statuses — a **value status** (extracted / not present / unreadable / ambiguous / not applicable / not processed) and an **evidence status** (location verified / partially verified / invalid reference / missing evidence / not required / not available);
* a deterministic evidence id, source references (page, block, quote, box) and the exact PDF **SHA-256 digest**; item rows with ids; page status; the classification (uncalibrated score, never a confidence); stage versions.

`out-0.1` keeps the NLP field ids. **The twelve core ids are identical to the Backend's twelve keys, in the same order [V]**: `supplier_name, buyer_name, invoice_number, po_number, total_value, currency, incoterms, item_description, quantity, uom, net_weight, gross_weight`.

**Proposal:** the NLP side keeps `out-0.1` unchanged and, only after the Backend has agreed a contract, adds a small **pure adapter** that projects `out-0.1` onto the agreed Backend shape and reports, field by field, what it could not represent. The adapter would not generate identifiers, would not contact the Backend on its own, and would not bypass any Backend validation. Neither side rewrites its schema to match the other.

## 3. Confirmed incompatibilities **[V]**

| # | Incompatibility | Where |
|---|---|---|
| D-1 | **Families.** Backend: only `COMMERCIAL_INVOICE`, `PACKING_LIST`. NLP: six supported types (`invoice`, `purchase_order`, `packing_slip`, `shipping_order`, `credit_note`, `goods_received_note`). Only `invoice` ↔ `COMMERCIAL_INVOICE` corresponds, by an NLP owner decision (Invoice = Commercial Invoice). | `models.py`; `document_types.json`; `extraction_rules.json` |
| D-2 | **Cardinality.** Backend: one candidate per key per attempt, no row, level or scope. NLP: item fields are per row, many rows; weights and quantities carry a scope. | `extraction_models.py` unique `(attempt, field_key)` |
| D-3 | **Evidence cannot be stored.** The schema permits `AVAILABLE` with `page` and `snippet`, but the table has no such columns and a database check forces `UNAVAILABLE` with the constant reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF` on every candidate. | `FieldCandidate`; `extract_candidate_contract` |
| D-4 | **`UNREADABLE`** exists in the code and database (`VALUE_STATES`) but not in the JSON schema's `value_state` enum. | schema vs `mock_extractor.py` |
| D-5 | **No safe state** for an NLP value that was read but is *invalid* (e.g. 31/04/2025) or *unsupported* (no rule for the unit/format), nor for a part that was *not processed*. | `VALUE_STATES` |
| D-6 | **Pinned pipeline.** A database check requires `pipeline = "mock-syn-v1"` and a fixed producer grant. A real NLP version would be rejected. | `extract_attempt_profile`; `extract_grant_subject` |
| D-7 | **No result ingress.** The only producer is the fixed in-process mock; the document routes are upload and commit only. | `extraction.py` docstring; `urls.py` |
| D-8 | **No partial outcome.** The attempt is `COMPLETED` or `FAILED` only; the schema's `UNKNOWN` cannot be stored. | `extract_attempt_lifecycle` |
| D-9 | **Number type.** The schema allows a JSON number; the code accepts only an integer or a string. | `validate_result` |
| D-10 | **"Not covered" vs "not applicable".** NLP reports a field outside a type's coverage as *not covered, never absent*. The Backend forces `NOT_APPLICABLE` for `total_value`, `currency`, `incoterms` on `PACKING_LIST` and requires the other keys. | `PACKING_EXCLUSIONS` |

Also noted: no real PDF or image is processed anywhere in the Backend today (the mock reads a JSON fixture whose `source_file` is `NONE_NO_PDF_OR_IMAGE`); the digest it checks is the fixture's.

## 4. Safe and unsafe mappings

**Safe (deterministic, no loss of meaning for the target):**

| NLP | Backend |
|---|---|
| raw value | `raw_value`, verbatim |
| `extracted` + `interpreted` or `passed_through` | `PRESENT`; `normalized_value` = interpreted value **as a string** (or integer) |
| `extracted`/`ambiguous` with interpretation `ambiguous` (e.g. `€` alone) | `AMBIGUOUS`, raw kept, no normalized value |
| `not_present` (only after the part was inspected) | `MISSING` |
| a key the type does not cover | `UNAVAILABLE` |
| `processed` | `COMPLETED` (never "approved" on either side) |
| `failed` | `FAILED` |
| `location_verified` reference: page, quote | `evidence.page`, `evidence.snippet` — **only once the Backend can store them** |
| `source_digest` | compared with the Backend's input digest; echo only |

**Conditional (valid only under a stated condition or agreement):** `total_value` (which NLP total is "the" total value; decimal as a string); `quantity`/`uom`/`item_description` (one item row only); `net_weight`/`gross_weight` (scope has no Backend slot); `NOT_APPLICABLE` (only where the Backend's own rule requires it); `UNREADABLE` (after D-4 is aligned); a composed `pipeline_version` (after D-6).

**Unsafe — must never be done:**

* `unreadable` → `MISSING` or `UNAVAILABLE`; "not covered" → `MISSING`;
* `invalid` or `unsupported` interpretation → `PRESENT` or `AMBIGUOUS`;
* a partial result sent as `COMPLETED` without saying so, or discarded as `FAILED`;
* `location_partially_verified` → `AVAILABLE` (overstates) or silently `UNAVAILABLE` (understates);
* `AVAILABLE` while the Backend contract or database prohibits it; reusing the constant reason `FICTIONAL_FIXTURE_NO_SOURCE_PDF` for a real PDF;
* concatenating several item rows into one value; a decimal sent as a floating-point number;
* any invented confidence, box, page or snippet; any invented `attempt_id`, `document_version_id` or profile.

**`packing_slip` → `PACKING_LIST`: not mapped.** The NLP owner's configuration says a Packing Slip is *not automatically* a Packing List, and the dataset's `packing_slip` is not evidence of Packing List coverage; NLP does not support `packing_list`, and its field coverage differs from the Backend's profile (D-10). Equivalence is a decision the NLP owner has not made (**D-PL**). Until then the proposal covers **invoice only**.

## 5. Missing ingress **[V]**

There is no operation by which an NLP result can reach the Backend, no route for it, and no trusted producer identity other than the fixed mock's. The Backend's own prose says the producer identity must come from channel credentials, not the body, and that a result must carry the same `attempt_id` and `document_version_id` as the request. The NLP side has no transport of its own and does not propose one: the Backend chooses it (its docs say transport is "not decided"). Nothing is requested beyond *some* authenticated internal way to submit one result for one existing attempt.

## 6. Evidence storage constraints **[V]**

1. Per candidate the database stores only `evidence_status` and `evidence_reason`; both are forced to `UNAVAILABLE` and `FICTIONAL_FIXTURE_NO_SOURCE_PDF`.
2. There is no column for `page`, `snippet`, box or an evidence reference; the read path returns only the status and reason.
3. The schema's rule that an `UNAVAILABLE` evidence needs a non-empty reason is compatible with a **closed list of true reasons**; the single constant is not true for a real PDF.
4. The NLP boxes are **block-level only** (the whole text block that contains the value). The NLP side does not ask the Backend to store boxes now.

## 7. Required Backend decisions (for an **invoice-only** first slice)

Each item is a question for the Backend lead, with the smallest-change option the NLP side would suggest. None asks for a change to the Backend architecture, ownership, or to review, rights, audit or authorization flows.

| # | Decision | Why it is needed | Smallest-change suggestion |
|---|---|---|---|
| **BD-1** | How may a result be submitted (ingress) and how is the producer identified? | D-7: nothing can arrive today | One authenticated internal operation to submit one `extraction_result` for one existing attempt; producer identity from the channel; Backend validation unchanged |
| **BD-2** | May the attempt/producer record carry a real `pipeline_version`? | D-6 | Replace the single constant with a short allow-list of producer/pipeline strings recorded on the attempt |
| **BD-3** | May a candidate store truthful evidence (`AVAILABLE`, `page`, `snippet`) and a truthful reason when `UNAVAILABLE`? | D-3 | Add page and snippet storage; allow `AVAILABLE` only with `page ≥ 1` and a snippet; replace the constant reason by a closed list of true reasons for real results (the fixture mode may keep its constant). **How `location_partially_verified` is shown** is also the Backend's call (see §4) |
| **BD-4** | Add `UNREADABLE` to the schema? | D-4 (code already has it) | Add it to the schema enum; no behaviour change |
| BD-5 *(optional for slice 1)* | Should a reason text exist for `MISSING`, `UNAVAILABLE` and `NOT_APPLICABLE` (today only `UNREADABLE` has one)? | information would otherwise be lost (§4) | Not needed for slice 1, because the adapter sends nothing in the cases that need one; listed so the numbering is complete |
| **BD-6** | Is the first slice **single-line** (one value per key) and may the NLP side send nothing for a multi-row document? | D-2 | Confirm single-line scope for slice 1 (the Backend's own reviewed fixtures are single-line); the adapter **refuses** multi-row documents and reports why |
| **BD-7** | Is `invoice` → `COMMERCIAL_INVOICE` the accepted family mapping, and is `PACKING_LIST` out of slice 1? | D-1, D-PL | Yes / yes, until the NLP owner decides D-PL |
| **BD-8** | Confirm: decimals are sent as **strings**; floats are not used | D-9 | Confirm; align the schema description (`number` → string or integer) |
| **BD-9** | Confirm: for an invoice, a key the NLP side does not cover (`net_weight`, `gross_weight`) is `UNAVAILABLE`, never `MISSING` or `NOT_APPLICABLE` | D-10 | Confirm |
| **BD-10** | What should the Backend see when NLP has a *partial* result, an *invalid/unsupported* value, or a *refusal*? | D-5, D-8 | Suggested: the adapter sends **nothing** for those documents and records the reason locally (`not_processed` / `partial` / `rejected_inputs`), so no misleading state ever reaches the Backend |
| **BD-11** | Which NLP total is `total_value`, and what scope do `quantity` and weights have? | semantic only | Suggested: `total_value` ↔ NLP `total_value` only; quantity and weights only for a single-line document, scope = that line |

**Optional (future; not requested now):** storing the evidence box and an evidence id; item rows (row index or table); reason texts for all value states; the currency object and interpretation status; the classification result; additional NLP fields beyond the twelve; a `partial` processing status; a deprecation or compatibility window (the Backend has no users yet).

**What is deliberately not requested:** any change to modules, ownership, tenant, rights, maker–checker, review, scope review, audit or authorization; any confidence field; any Frontend change.

## 8. Recommended minimum integration contract

For an invoice-only, single-line first slice, the minimum is **schema v0.1 plus five deltas**:

1. an ingress (BD-1) and a producer allow-list with a real `pipeline_version` (BD-2);
2. truthful evidence storage with `page` and `snippet`, `AVAILABLE` permitted, and a closed list of true reasons (BD-3);
3. `UNREADABLE` in the schema (BD-4);
4. the single-line and family confirmations (BD-6, BD-7) and the string-decimal and applicability confirmations (BD-8, BD-9);
5. the rule that a partial, invalid/unsupported or refused document is **not submitted** (BD-10).

Everything else in `out-0.1` stays on the NLP side and is linked, not sent.

**Request side (unchanged from the Backend's schema):** the Backend supplies `attempt_id`, `document_version_id`, `document_type`, `purpose`, `requested_fields`, `family_profile_revision`, `content_access`, `content_ref`, `input_digest`, `rights_evaluation_ref`. The adapter **echoes** `attempt_id`, `document_version_id` and the profile revision, and checks that the NLP `source_digest` equals `input_digest` before sending anything; a mismatch means nothing is sent.

## 9. Proposed versioning approach

* **Pin by hash.** This proposal and any adapter are pinned to `extraction_result` v0.1, SHA-256 `13cd86ed36ae3225…`. A new Backend schema version means a new adapter version.
* **Separate versions.** NLP `out-0.1` (internal) · Backend `extraction_result` v0.1 (candidate) · adapter version (proposed `nlp-adapter-0.1`) · mapping-table version. The Backend's own list of version dimensions (interface, profile revision, pipeline, document version) is respected: the pipeline version is a producer string, the document version is the Backend's.
* **Suggested `pipeline_version` string (proposal):** a single printable string naming the NLP output version and its stage versions, for example `nlp:out-0.1;extraction-0.1;interp-0.1.0;evidence-ev-0.1.0;config-0.4.1`. The Backend only records it; it confers no truth.
* **Evolution rule (the Backend's own):** additive fields and new enum values are negotiated; the NLP side never emits a value state the schema does not list; an unknown value on either side is shown as unknown, never as success; a rename, removal or change of meaning needs a new contract version or an ADR.
* **No silent upgrades:** the NLP side does not change what its statuses mean without a new `out` version; the Backend does not change what a state means without a new schema version.

## 10. Responsibilities

| | NLP (Ragab) | Backend | QA |
|---|---|---|---|
| Extraction, interpretation, evidence production | **owns** | validates and stores | tests |
| `out-0.1` (internal result) | **owns**, authorises it with the project owner | not a consumer | tests |
| Adapter (pure projection and loss report) | **owns**, builds only after written agreement | reviews the mapping table | tests |
| Identifiers (`attempt_id`, `version_id`, profile) | echoes, never invents | **generates and owns** | checks echo |
| Ingress, producer identity, rights, attempt state | none | **owns** | tests |
| Evidence storage and reasons | supplies true values | **owns** storage and constraints | checks truthfulness |
| Schema revisions | proposes | **decides**; Founder, NLP owner and QA review the interface | verifies |
| Human review, audit, authorization, comparison | **never** | **owns**, unchanged | tests |
| Fixtures | provides synthetic NLP-side fixtures | provides its synthetic fixtures | maintains the shared set |
| Claims | no accuracy, no approval, no production claim | same | reports only what was run |

## 11. Integration acceptance tests (proposed; all `NOT RUN`)

QA executes them against actual code; nothing here is a result. Fixtures are synthetic.

| # | Test | Expected |
|---|---|---|
| IT-1 | Valid invoice, one line, all twelve keys | a result accepted; twelve candidates in the Backend order; `PRESENT` values equal the NLP raw values verbatim |
| IT-2 | Decimal total `2498.12` | stored as a **string**, never a float |
| IT-3 | Bare currency symbol | `currency` is `AMBIGUOUS`, raw kept, no normalized value |
| IT-4 | Key not covered for an invoice (`net_weight`) | `UNAVAILABLE`, not `MISSING` |
| IT-5 | NLP `unreadable` value | `UNREADABLE` (after BD-4); never `MISSING` or `UNAVAILABLE` |
| IT-6 | NLP `invalid` or `unsupported` value | **nothing submitted**; local report names the reason |
| IT-7 | Multi-row invoice | **nothing submitted**; local report names the reason; no concatenation |
| IT-8 | `location_verified` reference | `AVAILABLE` with `page` and `snippet` equal to the NLP reference (after BD-3); the Backend can read them back |
| IT-9 | `location_partially_verified`, `invalid_reference`, `missing_evidence` | handled per the BD-3 decision; never shown as verified |
| IT-10 | Digest mismatch between NLP and the Backend's `input_digest` | nothing submitted; no candidate stored |
| IT-11 | Wrong or stale `attempt_id` / `document_version_id`; result late after a new version | rejected or quarantined by the Backend; never attached to the newer version |
| IT-12 | Duplicate submission of the same result; conflicting second result for the same attempt | idempotent in the first case; rejected in the second |
| IT-13 | Result trying to approve a review, confirm a link, activate a hold or certify compliance | the Backend ignores or rejects it; no review state changes |
| IT-14 | Result containing a confidence value, a box or an unknown key | rejected by the schema (additional properties false) |
| IT-15 | Refusal / not-processed document | nothing submitted; the attempt state is decided by BD-10, never "failed source" |
| IT-16 | Run-twice determinism on the NLP side | identical projection bytes for identical input |
| IT-17 | Authorization, tenant, role and audit negative paths | unchanged from the Backend's existing tests; **not re-specified here** |

## 12. What happens next (suggested sequence)

1. The NLP owner decides whether to send this proposal (it is not sent by this document).
2. The Backend lead answers BD-1 … BD-11 in writing, or declines parts of it; any decision is recorded on the Backend's side.
3. Only then does the NLP side write an adapter specification and the adapter, with the tests above as its oracle. The Backend implements its side on its own schedule.
4. Until then, `out-0.1` proceeds independently on the NLP side; no integration claim is made.

# extraction_result/1 — PROPOSED, NOT FROZEN

**Status: PROPOSED. NOT FROZEN until the AI owner (Ragab) agrees in writing.** This text records no decision, grants no authority and changes no Work Package status. It is the Backend's proposal for Interface B (Backend ↔ AI processor), WP-M5-03 slice S1. Nothing in the Backend accepts this message today: there is no result ingress ([extraction.py:172](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction.py#L172)) and no route.

Candidate contracts stay candidates per [packages/contracts/README.md](../README.md). The older Stage 6 schema `extraction_result.schema.json` sits in a protected tree and is not edited. This is a new, separate, versioned file.

| File | Purpose |
|---|---|
| [extraction-result.schema.json](extraction-result.schema.json) | Structural layer (JSON Schema 2020-12, closed key sets) |
| [`tests/harness/extraction_result_v1.py`](../../../tests/harness/extraction_result_v1.py) | Reference oracle: structure plus the semantic rules below |
| [`tests/harness/test_extraction_result.py`](../../../tests/harness/test_extraction_result.py) | Positive controls and `test_neg_*` cases (reference checks only) |
| [WP-M5-03 state-model note](../../../docs/10-backend-implementation/source-of-truth/WP-M5-03_STATE_MODEL_NOTE.md) | The partial outcome, the evidence and the consequences for S3 |

## 1. A candidate is not a decision

A message is a **candidate** proposed by a producer. It carries no key that could hold an approval, a match, a verification or a confidence value. Both layers are closed: an unknown key is rejected at every level, and the oracle also rejects any key name containing a decision-like stem. Review and comparison remain Backend and human steps outside this contract.

## 2. Message

One JSON object, `contract_version` fixed to `extraction_result/1`. A producer sends **either a complete result or an explicit error. Never a partial.**

Echo of the Backend's own record (all required, all compared by the Backend to its own attempt; a mismatch is rejected, with no write):

| Key | Rule |
|---|---|
| `contract_version` | exactly `extraction_result/1` |
| `attempt_id`, `document_version_id` | the Backend's identifiers for the attempt and the exact version |
| `source_digest` | 64 lowercase hex characters, the SHA-256 of the exact source bytes |
| `document_type` | `COMMERCIAL_INVOICE`, the only family specified in v1 (PROPOSED; OPEN for the AI owner, 5). Any other value, `PACKING_LIST` included, is rejected, never defaulted |
| `family_profile_revision` | the profile the Backend recorded |
| `pipeline_version` | must equal the value the Backend recorded for the attempt (allow-list: OPEN, 5) |
| `processing_status` | `COMPLETED` or `FAILED`. `UNKNOWN` is never a producer claim |

There is **no producer or tenant key in the body**. Producer identity comes from the authenticated channel (OPEN, 5).

**`COMPLETED`** adds `field_candidates`. **The count, the field keys and their order are keyed by `document_type`** (schema `allOf`, one branch per family; oracle `FAMILY_FIELDS`). For `COMMERCIAL_INVOICE` that is exactly twelve objects in the order `supplier_name, buyer_name, invoice_number, po_number, total_value, currency, incoterms, item_description, quantity, uom, net_weight, gross_weight`. The number twelve is a property of the family, not a global constant. No `error` key.

**`FAILED`** adds `error` with exactly one key, `code`, from the PROPOSED closed list `PARTIAL_RESULT`, `UNSUPPORTED_INPUT`, `PRODUCER_FAILURE`. No `field_candidates` key, so delivered fields cannot travel inside an error.

### Candidate

Keys: `field_key`, `value_state`, `raw_value`, `normalized_value`, `uom`, `value_reason`, `evidence`.

- **Six value states, never merged:** `PRESENT`, `AMBIGUOUS`, `MISSING`, `NOT_APPLICABLE`, `UNREADABLE`, `UNAVAILABLE`. `UNREADABLE` is not `MISSING`, and "not covered" is not `MISSING`.
- `PRESENT`: `raw_value` and `normalized_value` are non-empty strings (at most 256 characters); `uom` is null or a string (at most 32).
- `AMBIGUOUS`: `raw_value` may be a string or null; `normalized_value` and `uom` are null.
- `MISSING`, `NOT_APPLICABLE`, `UNAVAILABLE`, `UNREADABLE`: all three values are null.
- `value_reason` is `""`, except `FIELD_DECODER_UNREADABLE` exactly when the state is `UNREADABLE`.
- `NOT_APPLICABLE` is legal only for the fields the family's branch names. For `COMMERCIAL_INVOICE` that set is empty, so `NOT_APPLICABLE` is rejected.
- **Decimals are strings.** `normalized_value` is never a JSON number. For `total_value`, `quantity`, `net_weight` and `gross_weight` a `PRESENT` value matches `-?(0|[1-9][0-9]{0,17})(\.[0-9]{1,6})?`. No exponent, no thousands separator, no float.

### Evidence stays UNAVAILABLE

`evidence` has exactly `status` and `reason`. `status` is `UNAVAILABLE`. `reason` is one of the PROPOSED closed list of true reasons: `FICTIONAL_FIXTURE_NO_SOURCE_PDF`, `BACKEND_CANNOT_BIND_LOCATOR`, `PRODUCER_HAS_NO_LOCATION`. There is **no `page`, `snippet` or box key**, so a locator cannot be invented. Carrying a truthful locator would be a new contract version, after the Backend can bind a locator to bytes it holds and rights allow it.

### Partial extraction (decision recorded by the Founder for this slice: option A)

A partial extraction **must never be sent as a result.** The delivered part is not stored by the Backend; the AI side keeps its partial output. A producer that has only some of the twelve fields sends `FAILED` with `error.code = PARTIAL_RESULT`.

- **`PARTIAL_RESULT` is PROPOSED / OPEN.** It is the intended Backend failure code (14 characters; the column allows 24).
- **It cannot be stored today.** The failure codes are fixed by the CheckConstraint `extract_attempt_lifecycle` ([extraction_models.py:92](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_models.py#L92)), which allows only `SOURCE_UNAVAILABLE` and `INVALID_RESULT`. The same constraint is written to the database by [0008_document_extraction.py:110](../../../apps/api/src/globiq/platform/identity/migrations/0008_document_extraction.py#L110). The only code that sets those two codes is [extraction_jobs.py:311-313](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction_jobs.py#L311).
- Storing it needs a migration (drop and recreate `extract_attempt_lifecycle`, with a populated-reversal guard) in a later FLV-7 slice (S3). **Until then the mapping of a partial to an attempt state is UNSPECIFIED.**
- `INVALID_RESULT` is **not** used for a partial.
- The mapping of the other two error codes to Backend states is likewise UNSPECIFIED.

### Adding a family without breaking v1

A new family (for example `PACKING_LIST`, which is OPEN under D-PL) is **additive** only if all of the following hold. Otherwise it is `extraction_result/2`.

1. A new `allOf` branch and a new `document_type` value are added. The existing branch, the existing keys and every message that is valid for an existing family are left byte-for-byte as they are.
2. The new branch carries its own count, field-key order and not-applicable set. Nothing is inherited from the invoice branch.
3. The Backend creates attempts only for families it has enabled, and a producer sends only the `document_type` the Backend requested. A producer or consumer that knows only `COMMERCIAL_INVOICE` therefore never sees the new family.
4. The schema is closed, so a validator that has not been updated rejects the new family. That is the intended behaviour, and it needs explicit consumer review. There is no compatible minor.
5. A change to any key, type, state set or evidence rule of an existing branch is a new version, not an addition.

## 3. Idempotency

One result per attempt is already enforced in the database. The canonical form that a digest is taken over is **OPEN** (Q-B7, Founder). `result_payload` digests the JSON without sorting keys ([extraction.py:211-214](../../../apps/api/src/globiq/capabilities/trade_execution/documents/extraction.py#L211)), so a foreign producer's byte form would change the digest for equal content. No rule is proposed here.

## 4. What a green reference run does and does not show

The oracle and tests are `EXECUTED_REFERENCE_ONLY`. Positive examples are projections of three hand-authored synthetic L-018 expectations (IV-01, IV-02, PV-01) and are **NOT_INDEPENDENT**. No GQ-02 claim is made for any use beyond that interface test. Nothing here measures any AI system, binds a locator, or exercises a Backend path.

## 5. Still OPEN

| Item | Owner |
|---|---|
| Agreement that v1 specifies `COMMERCIAL_INVOICE` only, and whether and when `PACKING_LIST` from an AI producer is added (D-PL, BD-7) | AI owner |
| Single-row rule for the first slice (BD-6, BD-11) | AI owner |
| Which total is sent as `total_value` (G-1) | AI owner |
| Meaning of `quantity`, `uom`, `net_weight`, `gross_weight` for multi-row documents (G-2, G-3) | AI owner |
| The exact `pipeline_version` string and when it changes (BD-2) | AI owner |
| Which evidence reasons are true for the producer's output | AI owner |
| The producer error codes, and what the producer does for refusals and unsupported input (G-7, BD-10) | AI owner |
| Agreement in writing, which is what would end NOT FROZEN | AI owner |
| Canonical digest form (Q-B7) | Founder |
| Ingress, producer identity channel and transport (BD-1, D-11) | Founder |
| `pipeline_version` allow-list and the `PARTIAL_RESULT` storage (S3 migration) | Founder |
| Whether `normalized_value` strings replace the integers the Backend stores today (consumers read fixed quantities) | Founder |
| The request message and transport (not specified in S1) | Founder |

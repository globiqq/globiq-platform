# 06 — Backend ↔ AI/Data Document Processing Contract

## Ownership and trust
Ragab/AI/Data owns model/OCR pipeline, extraction evaluation and candidate production. Backend owns request eligibility, source rights, exact version identity, processing attempts, candidate validation/storage, human reviews, scope links and comparison outcomes.

## Logical request `RequestExtraction`
- `attempt_id` and `document_version_id` generated/controlled by Backend, tied to immutable content digest.
- Qualified `document_family_profile_revision`, requested field keys (12 baseline Invoice/PL fields), purpose `DOCUMENT_EXTRACTION`, scoped content handle (backend-controlled, expirable, no public URL), attempt/input revision, explicit rights qualification reference.
- Only synthetic/permitted docs; real customer documents and external AI provider processing separately gated.
- Transport is not decided. Payload in `contracts/examples/extraction_request.synthetic.json`.

## Logical response `SubmitExtractionResult`
- Trusted producer identity from channel credentials, not body claim; exact same `attempt_id` and `document_version_id`, `pipeline_version`, normalized candidates with explicit value/evidence states.
- `PRESENT` requires actual observed raw value/value trace, if evidence is missing it is still marked unavailable; `AMBIGUOUS` cannot be forced into a single trusted value.
- No fabricated page, bounding-box, snippet, origin, confidence or matching certification. If `evidence.status=UNAVAILABLE`, an explicit reason is mandatory.
- No model response or prompt can approve field review, confirm link, activate hold or certify compliance.

## Attempt semantics
| Condition | Backend meaning |
|---|---|
| Result valid, same attempt/version | Save immutable proposals, update attempt processing state, never auto-review |
| File failed decoding | Failed attempt with safe code, original still immutable |
| Timeout / worker response unknown | `UNKNOWN` until reconciliation; do not assume failure and duplicate external work blindly |
| Response late after v2 | Preserve proper v1 attribution or quarantine if attempt invalid; never attach to v2 |
| Duplicate reply | Idempotent same digest, or reject conflicting payload for same attempt revision |
| Requested profile not qualified | Reject/hold attempt; 15 family targets not 15 supported |
| Rights expire before external provider access | No downstream processing; revoke handle/cancel when feasible |
| AI evidence locator references another tenant/source | Reject; source dereference separately guarded |

## Contract negotiation with AI/Data
1. Field key registry + per-family/subtype applicability (Receipt subtype explicit).
2. Attempt status transitions and content-access lease semantics.
3. Evidence locator coordinate system (optional only with reproducible source evidence).
4. Normalized units/currency/value states and date/locale parsing uncertainty.
5. Pipeline/model/profile versioning and backward compatible `value_state` parsing.
6. Errors, retry limits and health/observability contract; no numerical SLA invented.

## Sample field considerations
Commercial Invoice ↔ Packing List primary twelve: supplier_name, buyer_name, invoice_number, po_number, total_value, currency, incoterms, item_description, quantity, uom, net_weight, gross_weight. Per-document applicability must be explicit: an absent field can be **not applicable**, missing, ambiguous or extraction-unavailable depending on qualified profile; do not interpret all absences as discrepancies.

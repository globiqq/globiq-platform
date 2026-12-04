# Stage 07 Output — future extensions (comparison and review), documented SEPARATELY

**Status: DOCUMENTATION OF POSSIBILITIES ONLY — NOT IMPLEMENTED, NOT APPROVED, NOT PART OF `out-0.1`.** The owner's instruction (2026-12-04) was explicit: *do not include runtime comparison findings or comparison-result objects in `out-0.1`; document future comparison extensions separately.* This is that document. Nothing here is produced by any code, `out-0.1` contains none of these keys (the vocabulary check OUT-V7 / `--check` would reject them), and no comparison, matching, finding, eligibility flag, approval or human-review operation exists in this repository.

Related existing sources: `config/comparison_pairs.json` (five closed pairs, configuration only), `config/record_requirements.json` (meaning-level requirements), `documentation/…06_DOCUMENT_COMPARISON_AND_DRAFTING.md`, [`OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md`](OUTPUT_PHASE_PRE_IMPLEMENTATION_REPORT.md) §7.

## 1. What `out-0.1` already offers to a future comparison (so nothing has to be reprocessed)

| A comparison needs | `out-0.1` provides it as |
|---|---|
| document identity and exact source | `document.document_id`, `source_identity.source_digest.value` — the pair key is *(document id, digest)* |
| document type | `classification.document_type` (canonical NLP ids) |
| field / cell identity | `target.path`, `target.field_id`, `table_id`, `row_id`, `column_id`, `catalogued` |
| candidate value, raw first | `raw_value`, `extraction_state` |
| interpreted value | `interpreted.{value,type,unit,status,currency,assumptions}` |
| uncertainty | `value_status`, `interpreted.alternatives`, `uncertainty[]` |
| a stable handle to cite | `evidence_id` (+ the digest); resolved with Stage 06 `resolve()` |
| location in the source | `evidence.references[]` (page, block, box, quote), `navigation` |
| missing / unsupported data | `extraction_state: not_present`, `not_covered`, `unmapped_candidates`, `missing_evidence` — never `0` |

A comparison would cite two such handles and **never reprocess a PDF**; a changed PDF yields `version_mismatch` and the finding would be marked stale.

## 2. Conceptual shape of a future finding (ILLUSTRATION ONLY)

> **CONCEPT ONLY — not produced by any code, not a finding, not an approved shape, not part of `out-0.1`.** The quantities 100 and 110 are the documentation's example. The pair is a configured one (Invoice ↔ Packing **Slip**). Angle-bracket values are placeholders.

```json
{
  "CONCEPT_ONLY": "what a future Comparison stage could store; Stage 07 does not create it",
  "pair_id": "invoice_packing_slip",
  "check": "item quantity (concept)",
  "result_category": "potential_mismatch",
  "sides": [
    {"role": "invoice",      "document_id": "<from Output A>", "source_digest": "<sha256 from Output A>", "evidence_id": "<ev_… of A's quantity cell>", "raw_value": "100", "interpreted_value": "100", "evidence_status": "location_verified"},
    {"role": "packing_slip", "document_id": "<from Output B>", "source_digest": "<sha256 from Output B>", "evidence_id": "<ev_… of B's quantity cell>", "raw_value": "110", "interpreted_value": "110", "evidence_status": "location_verified"}
  ],
  "preconditions_not_established_by_output": ["same transaction", "same item", "same unit", "partial shipment context"],
  "requires_human_review": true,
  "decision": null
}
```

What this shows: a finding would cite **handles, not copies of the PDF**; each side resolves independently. What Output does **not** supply: proof that the two documents belong together (a repeated order number or a similar name is not enough).

## 3. Things a future stage would have to decide (all open)

1. **Comparison eligibility.** Output deliberately states no "ready for comparison" flag: whether partially verified or missing evidence, ambiguous values or partial shipments block a comparison is a **business policy**, not an Output fact. A rule set would have to be approved first.
2. **Which document pairs.** Only the five closed pairs of `comparison_pairs.json`; Output is pair-agnostic. The Backend's "Invoice ↔ Packing List" is not one of them (see the gaps document, Q8).
3. **Result categories and independent statuses** proposed in `comparison_pairs.json` (`matched_within_checked_scope`, `potential_mismatch`, `insufficient_data`, `not_comparable`; `not_applicable`, `not_run`, `failed`) — proposals; "matched" is never "approved".
4. **Human review, corrections and freshness.** A correction keeps the original value (owner decision #5) and makes dependent comparisons stale ("requires re-check"). The shapes exist only in `config/record_requirements.json`; `review_compat/` is empty. `human_review` stays `null` in `out-0.1`.
5. **Who owns comparison aggregation** (OI-03) and whether it lives in the NLP pipeline or the application.
6. **How `output_id` is cited** by a finding (it is a content identity, so a changed delivered fact changes it — useful for "stale" detection; a finding would still cite the evidence ids and digest, not only `output_id`).

## 4. Guard rails that stay in force

Processed is not approved · matched is not approved · a missing value is not zero and two missing values are not a successful match · the AI team approves nothing · a repeated order number or similar name does not link two documents · no new pairs without an owner decision.

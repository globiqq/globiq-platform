# Comparison contract — `cmp-0.1` (INTERNAL, PROVISIONAL)

Status: **Implemented — Pending Owner Manual Verification.** `cmp-0.1` is the NLP workstream's own result of comparing two Stage 07 (`out-0.1`) Output documents. It is **not** the Backend–AI interface, **not** the Ragab–Asmaa contract (OI-01), **not** an approval and **not** a compliance certification. Nothing here has been sent to, or agreed with, the Backend.

Machine-readable: [`comparison/contracts/cmp-0.1.schema.json`](../../comparison/contracts/cmp-0.1.schema.json) (JSON Schema draft 2020-12; additional properties allowed). Validator: `python ragab_nlp/comparison/run_comparison.py --check <result.json>` (checks RES-1…RES-4). Rules: [`RULE_CATALOG.md`](RULE_CATALOG.md). Labels used: **[FACT]** verified in code or by a run, **[DEFAULT]** an engineering default nobody approved, **[OPEN]** an owner decision.

## 1. Input
Two finished `07_output.json` files (schema `globiq.document_output` / `out-0.1`) and **one relationship claim** (§4). The engine reads nothing else: no PDF, no earlier stage result, no ML model, no network.

## 2. Output — top-level keys

| Key | Meaning |
|---|---|
| `schema` | `{name: "globiq.document_comparison", version: "cmp-0.1", provisional: true}` |
| `comparison_id` | `cmp_` + 16 hex: a **content identity** of the whole result **except** the id itself and the *locations* of the input files (`inputs.*.output_file`, `inputs.*.artifacts`) — as Output's `output_id` ignores artifact locations; no timestamps; the same inputs and options give byte-identical JSON. Recomputed by RES-3 |
| `engine` | engine and rules versions, pair-catalogue version, the options used (`experimental`, `strict_units`, `requested_pair_id`) |
| `pair` | `pair_id`, label, `types`, which input is document A / B; `null` when no configured pair applies |
| `inputs` | `first` / `second`: `document_id`, `source_digest` (SHA-256 of the PDF bytes), `document_type`, `output_id`, `file_name`, `output_file`, `processing_outcome`, links to the Stage 06 artifacts |
| `relationship` | **axis 1 — provenance** (§4) |
| `eligibility` | `status` `eligible` / `refused` and the `reasons` (§5) |
| `findings` | **axis 2 — field outcomes** (§6); empty when refused |
| `processing_quality` | **axis 3 — document processing quality** per document (§7) |
| `unresolved_issues` | everything not MATCH, plus quality flags; `severity` `blocking` / `info` |
| `overall_assessment` | `status`, `result_category`, `human_review_needed`, `outcome_counts`, `required_checks`, `blocking_reasons`, `qualifiers`, `statement` (§8) |
| `limitations` | the standing limits of every result |

The three axes are **never collapsed into one flag**. There is no `success`, `approved`, `verified` or `decision` key anywhere (RES-2 rejects them).

## 3. Finding
`finding_id` (`<rule id>` or `<rule id>:<item code>`) · `rule_id` · `check` (label) · `scope` (`header` / `item` / `item_set`) · `item_key` · `materiality` (`material` / `supporting`) · **`outcome`** · **`result_category`** · `reason_codes` · `explanation` · `comparison_basis` (normalisation, units, currency basis, partial-shipment context …) · `qualifiers` · `normalized {A, B}` · `sides {A, B}`.

**Outcomes** (a vocabulary of this engine; the project's `comparison_pairs.json` categories are carried next to them, in `result_category`):

| Outcome | Meaning | Default `result_category` |
|---|---|---|
| `MATCH` | the two values are equal under the rule, within the checked scope | `matched_within_checked_scope` |
| `MISMATCH` | an asserted difference on values whose location and table row are verified | `potential_mismatch` |
| `MISSING_VALUE` | a value is absent from Output or `not_present` (two absent values are never a match; a missing value is not zero) | `insufficient_data` |
| `AMBIGUOUS` | Extraction/Interpretation flagged the value (ambiguous, unreadable, not interpreted), or a table row cannot be joined | `insufficient_data` |
| `NOT_COMPARABLE` | different meaning, scope, unit, currency or role: no valid basis | `not_comparable` |
| `REQUIRES_REVIEW` | a difference or an open business case a human must judge (partial receipt, over-receipt, partial shipment, partial credit, format variant …) | `potential_mismatch`, or `insufficient_data` when the engine only cannot decide (limited trust, unit on one side, partial name overlap, untrusted row) |

**Side** (`sides.A`, `sides.B`): `document_id`, `source_digest`, `document_type`, `output_id`, `field_id`, `present`, `path`, **`evidence_id`**, `raw_value`, `interpreted_value`, `normalized_value`, `extraction_state`, `interpretation_status`, `evidence_status`, **`location`** (`page_number`, `block_orders`, `block_no`, `quote`, `location_precision`, `reference_id`, `reference_status` — only when Stage 06 verified it), `row_id`, `row_alignment`, `trust` (`verified_location` / `limited`) with `trust_reasons`, `uncertainty_codes`, `absence_reason`.
Rules: a value that is `not_present` or absent is `present: false` and carries **no evidence id and no location**; a location is **never reconstructed**; `trust: limited` means "Stage 06 did not fully verify the block, or the table row is untrusted" — never that the value is wrong.

## 4. Relationship (axis 1)
`mode` ∈ `synthetic_fixture_assumed` · `dataset_candidate_unverified` · `unresolved`; `label`; `basis`; `source`; **`independently_verified: false` — always** (schema `const`); `caveats`. Details: [`PAIRING_POLICY.md`](PAIRING_POLICY.md). There is no `verified` mode.

## 5. Eligibility
Refusal codes: `INPUT_INVALID`, `DOCUMENT_NOT_PROCESSED`, `TYPE_UNRESOLVED`, `PAIR_NOT_CONFIGURED`, `PAIR_TYPES_MISMATCH`, `SAME_DOCUMENT`, `RELATIONSHIP_UNRESOLVED`, `EXPERIMENTAL_MODE_REQUIRED`, `RELATIONSHIP_CLAIM_INVALID`. A refused comparison has **no findings**, `overall_assessment.status = "not_run"` and `result_category = null`; it still reports the processing quality of the documents (a classifier refusal keeps its score, threshold and reason).

## 6. Input validation (before anything is compared)
Each input must be a JSON object with schema `globiq.document_output` / `out-0.1` (an unknown version is refused, never guessed), pass Stage 07's own verifier (`output_stage.validate_output`: schema, vocabulary, **recomputed `output_id`**, counts, outcome) and carry a SHA-256 digest and a document id. Nothing is repaired.

## 7. Processing quality (axis 3)
Per document: `processing_outcome`, classifier status/score/threshold, attention counts, `untrusted_table_rows` (row id + reasons), `compared_values_with_limited_trust`, `flags` (`PROCESSING_OUTCOME_<x>`, `UNTRUSTED_TABLE_ROWS`, `COMPARED_VALUES_WITH_LIMITED_TRUST`, `INPUT_CHECK_UNAVAILABLE`), the five input checks. `processed` is **not** read as "values and table alignment are accurate" (audit finding): the engine adds its own conservative row checks.

## 8. Overall assessment (field-outcome axis only)
Category order: `potential_mismatch` (any finding with that category — also a supporting one) › `not_comparable` (a material check) › `insufficient_data` › `matched_within_checked_scope`. `matched_within_checked_scope` is returned **only if all of** these hold: every required check of the pair is satisfied (≥1 `MATCH`, none different); no `REQUIRES_REVIEW` finding at all; no material `MISSING_VALUE` / `AMBIGUOUS`; no material match resting on `trust: limited`; both documents `processed`; no untrusted table row in either document. `qualifiers` (e.g. `RELATIONSHIP_ASSUMED_BY_FIXTURE`, `UNITS_NOT_STATED`, `CURRENCY_SYMBOL_ONLY`) travel with the category. `human_review_needed` is true unless the category is matched **and** nothing was open; even then "matched" is not an approval.

## 9. Result validation (`--check`, run by the engine before writing a file)
RES-1 JSON Schema · RES-2 no forbidden key (approval, verification, certification, decision, success …) · RES-3 `comparison_id` equals the recomputed content identity · RES-4 invariants: provenance never verified, a present value has evidence id + digest + document id, an absent value has none, counts equal the findings, a refused comparison has no findings/category, an unresolved relationship is refused, and `matched` is not over-claimed (no MISMATCH/REQUIRES_REVIEW, no required check unsatisfied, no unprocessed document or untrusted row).

## 10. Versioning
`cmp-0.1` is provisional. Additive fields and new enum values are minor changes; renaming or re-meaning a field is major. A consumer ignores unknown properties and treats an unknown enum value as "needs attention", never as success. **[OPEN]** whether the Backend wants any of this shape: see [`BACKEND_INTEGRATION_GAPS.md`](BACKEND_INTEGRATION_GAPS.md).

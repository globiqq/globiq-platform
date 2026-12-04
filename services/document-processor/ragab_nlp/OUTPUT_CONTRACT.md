# Stage 07 Output — the `out-0.1` contract (INTERNAL, PROVISIONAL)

**Status: Implemented — Pending Manual MVP Acceptance** (2026-12-04). **`out-0.1` is an NLP-internal result contract.** It is **not** the Backend–AI interface, **not** the Ragab–Asmaa contract (OI-01), **not** a production schema, API or database contract, and it is **not** shaped to the Backend's flat 12-field `extraction_result`. All documents behind it are **synthetic**; nothing here says anything about real-world accuracy.

Machine-readable form: [`output/out-0.1.schema.json`](output/out-0.1.schema.json) (JSON Schema, draft 2020-12) · rules: [`config/output_rules.json`](config/output_rules.json) (`out-0.1.0`) · code: [`output/output_stage.py`](output/output_stage.py), [`output/output_summary.py`](output/output_summary.py). How it is built: [`OUTPUT_IMPLEMENTATION.md`](OUTPUT_IMPLEMENTATION.md). Unresolved Backend questions: [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md). Future comparison shapes (not in `out-0.1`): [`OUTPUT_FUTURE_EXTENSIONS.md`](OUTPUT_FUTURE_EXTENSIONS.md).

**Owner decisions behind it (2026-12-04):** Q1 freeze Stage 06 names/ids/index/`resolve()` (an MVP freeze, not production approval) · Q2 authorise internal provisional `out-0.1` · Q3 Option A+ (one JSON + a summary generated from it + links to the existing Stage 06 files) · Q4 conservative defaults · Q7 the Backend proposal stays a proposal · Q8 no automatic `packing_slip` → `PACKING_LIST` mapping. Recorded in `config/output_rules.json` and `config/manifest.json`.

---

## 1. Principles

1. **Read-only and lossless.** Every value, status, reference and check is copied unchanged from the stage that produced it and joined by the Stage 06 evidence id / target path. Output never rounds, merges, corrects, drops, selects or invents anything. It adds identity, grouping, mechanical counts, stable issue codes and its own cross-stage checks.
2. **Four things stay apart:** *processing* (`output_status.processing_outcome`), *interpretation* (`value_status`, `interpreted`), *evidence validation* (`evidence.evidence_status`) and *human review* (`output_status.human_review`, always `null`). `processed` never means approved, commercially correct or human-reviewed.
3. **Native statuses are kept** next to the grouped outcome (`output_status.stage_statuses`). There is **no** `success` Boolean anywhere.
4. **Deterministic.** No timestamps; the same inputs give byte-identical JSON. (Earlier stages' `processed_at` stays in their own files.)
5. **Facts only.** No comparison, matching, finding, comparison eligibility, approval or human-review operation exists in `out-0.1` (see §9).
6. **Open vocabularies.** A consumer must ignore unknown properties and treat an unknown enum value as *needs attention*, never as success. The schema therefore allows additional properties.

## 2. Top-level structure

| Key | Meaning | Origin |
|---|---|---|
| `schema` | `{name: "globiq.document_output", version: "out-0.1", status, provisional: true, note}` | Output |
| `output_id` | `out_` + 16 hex: a **content identity** of everything delivered (§5.3) | Output |
| `output_status` | `processing_outcome`, `reason`, `source_binding`, `stage_statuses` (six native statuses), `human_review` (always `null`) | Output + stages |
| `document` | `document_id`, `file_name`, `page_count`, `source` (as Reading recorded it) | Intake / Reading |
| `source_identity` | `source_digest {algorithm, value, origin}`, `evidence_source_version`, `application_document_version` (null), `evidence_file_check` (Stage 06's), `output_file_check` (Output's own) | Evidence / Output |
| `application_supplied` | `attempt_id`, `document_version_id`, `processor_profile_revision`: **null unless a trusted caller passes them** (§5.4) | caller |
| `classification` | `document_type`, `type_source`, `type_status`, `declared_type`, `conflict`, `method`, `status`, `reason`, `model_version`, `predicted_type`, `score {value, kind, threshold, calibrated}`, `alternatives`, `decision_rule`, `note` | Understanding / Extraction |
| `pages` | per page: `page_number`, `status`, `needs_ocr`, `rotation`, `width`, `height`, `non_space_chars`, `text_blocks`, `tables`, `failure`; plus `reading_summary` | Reading |
| `header_fields` | list of **candidates** (§4) in the document's own order | Evidence + Extraction + Interpretation |
| `item_tables` | list of tables → `rows` (`row_id`, `table_id`, `page_number`, `kind`, `alignment`, `alignment_count`, `alignment_basis`) → `cells` (candidates) | same |
| `not_covered` | `coverage` (Extraction's, with its "no state is claimed" note), `unmapped_candidates` (as Extraction gave them; **not validated by Stage 06**), `note` | Extraction |
| `interpretation_context` | decimal mark, date order, document currency code as Stage 05 derived them | Interpretation |
| `attention` | mechanical counts (`candidates`, `by_extraction_state`, `by_interpretation_status`, `by_evidence_status`, pages needing OCR / failed / rotated), `needs_attention` (evidence id + reasons + codes). **Not a verdict, not a success rate** | Output |
| `consistency_checks` | OUT-V1…V10 results (§7) | Output |
| `errors` | document-level issues with a stable `code` (§6) | Output |
| `artifacts` | links to existing Stage 06 files: `kind`, `file`, `exists`, `size_bytes`, `sha256`, `belongs_to` | caller + Output |
| `stage_versions` | reader, model/method, config, stage and rules versions, including Output's own | stages |
| `semantics` | the sentences that prevent misreading (processed ≠ approved, location_verified, block-level, uncalibrated score, …) | Output |
| *(note)* | `reading_summary` is `null` only when Reading did not read the document; `interpretation_context` and `not_covered.coverage` are `null` when no candidate is delivered | stages |

## 3. `output_status`

### 3.1 `processing_outcome` (approved vocabulary)

| Value | Meaning | Candidates |
|---|---|---|
| `processed` | every stage reached its normal status; no page excluded | delivered |
| `partial` | delivered, but a page failed or needs OCR, Extraction reported `partial`, or a candidate is `not_processed_failed`. A part that was not processed is **never** reported as "not present" | delivered |
| `not_processed` | safe refusal (type unresolved / unsupported) or a document whose pages all need OCR | **zero** |
| `failed` | Intake rejected the file, Reading failed, Extraction/Interpretation/Evidence did not complete, a stage status is unknown, or an Output consistency check failed | **zero** |
| `rejected_inputs` | the stage results are not one document, or the offered PDF's SHA-256 differs from the recorded digest | **withheld**, both digests shown |

Order of decision (first match wins; the three entries marked ‡ are **engineering defaults for the owner to review**, §10):
Intake rejected → `failed` · unknown stage status → `failed` · Reading failed / not read → `failed` · documents differ or Evidence rejected its inputs → `rejected_inputs` · digest mismatch (Stage 06's file check or Output's own) → `rejected_inputs` · Extraction `type_unresolved` / `unsupported_type` → `not_processed` · Extraction `not_processed` → `not_processed` if a page needs OCR ‡ else `failed` · Interpretation or Evidence not completed → `failed` · otherwise `partial` ‡ if a page failed/needs OCR/possibly needs OCR, Extraction is `partial` or a candidate is `not_processed_failed`, else `processed` · any failed OUT-V check (except V1/V6, which already give `rejected_inputs`) → `failed` ‡, candidates withheld.

### 3.2 `source_binding`
`bound_and_rechecked` (the PDF file was re-hashed — by Stage 06 or by Output — and equals the recorded digest) · `bound_not_rechecked` (a digest recorded by Intake and carried by Reading exists; no file was offered) · `digest_mismatch` · `no_digest`.

### 3.3 `stage_statuses`
The six native statuses, unmodified; `null` = the stage did not run. Known values: intake `accepted`/`rejected`; reading `completed`/`completed_with_failures`/`failed`/`not_read`; understanding `understood`/`not_understood`; extraction `extracted`/`partial`/`type_unresolved`/`unsupported_type`/`not_processed`; interpretation `interpreted`/`not_interpreted`; evidence `evidenced`/`not_evidenced`/`rejected_inputs`. Anything else → `failed` + `UNKNOWN_STAGE_STATUS`.

### 3.4 `human_review`
Always `null`. A non-null value fails the vocabulary check (OUT-V7) and `--check`.

## 4. The candidate object (header field, conflicting-field instance, item cell)

| Key | Meaning |
|---|---|
| `evidence_id` | Stage 06's id (`ev_` + 16 hex), **never regenerated** |
| `target` | Stage 06's target: `kind` (`header_field` / `header_field_instance` / `item_cell`), `field_id`, `path` (`header/<field>`, `header/<field>#<i>`, `item/<table>/<row>/<column>`), and for cells `table_id`, `row_id`, `column_id`, `column_label`, `original_field_name`, plus **`catalogued`** (false when the column has no catalogue field, e.g. `col_amount`; no catalogue id is invented) |
| `raw_value`, `extraction_state` | exactly as Extraction gave them (`extracted`, `not_present`, `ambiguous`, `unreadable`, `not_applicable`, `not_processed_failed`) |
| `interpreted` | `status`, `value`, `type`, `unit`, `reason`, `alternatives`, `assumptions`, `rule_id`, `rule_version`, plus whatever Interpretation adds (the **`currency` object**, `symbol`) — copied, never dropped |
| `value_status` | `{extraction_state, interpretation_status}` (Stage 06's pair) |
| `evidence` | `evidence_status` (six Stage 06 values), `location_precision` (`block`/`none`), `reference_ids`, `references[] {reference_id, reference_status, as_given, checks}`, `record_checks`, `page_context` / `note` when Stage 06 gave them |
| `navigation` | `{available, granularity, reason}`: whether a viewer can mark the candidate on the page. Uses Stage 06's own drawing rule (`evidence_render.page_drawable`); `granularity` is `block` or `none` — never finer |
| `extraction_detail` | the rest of Extraction's node (label quotes, method, ambiguity reason, alternatives, note) |
| `uncertainty` | `[{code, severity, source, detail}]` using the codes in §6 (empty when nothing is uncertain) |
| `provenance` | Stage 06's provenance block (stage versions, rules versions, rule id, location methods) |

`raw_value` is `null` for absent values — never `0`, never `""`. An ambiguous value has `interpreted.value = null` and keeps its `alternatives`. A valid location never makes an ambiguous value look confirmed (two separate fields).

## 5. Identity

### 5.1 Document identity
`document.document_id` and `source_identity.source_digest.value` (SHA-256 of the exact PDF bytes) are copied. A dataset document's id is address-based; do not assume the id embeds the digest. `evidence_source_version = sha256:<digest>` is a content token, **not** a business versioning system. `application_document_version` stays `null` (Stage 06's value) until the application supplies one to Stage 06.

### 5.2 Evidence identity
Unchanged Stage 06 scheme (`ev-id-1`): the same inputs give the same ids; a changed PDF gives different ids; `resolve(result, id, expected_source_digest, expected_document_id)` returns the record only for the stated digest/document (`version_mismatch` / `document_mismatch` otherwise). Output calls `resolve()` for every id (OUT-V5) and never reimplements it.

### 5.3 `output_id`
`out_` + the first 16 hex of the SHA-256 of the canonical JSON (sorted keys) of the whole document **excluding** `output_id`, `application_supplied` and `artifacts`. It is a content identity: any change to a delivered fact, status, reference, outcome or check changes it; the labels a caller passes and the locations of linked files do not. It is **not** an approval and **not** a Backend id. `output_stage.py --check` recomputes it to detect a file edited after it was produced.

### 5.4 Application-supplied identifiers (decision: include as echo-only slots)
`attempt_id`, `document_version_id`, `processor_profile_revision`: `null` unless a trusted caller passes a value (`--attempt-id` … or `application_supplied=`). They are validated (non-empty single-line text, ≤128 characters) and **echoed**; never generated, derived or inferred. They never replace or influence the SHA-256 digest, `evidence_source_version`, the evidence ids or `output_id`. **No determinism conflict exists:** the same inputs with the same labels give identical bytes; the same content with different labels differs only inside `application_supplied`. (`document_version_id` is deliberately separate from Stage 06's `application_document_version`: the latter is bound into evidence identity inside Stage 06 and Stage 06 is frozen.) *Which concrete Backend values go here is a Backend decision* (see the gaps document).

## 6. Issue / error codes (stable)

Object: `{"code": "<UPPER_SNAKE>", "severity": "error|warning|info", "stage": "...", "target": "<optional>", "detail": "<stage text verbatim or a mechanical sentence>"}`. Document-level issues are in `errors[]`; candidate-level issues are in each candidate's `uncertainty` and summarised in `attention.needs_attention`. Codes are stable; `detail` is free text. Full list with meanings and severities: `config/output_rules.json → error_codes`:

`INTAKE_REJECTED`, `READING_FAILED`, `TYPE_UNRESOLVED`, `TYPE_UNSUPPORTED`, `EXTRACTION_NOT_PROCESSED`, `STAGE_NOT_COMPLETED`, `UNKNOWN_STAGE_STATUS`, `INPUTS_DIFFERENT_DOCUMENTS`, `SOURCE_DIGEST_MISMATCH`, `SOURCE_NOT_RECHECKED`, `NO_SOURCE_DIGEST`, `APPLICATION_VERSION_NOT_SUPPLIED`, `CONSISTENCY_CHECK_FAILED`, `CONSISTENCY_CHECK_UNAVAILABLE`, `PAGE_FAILED`, `PAGE_NEEDS_OCR`, `PAGE_POSSIBLY_NEEDS_OCR`, `PAGE_ROTATED`, `CANDIDATE_NOT_PROCESSED`, `VALUE_AMBIGUOUS`, `VALUE_UNREADABLE`, `VALUE_INVALID`, `VALUE_UNSUPPORTED`, `CURRENCY_AMBIGUOUS`, `EVIDENCE_PARTIAL`, `EVIDENCE_INVALID_REFERENCE`, `EVIDENCE_MISSING`, `EVIDENCE_NOT_AVAILABLE`, `UNMAPPED_LABEL`, `UNCATALOGUED_COLUMN`, `ARTIFACT_MISSING` (carried inside the artifact entry, not in `errors`).

No approval, review or business-rule code exists.

## 7. Cross-stage consistency checks (`consistency_checks`)

| Id | Check | On failure |
|---|---|---|
| OUT-V1 | every stage result supplied names the same document id and digest | `rejected_inputs` |
| OUT-V2 | every Evidence record appears exactly once; counts equal Evidence's summary and index | `failed`, candidates withheld |
| OUT-V3 | every raw value and extraction state equals Extraction's | `failed` |
| OUT-V4 | every interpreted value/type/unit/status equals Interpretation's and Evidence's | `failed` |
| OUT-V5 | every evidence id resolves via Stage 06 `resolve()` with the document's own digest and id | `failed` |
| OUT-V6 | an offered PDF re-hashes to the recorded digest | `rejected_inputs` |
| OUT-V7 | no forbidden key (approval / match / finding / comparison / eligibility / success …); `human_review` is null | `failed` |
| OUT-V8 | a document that was not interpreted has zero candidates and zero Evidence records | `failed` |
| OUT-V9 | candidates in Output = candidates in Extraction = in Interpretation (nothing dropped) | `failed` |
| OUT-V10 | the document validates against `out-0.1.schema.json` (`unavailable` — never silently passed — if `jsonschema` is not installed) | `failed` |

Results are `pass`, `fail`, `unavailable` or `not_applicable`. Independent verification of a finished file: `output_stage.py --check <file>` runs CHK-1 (schema), CHK-2 (vocabulary), CHK-3 (recomputed `output_id` equals the stored one), CHK-4 (counts equal the candidates), CHK-5 (outcome agrees with candidates).

## 8. Versioning and compatibility

* `schema.version` is `out-0.1`; the rules file is `out-0.1.0`. Additive fields and new enum values are minor changes; renaming, removing or re-meaning a field is a major change.
* Stage 06 names (`evidence_id`, the six statuses, `reference_id`, the index) are frozen for the MVP (Q1) and are **never renamed in Output**. If a later decision changes them, Output's `schema.version` changes with them.
* `provisional: true` stays until the owner and the Backend lead agree a versioned contract.

## 9. What `out-0.1` deliberately does not contain

Comparison results or eligibility, matching, findings, `potential_mismatch`, approval or human-review operations, corrections, a Backend adapter or any Backend field projection (the 12-field flat schema, `COMMERCIAL_INVOICE`, `PACKING_LIST`, `value_state` etc.), OCR, a second renderer, an application-assigned document version. Future comparison shapes are described **separately** in [`OUTPUT_FUTURE_EXTENSIONS.md`](OUTPUT_FUTURE_EXTENSIONS.md); they are not part of this schema and the vocabulary check rejects them if they ever appear.

## 10. Engineering choices the owner may want to review (none approved; each is a small default)

1. `partial` is raised by: a failed or OCR-needing page, Extraction `partial`, or any candidate `not_processed_failed`.
2. Extraction `not_processed` is `not_processed` when a page needs OCR (nothing was processed, not a fault) and `failed` otherwise.
3. A failed OUT-V check makes the whole outcome `failed` and withholds candidates (showing the reason) instead of delivering data that contradicts itself.
4. `attention.needs_attention` includes a candidate whose own currency object is `ambiguous` (e.g. a total in `£`), not only the `currency` field.
5. `output_id` covers the whole delivered content except labels and artifact locations (§5.3). `SOURCE_NOT_RECHECKED` and the binding therefore change the id between a run with and without an offered PDF.
6. `navigation` is derived from Stage 06's own page-drawing rule; it is `available: false` for invalid, missing, rotated and non-text-layer cases.
7. The label name is `processor_profile_revision` (the owner's wording), not the earlier report's `family_profile_revision`.
8. `evidence_source_version` is shown whenever a digest exists, also for a file Intake rejected (it is only the digest token).

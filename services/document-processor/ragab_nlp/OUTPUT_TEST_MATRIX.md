# Stage 07 Output — test matrix

**Status: Implemented — Pending Manual MVP Acceptance.** Counts below were produced by the assistant on 2026-12-04 (`python -m pytest … -p no:cacheprovider`, `run_output_demo.py`, `run_seven_stage_walkthrough.py`). They are automatic results on **synthetic** documents, **not** manual verification and not an accuracy measurement. Manual verification is the owner's: [`OUTPUT_MANUAL_TESTING_GUIDE.md`](OUTPUT_MANUAL_TESTING_GUIDE.md).

| Layer | Result (2026-12-04) |
|---|---|
| Stage 07 automated tests (`ragab_nlp/tests/output/`) | **138 passed** — core 83 · ML integration + CLI 41 · summary 9 · runners 5 |
| Whole project (`ragab_nlp/tests`) | **930 passed** in 84 s (792 earlier tests unchanged + 138 new); the baseline run at the start of the task was 792 passed in 128 s |
| `run_output_demo.py` | **29/29 scenarios PASS, 159/159 checks** |
| `run_seven_stage_walkthrough.py` demo B / demo D | **PASS 102/102** / **PASS 61/61** |

Commands: `python -m pytest ragab_nlp\tests\output -q -p no:cacheprovider` · `python ragab_nlp\evaluation\manual_review\run_output_demo.py` · `python ragab_nlp\evaluation\manual_review\run_seven_stage_walkthrough.py [--pdf …]`.

Test kinds: **P** positive · **N** negative · **R** regression (an earlier-stage guarantee must still hold) · **D** determinism/identity.

---

## A. Automated tests

### A1. `test_output_core.py` — small REAL stage results (real PDF, Reading, Interpretation, Evidence; hand-built Extraction; stub Understanding) — 83 tests

| Group | Tests (kind) | What is proved |
|---|---|---|
| Happy path | `clean_document_is_processed…` (P), `native_stage_statuses_are_preserved…` (P/R), `pages_report_status_ocr_and_rotation` (P) | `processed`, all ten checks present and none failed, schema/version, native statuses unchanged, human_review null |
| Identity and evidence | `every_evidence_record_appears_exactly_once…` (P/R), `evidence_status_counts_equal_stage_06_summary` (P/R), `resolve_semantics_of_stage_06_are_used_unchanged` (R), `source_identity_is_the_exact_pdf_digest…` (P) | Stage 06 ids/counts/`resolve()` untouched; digest = exact PDF bytes; `application_document_version` null |
| Values | `raw_values_and_states_equal_extraction` (P/R), `interpreted_values_currency_and_assumptions_equal_interpretation` (P/R), `total_value_keeps_the_currency_object…` (P), `ambiguous_currency_stays_ambiguous_and_is_flagged` (P), `missing_value_is_not_zero…` (P), `conflicting_candidates_stay_separate…` (P), `item_table_row_and_cell_identity_are_kept` (P), `an_uncatalogued_column_is_flagged…` (P), `unmapped_labels_are_listed…` (P), `a_document_without_any_unmapped_label…` (P) | raw/interpreted equal, currency object kept, ambiguity not resolved, missing ≠ zero, `tax_amount#0/#1` separate, table/row/column identity, uncatalogued column flagged, unmapped list as given |
| Evidence cases | `ambiguous_wrapped_cell_has_missing_evidence…` (P), `verified_candidate_offers_block_level_navigation_only` (P), `invalid_reference_is_kept_flagged_and_never_navigable` (N), `rotated_page_is_partially_verified…` (N), `scanned_page_simulated_gives_partial…` (N) | no fabricated box; block-level only; invalid kept and flagged exactly on the damaged candidate; rotated/scanned limits |
| Outcomes | `candidate_not_processed_gives_partial_not_missing` (N), `digest_mismatch_in_evidence_rejects…` (N), `digest_mismatch_found_by_output_itself` (N), `offered_pdf_that_matches_is_bound_and_rechecked` (P), `stage_results_of_different_documents_are_rejected` (N), `evidence_that_rejected_its_inputs…` (N), `safe_refusal_has_zero_candidates` ×2 (N: type_unresolved, unsupported_type), `intake_rejection_fails_with_nothing_downstream` (N), `reading_failure_is_failed…` (N), `unknown_stage_status_is_surfaced_as_failed…` (N), `later_stage_not_completed_is_failed` (N), `extraction_not_processed_without_ocr…` (N) | every `processing_outcome` and its error code |
| Consistency checks | `a_contradiction_between_stages_fails_the_document_and_withholds_candidates` ×4 (N: V3, V4, V2, V9), `an_evidence_id_that_does_not_resolve_fails_check_v5` (N) | the checks catch contradictions; the document becomes `failed` and candidates are withheld |
| Vocabulary | `no_forbidden_key_exists_anywhere` (P), `top_level_keys_are_exactly_the_documented_ones` (P), `the_scanner_finds_a_forbidden_key_at_any_depth` ×9 (N), `human_review_must_be_null` (N) | no approval/match/finding/comparison/eligibility/success key; the scanner works |
| Application labels | `application_slots_are_null_by_default` (P), `a_passed_label_is_echoed_and_changes_no_identity` (P/D), `malformed_application_labels_are_a_caller_error` ×7 (N), `nothing_is_generated_when_no_label_is_passed` (P) | echo only; ids/digest/`output_id` unchanged; malformed rejected |
| Determinism / identity | `two_builds_are_byte_identical_and_hold_no_timestamp` (D), `output_id_is_a_content_identity` (D), `a_different_pdf_gives_a_different_output_id` (D) | byte-identical; no timestamp; content identity |
| Read-only | `build_output_does_not_modify_any_input` (R), `the_output_shares_no_mutable_object_with_the_inputs` (R), `the_pdf_is_never_modified` (R) | no input changed |
| Caller errors | `a_result_of_the_wrong_stage_is_a_caller_error` (N), `a_missing_stage_result_for_a_read_document…` (N) | `ValueError` |
| Artifacts | `artifacts_are_listed_with_sha256_and_a_missing_one_is_flagged…` (P/N) | links with SHA-256; missing flagged; not part of `output_id` |
| Schema / `--check` | `every_output_validates_against_the_schema` (P), `the_schema_rejects_a_wrong_outcome…` (N), `a_consumer_ignoring_unknown_fields…` (P), `check_accepts_an_untouched_document` (P), `check_detects_a_document_changed_after_it_was_produced` ×5 (N), `check_rejects_a_file_that_is_not_an_output_object` (N) | schema, unknown-field tolerance, tamper detection |
| Classification | `classification_carries_the_uncalibrated_score_and_statement` (P), `provenance_of_stage_versions_and_rules_is_preserved` (P/R) | uncalibrated score statement; provenance copied |

### A2. `test_output_integration_ml.py` — REAL active ML model, demo PDFs, golden documents, command line — 41 tests

| Test (kind) | What is proved |
|---|---|
| `active_model_and_threshold_are_reported_unchanged` (R) | `tfidf-logreg-378bf20cb5e6`, 0.26, uncalibrated |
| `demo_documents_are_processed_and_equal_the_earlier_stages` ×5 (P/R) | A1, A2, B, C1, C2 are `processed`; candidate and evidence-status counts equal Stage 06; no check failed; schema valid; ids resolve |
| `every_raw_and_interpreted_value_is_identical_to_the_earlier_stages` ×5 (R) | 0 differences from Extraction and Interpretation |
| `demo_b_keeps_the_ambiguous_pound_sign_ambiguous_everywhere` (P) | `£` stays ambiguous, total keeps its ambiguous currency object, no ISO code invented anywhere |
| `demo_b_lists_the_unmapped_label_and_flags_the_uncatalogued_column` (P) | `REQUESTED BY`; `col_amount` uncatalogued; 10 cells |
| `demo_b_navigation_is_block_level_for_every_verified_candidate` (P) | block-level only |
| `wrapped_cells_are_missing_evidence_with_no_invented_location` (P) | demo C2: four `missing_evidence`, no box |
| `safe_refusal_demo_d_has_zero_candidates_and_shows_the_uncalibrated_guess` (N/R) | `not_processed`, 0 candidates, guess shown as a guess, no fallback |
| `a_fake_pdf_is_rejected_by_intake_and_nothing_is_read` (N) | `failed`, `INTAKE_REJECTED` |
| `the_chain_is_deterministic_and_ids_are_unique_across_documents` (D) | byte-identical twice; `output_id` and evidence ids unique across five documents |
| `a_different_pdf_offered_for_demo_b_gives_rejected_inputs…` (N) | digest mismatch; `version_mismatch` from `resolve()` |
| `inputs_of_two_documents_are_rejected` (N) | `INPUTS_DIFFERENT_DOCUMENTS` |
| `the_tampered_reference_of_a_real_document_is_invalid…` (N) | exactly the total and its currency (they share one reference object) |
| `a_rotated_copy_of_demo_b_is_partially_verified…` (N) | `PAGE_ROTATED`, nothing verified, nothing navigable |
| `nothing_is_modified_by_assembling_the_output` (R) | stage results and PDF unchanged |
| `stored_synthetic_documents_produce_a_valid_output` ×12 (P/N/R) | all 12 golden synthetic documents (all six types and refusals): valid, no failed check, outcome fits the expected pipeline status |
| `cli_pdf_summary_exit_0…` (P), `cli_exit_1_for_a_safe_refusal_and_a_fake_pdf` (N), `cli_missing_model_is_an_error_exit_2…` (N), `cli_wrong_kind_of_json_and_unreadable_file_are_exit_2` (N), `cli_json_mode_equals_pdf_mode_and_application_labels_are_echoed` (P/D), `cli_out_report_dir_and_check_roundtrip` (P/N) | exit codes 0/1/2; JSON mode = PDF mode; labels; artifacts with SHA-256 equal the files; `--check` passes and fails on an edited copy; the original PDF untouched |

### A3. `test_output_summary.py` — the summary is a pure view of the JSON — 9 tests
Pure function; every number equals the JSON; every candidate once with its evidence id; `?` marks exactly the unconfirmed values; never claims approval/correctness; missing shown as `-` not zero; refusal summary; rejected-intake summary renders; pipes/newlines do not break the table.

### A4. `test_output_runners.py` — the manual runners — 5 tests
Seven-stage walkthrough passes for demo B and demo D (checklist left unticked, status text present); a missing PDF is exit 2; the 29-scenario demo runner passes; `--list`, `--only` and an unknown id (exit 2).

---

## B. `run_output_demo.py` scenarios (ids OUT-Txx; manual commands in the guide)

| Id | Scenario | Input | Expected |
|---|---|---|---|
| OUT-T01 | happy path, purchase order | demo B | processed; 28 candidates (24 `location_verified`, 4 `not_required`); counts = Stage 06 |
| OUT-T02 | invoices | demo A1, A2 | processed; 37 each |
| OUT-T03 | packing slip | demo C1 | processed; 29; type stays `packing_slip` |
| OUT-T04 | wrapped cells | demo C2 | 4 `missing_evidence`, no box, no navigation |
| OUT-T05 | ML safe refusal | demo D | `not_processed`, 0 candidates, no fallback |
| OUT-T06 | non-PDF (N) | fake.pdf | `failed`, `INTAKE_REJECTED`, exit 1 |
| OUT-T07 | raw value preservation | 5 documents | 0 differences |
| OUT-T08 | interpreted/currency/assumptions preservation | B, A1 | 0 differences; `£` ambiguous |
| OUT-T09 | evidence-id resolution | B | all 28 `resolved`; other digest → `version_mismatch` |
| OUT-T10 | **version mismatch (N)** | B + another PDF; changed copy | `rejected_inputs`, withheld, both digests |
| OUT-T11 | **invalid reference (N)** | B with a damaged quote | exactly the damaged candidates `invalid_reference`, no navigation |
| OUT-T12 | rotated page (N) | rotated copy of B | `PAGE_ROTATED`, nothing verified/navigable |
| OUT-T13 | scanned page, **simulated** (N) | B, Reading edited in memory | `partial`, `PAGE_NEEDS_OCR`, not "field missing" |
| OUT-T14 | inputs of two documents (N) | B + A1 Interpretation | `rejected_inputs` |
| OUT-T15 | ambiguity kept | B | ambiguous but `location_verified`; `?` in the summary |
| OUT-T16 | missing ≠ zero | B | 4 `not_present` → null, `not_required` |
| OUT-T17 | unmapped labels and coverage | B | `REQUESTED BY` listed; coverage copied |
| OUT-T18 | item identity | B, A1 | `col_amount` `catalogued=false`; counts equal Extraction |
| OUT-T19 | conflicting candidates | hand-built fixture | `tax_amount#0/#1`, none chosen |
| OUT-T20 | determinism | B twice, A1 | identical bytes; no timestamp; different PDF → different `output_id` |
| OUT-T21 | vocabulary | 6 outputs | no forbidden key; injected `approved` found (N) |
| OUT-T22 | multi-facet status | 6 outputs | outcome + binding + native statuses; no `success` |
| OUT-T23 | application slots | B ± labels | null by default; echoed; ids unchanged; malformed rejected (N) |
| OUT-T24 | links to Stage 06 artifacts | B | HTML + annotated PDF listed with SHA-256 = files; PDF unchanged |
| OUT-T25 | summary = JSON | 5 documents | exact |
| OUT-T26 | schema, unknown field, `--check` | all; edited copy | valid; unknown field tolerated; edited file fails (N) |
| OUT-T27 | comparison-ready handles | A1 + C1 | each handle resolves to its own document; no finding key; no Backend mapping |
| OUT-T28 | read-only (file hashes) | B stage JSON + PDF | 7 files byte-identical before/after |
| OUT-T29 | command-line errors (N) | missing model, wrong JSON kind, bad label, missing PDF | exit 2 + message; 0 and 1 as documented |
| *(OUT-T30)* | seven-stage one-command run | B, D | `run_seven_stage_walkthrough.py` (section C) |

## C. `run_seven_stage_walkthrough.py` (one command, same PDF, seven stages)

Stages 1–6 are the six-stage walkthrough's own functions, imported unchanged (71 checks on demo B). **Stage 7** adds 24 checks on demo B (schema; no failed OUT-V; outcome fits the earlier stages; native statuses; id and digest equal in Stages 1, 2, 6, 7; null application slots; classification equals Stage 3; vocabulary; determinism; disk file = in-memory document; summary equals JSON; every Evidence record, raw value, interpreted value, evidence id and reference/check/provenance equal Stage 4–6; evidence-status counts; ambiguity kept; missing ≠ zero; artifacts listed with correct SHA-256; block precision; PDF and six stage files byte-identical) and **7 negative scenarios** (other PDF offered; Output edited after production; injected `approved`; demo D refusal; fake.pdf; two documents mixed; Evidence/Extraction disagreement). The combined report leaves its manual checklist **unticked**.

## D. Not covered by any automatic test (honest list)

Real (non-synthetic) documents; real OCR output; real scanned pages (only simulated); multi-page real PDFs beyond a generated two-page fixture; a Backend consumer (none exists); the Frontend; the Backend adapter (not built); manual acceptance (the owner's).

# Stage 06 Evidence — Test Matrix

**Status: Implemented — Pending Manual MVP Acceptance.** Automated results below were produced by the assistant on 2026-11-29. **Manual acceptance has not been given**: nothing in the "Your result" column has been filled in. All documents are synthetic; no accuracy claim.

Related: [`EVIDENCE_MANUAL_TESTING_GUIDE.md`](EVIDENCE_MANUAL_TESTING_GUIDE.md) · [`EVIDENCE_IMPLEMENTATION.md`](EVIDENCE_IMPLEMENTATION.md) · [`EVIDENCE_MVP_CLOSURE.md`](EVIDENCE_MVP_CLOSURE.md)

PowerShell shortcuts used below (defined in guide section 0.4): `$P` demo PDFs folder, `$O` your output folder, `$EV` Evidence program, `$RUN` Evidence demo runner, `$WALK` six-stage walkthrough.

## 1. Actual results (assistant, 2026-11-29)

| Command | Result |
|---|---|
| `python -m pytest ragab_nlp\tests\evidence -q -p no:cacheprovider` | **108 passed** (61 core + 12 render + 35 integration with the active ML model) |
| `python -m pytest ragab_nlp\tests -q -p no:cacheprovider` | **792 passed** (684 earlier tests unchanged + 108 new; no existing test modified) |
| `python $RUN` | **37/37 scenarios PASS (183/183 checks)**, exit 0 |
| `python $WALK` | stages 1-6 PASS, **AUTOMATIC CHECKS: PASS (71/71)**, exit 0 (refusal PDF: 40/40) |
| every PowerShell block of the manual guide (40 blocks) | executed in one fresh PowerShell session; outputs as documented (lines marked MANUAL-ONLY open a window and were not run) |
| Intake, Reading, Understanding, Extraction, Interpretation, ML model | unchanged (`tfidf-logreg-378bf20cb5e6`, threshold 0.26 shown in every run) |

During development the first run of the demo runner had 4 failing scenarios: T-07 and V-1 (the damaged box was shifted so far that it also left the page), T-26 (a text scan that matched the word "match" inside a check message) and E-B (a duplicate-reference check pointed at the wrong field). These were errors in the runner's expectations, not in the stage, and were corrected before the numbers above. They are mentioned so the numbers are not read as "everything passed first time".

## 2. Matrix A — demo runner scenarios (generated from the runner's own output)

Part = end-to-end on real PDFs / tamper on a copy of real output / visual. Command prefix: `python $RUN --only <id>`.

| Id | Part | Feature | Input | Expected result | Command | PASS/FAIL criteria |
|---|---|---|---|---|---|---|
| E-A1 | end-to-end (real PDFs) | invoice headers and item rows | demo_A1_invoice.pdf | 37 records; {'location_verified': 34, 'not_required': 3}; 35 references (28 distinct); no failed check | `python $RUN --only E-A1` | PASS line, `checks 17/17` |
| E-A2 | end-to-end (real PDFs) | second invoice layout | demo_A2_invoice.pdf | 37 records; {'location_verified': 34, 'not_required': 3}; 35 references (28 distinct); no failed check | `python $RUN --only E-A2` | PASS line, `checks 17/17` |
| E-B | end-to-end (real PDFs) | purchase order headers and item rows | demo_B_purchase_order.pdf | 28 records; {'location_verified': 24, 'not_required': 4}; 27 references (22 distinct); no failed check | `python $RUN --only E-B` | PASS line, `checks 21/21` |
| E-C1 | end-to-end (real PDFs) | packing slip fields and item rows | demo_C1_packing_slip.pdf | 29 records; {'location_verified': 25, 'not_required': 4}; 26 references (21 distinct); no failed check | `python $RUN --only E-C1` | PASS line, `checks 17/17` |
| E-C2 | end-to-end (real PDFs) | packing slip with wrapped (ambiguous) item cells | demo_C2_packing_slip_wrapped.pdf | 38 records; {'location_verified': 29, 'missing_evidence': 4, 'not_required': 5}; 30 references (24 distinct); no failed check | `python $RUN --only E-C2` | PASS line, `checks 18/18` |
| E-D | end-to-end (real PDFs) | safe ML refusal: unresolved type gives no evidence records | demo_D_safe_refusal.pdf | unresolved -> Extraction/Interpretation claim no field -> Evidence has no record (safe refusal), but the document itself is still identified by its digest | `python $RUN --only E-D` | PASS line, `checks 3/3` |
| T-01 | tamper (real output, one thing damaged) | wrong version named by a reference | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-03'] fails | `python $RUN --only T-01` | PASS line, `checks 4/4` |
| T-02 | tamper (real output, one thing damaged) | source digest mismatch: a changed PDF file is offered | demo_B_purchase_order.pdf (copy in memory) | digest_mismatch; every reference invalid; the evidence is NEVER migrated to the new file | `python $RUN --only T-02` | PASS line, `checks 6/6` |
| T-03 | tamper (real output, one thing damaged) | wrong digest recorded in Reading (checked against the real file) | demo_B_purchase_order.pdf (copy in memory) | digest_mismatch; every reference invalid | `python $RUN --only T-03` | PASS line, `checks 2/2` |
| T-04 | tamper (real output, one thing damaged) | missing page | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-04'] fails | `python $RUN --only T-04` | PASS line, `checks 4/4` |
| T-05 | tamper (real output, one thing damaged) | missing block | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-06'] fails | `python $RUN --only T-05` | PASS line, `checks 4/4` |
| T-06 | tamper (real output, one thing damaged) | invalid coordinates: box outside the page | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-07', 'EV-08'] fails | `python $RUN --only T-06` | PASS line, `checks 4/4` |
| T-07 | tamper (real output, one thing damaged) | box moved inside the page (not the block's box) | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-08'] fails | `python $RUN --only T-07` | PASS line, `checks 4/4` |
| T-08 | tamper (real output, one thing damaged) | quote mismatch: quote not found in the block | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-09', 'EV-13'] fails | `python $RUN --only T-08` | PASS line, `checks 4/4` |
| T-09 | tamper (real output, one thing damaged) | reference to another document | demo_B_purchase_order.pdf (copy in memory) | invalid_reference; ['EV-01'] fails | `python $RUN --only T-09` | PASS line, `checks 4/4` |
| T-10 | tamper (real output, one thing damaged) | no fake precision: a 'word'-level claim cannot be verified | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified; ['EV-10'] unavailable | `python $RUN --only T-10` | PASS line, `checks 5/5` |
| T-11 | tamper (real output, one thing damaged) | optional quote missing | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified; ['EV-09'] unavailable | `python $RUN --only T-11` | PASS line, `checks 5/5` |
| T-12 | tamper (real output, one thing damaged) | optional box missing: explicit location unavailable | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified; ['EV-07', 'EV-08'] unavailable | `python $RUN --only T-12` | PASS line, `checks 5/5` |
| T-13 | tamper (real output, one thing damaged) | missing evidence on an extracted value | demo_B_purchase_order.pdf (copy in memory) | missing_evidence; nothing is invented (no box, no quote); the field identity is kept | `python $RUN --only T-13` | PASS line, `checks 3/3` |
| T-14 | tamper (real output, one thing damaged) | ambiguous value with a valid location stays ambiguous | demo_B_purchase_order.pdf (copy in memory) | value stays ambiguous (no code invented) AND the location is verified: the two statuses are independent | `python $RUN --only T-14` | PASS line, `checks 1/1` |
| T-15 | tamper (real output, one thing damaged) | Interpretation altered a reference (not preserved) | demo_B_purchase_order.pdf (copy in memory) | invalid_reference, EV-15 (the reference was not preserved) | `python $RUN --only T-15` | PASS line, `checks 1/1` |
| T-16 | tamper (real output, one thing damaged) | Interpretation altered the raw value | demo_B_purchase_order.pdf (copy in memory) | invalid_reference, EV-14 (candidate differs from Extraction's) | `python $RUN --only T-16` | PASS line, `checks 1/1` |
| T-17 | tamper (real output, one thing damaged) | row identity not preserved (unknown row id) | demo_B_purchase_order.pdf (copy in memory) | invalid_reference, EV-16 (row identity not preserved); the other rows are untouched | `python $RUN --only T-17` | PASS line, `checks 2/2` |
| T-18 | tamper (real output, one thing damaged) | cell reference page differs from its row's page | demo_B_purchase_order.pdf (copy in memory) | invalid_reference, EV-16 (the cell's reference page differs from its row's page) | `python $RUN --only T-18` | PASS line, `checks 1/1` |
| T-19 | tamper (real output, one thing damaged) | scanned / OCR page limitation (simulated) | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified (EV-05 unavailable, OI-14), nothing fails | `python $RUN --only T-19` | PASS line, `checks 1/1` |
| T-20 | tamper (real output, one thing damaged) | rotated page limitation (simulated) | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified (EV-11, OI-25); NO overlay on the rotated page; the limitation is reported | `python $RUN --only T-20` | PASS line, `checks 2/2` |
| T-21 | tamper (real output, one thing damaged) | reference spanning several blocks | demo_B_purchase_order.pdf (copy in memory) | location_partially_verified (EV-12): only the union can be verified, not which block holds the value | `python $RUN --only T-21` | PASS line, `checks 1/1` |
| T-22 | tamper (real output, one thing damaged) | Reading without a digest: nothing can be location_verified | demo_B_purchase_order.pdf (copy in memory) | evidenced but nothing can be location_verified (not bound to an exact source): location_partially_verified | `python $RUN --only T-22` | PASS line, `checks 2/2` |
| T-23 | tamper (real output, one thing damaged) | inputs of two different documents are rejected | demo_A1 output + demo_B Reading | rejected_inputs, no records | `python $RUN --only T-23` | PASS line, `checks 1/1` |
| T-24 | tamper (real output, one thing damaged) | deterministic evidence ids bound to the content digest | demo_B (+ demo_A1 for T-26) | identical JSON for identical input (no timestamps); a different source digest gives entirely different ids | `python $RUN --only T-24` | PASS line, `checks 4/4` |
| T-25 | tamper (real output, one thing damaged) | comparison-ready lookup: evidence id -> document, version, field, location; never switches version | demo_B (+ demo_A1 for T-26) | resolved / version_mismatch (no record returned, never switched) / not_found | `python $RUN --only T-25` | PASS line, `checks 3/3` |
| T-26 | tamper (real output, one thing damaged) | two sides referenced independently, no comparison made | demo_B (+ demo_A1 for T-26) | two independent ids, each resolving to its own document, exact version, field and location; NO comparison, NO finding, NO match is produced | `python $RUN --only T-26` | PASS line, `checks 3/3` |
| T-27 | tamper (real output, one thing damaged) | REAL rotated page (a rotated copy of demo B): partially verified, no overlay | rotated copy of demo_B (real) | every reference location_partially_verified (EV-11 unavailable, OI-25), none invalid, NO overlay on the rotated page, the limitation reported | `python $RUN --only T-27` | PASS line, `checks 5/5` |
| V-1 | visual | invalid reference is not highlighted | demo PDFs | the invalid reference is NOT highlighted; every other valid field still is | `python $RUN --only V-1` | PASS line, `checks 3/3` |
| V-2 | visual | ambiguous value is marked, not presented as confirmed | demo PDFs | an ambiguous value is marked '?' in its label; a box is dashed only when EVERY value in it is not confirmed | `python $RUN --only V-2` | PASS line, `checks 2/2` |
| V-3 | visual | rotated page: no overlay, limitation reported | demo PDFs | location_partially_verified (EV-11, OI-25); NO overlay on the rotated page; the limitation is reported | `python $RUN --only V-3` | PASS line, `checks 2/2` |
| V-4 | visual | original PDFs are byte-identical after every annotation | demo PDFs | identical (annotated output is always a new file) | `python $RUN --only V-4` | PASS line, `checks 1/1` |

Your result for each row: (blank) — to be filled by you.

## 3. Matrix B — guide tests (command line, PDFs, files)

| Test | Feature | Input | Expected | Command (see guide) | PASS/FAIL criteria |
|---|---|---|---|---|---|
| A-0 | one command, six stages, combined report | demo_B_purchase_order.pdf | six `[PASS]` stages, `AUTOMATIC CHECKS: PASS (71/71)`, files 01-06 + report | `python $WALK` | exit 0, all PASS, files exist |
| A-0n | refusal path / non-PDF | demo_D_safe_refusal.pdf; fake.pdf | 40/40, exit 0; `not_a_pdf`, exit 1 | `python $WALK --pdf ...` | as stated |
| A-1 | Stage 1 Intake, local validation | demo B | accepted, SHA-256 `d4176f78...`, 4 negatives PASS | `python $WALK --stage 1`; `Get-FileHash` | digests equal |
| A-2 | Stage 2 Reading | demo B | `status=completed pages=1 blocks=35 tables=2`; numbered block rectangles | `python ragab_nlp\reading\reading_stage.py --pdf ... --summary` | counts equal; negative fake.pdf -> `failed`, exit 1 |
| A-3 | Stage 3 Understanding (ML) | demo B | `detected -> purchase_order`, model `tfidf-logreg-378bf20cb5e6`, 0.605 | `python ragab_nlp\understanding\pipeline.py --pdf ... --summary` | negatives: D unresolved; missing model exit 2 |
| A-4 | Stage 4 Extraction | demo B | `extracted (ok) type=purchase_order`; 18 header fields; 2 item rows | `python ragab_nlp\extraction\extraction_stage.py --pdf ... --summary` | negative D `type_unresolved`, exit 1 |
| A-5 | Stage 5 Interpretation | demo B | `£720.60 -> 720.60`; currency ambiguous; summary as guide | `python ragab_nlp\interpretation\interpretation_stage.py --pdf ... --summary` | negatives: D exit 1; wrong JSON exit 2 |
| A-6 | Stage 6 Evidence | demo B | 28 records: 24 `location_verified` + 4 `not_required`; 13 boxes | `python $EV --pdf ... --summary --report-dir ...` | negative D `not_evidenced`, exit 1 |
| B-1 | invoice headers | demo A1 | 37 records; 34 + 3; 35 refs (28 distinct) | `python $EV --pdf $P\demo_A1_invoice.pdf --summary` | no failed check |
| B-2 | PO headers, item rows | demo B | E-B 21/21; duplicates share one reference id | `python $RUN --only E-B` | PASS |
| B-3 | packing slip | demo C1 | 29 records; 25 + 4 | `python $EV --pdf $P\demo_C1_packing_slip.pdf --summary` | no failed check |
| B-4 | ambiguous cells -> missing_evidence | demo C2 | 4 cells `missing_evidence`; no box | `python $EV --pdf $P\demo_C2_packing_slip_wrapped.pdf --summary` | exactly those 4 |
| B-5 | source-digest mismatch | demo B + changed copy | verified; then `digest_mismatch`, 24 invalid, no annotated PDF | three-JSON command with `--source-pdf` | as guide |
| B-6 | invalid references | T-04..T-09 + edited JSON | one specific check fails each | `python $RUN --only T-04` ... | as guide |
| B-7 | version mismatch / wrong digest | T-01 + edited JSON | `EV-03` / `EV-02` | see guide | as guide |
| B-8 | missing evidence / ambiguous + valid location | T-13, T-14 | missing_evidence; ambiguous/location_verified | `python $RUN --only T-13` | PASS |
| B-9 | row / cell identity | T-17, T-18 | `EV-16` (+14, 15) | `python $RUN --only T-17` | PASS |
| B-10 | Interpretation preservation | T-15, T-16 | `EV-15`; `EV-13`+`EV-14` | `python $RUN --only T-15` | PASS |
| B-11 | scanned / rotated | T-19, T-20, T-27 (real rotated) | partially verified; nothing drawn | `python $RUN --only T-27` | PASS |
| B-12 | visual inspection | V-1, V-2, V-4 | invalid not drawn; ambiguous marked `?`; originals unchanged | `python $RUN --only V-1` | PASS |
| B-13 | safe ML refusal | demo D | unresolved -> not_evidenced | `python $EV --pdf $P\demo_D_safe_refusal.pdf --summary` | exit 1 |
| B-14 | deterministic ids | demo B twice | `identical: True` | `Get-FileHash` comparison | True |
| B-15 | comparison-ready lookup | T-25, T-26 | resolved / version_mismatch / not_found | `python $RUN --only T-25` | PASS |
| B-16 | clear errors | bad args / files / no model | exit 2, one-line message | see guide | exit 2, no traceback |
| C | automated tests, demo, walkthrough | — | 108; 792; 37/37; 71/71 | guide part C | numbers equal |

Your result column: **not filled** (see the results sheet in the guide, section 5).

## 4. Matrix C — automated tests (108, generated from pytest collection)

| File | Test | What it checks |
|---|---|---|
| test_evidence_core.py | `test_valid_references_are_location_verified` | valid references are location verified |
| test_evidence_core.py | `test_value_status_and_evidence_status_are_separate` | value status and evidence status are separate |
| test_evidence_core.py | `test_state_driven_statuses` | state driven statuses |
| test_evidence_core.py | `test_ambiguous_cell_without_reference_keeps_identity_and_invents_nothing` | ambiguous cell without reference keeps identity and invents nothing |
| test_evidence_core.py | `test_document_binding_and_source_version` | document binding and source version |
| test_evidence_core.py | `test_item_rows_and_cells_keep_table_identity` | item rows and cells keep table identity |
| test_evidence_core.py | `test_provenance_is_recorded` | provenance is recorded |
| test_evidence_core.py | `test_pdf_file_with_matching_digest_is_verified` | pdf file with matching digest is verified |
| test_evidence_core.py | `test_changed_pdf_bytes_fail_source_identity_for_every_reference` | changed pdf bytes fail source identity for every reference |
| test_evidence_core.py | `test_wrong_digest_in_reading_fails_against_the_file` | wrong digest in reading fails against the file |
| test_evidence_core.py | `test_missing_digest_gives_at_most_partial` | missing digest gives at most partial |
| test_evidence_core.py | `test_unreadable_file_is_reported_not_raised` | unreadable file is reported not raised |
| test_evidence_core.py | `test_wrong_version_in_reference` | wrong version in reference |
| test_evidence_core.py | `test_application_version_supplied` | application version supplied |
| test_evidence_core.py | `test_reference_to_another_document` | reference to another document |
| test_evidence_core.py | `test_reference_without_document_id` | reference without document id |
| test_evidence_core.py | `test_missing_page` | missing page |
| test_evidence_core.py | `test_missing_block` | missing block |
| test_evidence_core.py | `test_block_no_disagreement` | block no disagreement |
| test_evidence_core.py | `test_invalid_coordinates` | invalid coordinates |
| test_evidence_core.py | `test_box_moved_inside_the_page_is_caught` | box moved inside the page is caught |
| test_evidence_core.py | `test_quote_mismatch` | quote mismatch |
| test_evidence_core.py | `test_quote_found_but_different_from_the_candidate` | quote found but different from the candidate |
| test_evidence_core.py | `test_found_quote_never_means_factual_verification` | found quote never means factual verification |
| test_evidence_core.py | `test_quote_with_different_white_space_is_traceable` | quote with different white space is traceable |
| test_evidence_core.py | `test_missing_optional_quote_or_box_is_partial_not_invalid` | missing optional quote or box is partial not invalid |
| test_evidence_core.py | `test_precision_other_than_block_is_not_accepted_as_proof` | precision other than block is not accepted as proof |
| test_evidence_core.py | `test_malformed_reference_object` | malformed reference object |
| test_evidence_core.py | `test_interpretation_that_altered_a_reference_is_invalid` | interpretation that altered a reference is invalid |
| test_evidence_core.py | `test_interpretation_that_added_a_reference_is_invalid` | interpretation that added a reference is invalid |
| test_evidence_core.py | `test_interpretation_that_invented_a_reference_for_an_ambiguous_cell_is_invalid` | interpretation that invented a reference for an ambiguous cell is invalid |
| test_evidence_core.py | `test_interpretation_that_changed_the_raw_value_is_invalid` | interpretation that changed the raw value is invalid |
| test_evidence_core.py | `test_interpretation_that_changed_the_extraction_state_is_invalid` | interpretation that changed the extraction state is invalid |
| test_evidence_core.py | `test_field_missing_from_extraction` | field missing from extraction |
| test_evidence_core.py | `test_record_level_failure_marks_even_a_not_required_record` | record level failure marks even a not required record |
| test_evidence_core.py | `test_inputs_are_never_modified` | inputs are never modified |
| test_evidence_core.py | `test_candidate_values_are_copied_unchanged` | candidate values are copied unchanged |
| test_evidence_core.py | `test_multi_page_document` | multi page document |
| test_evidence_core.py | `test_cell_reference_on_the_wrong_page_is_invalid` | cell reference on the wrong page is invalid |
| test_evidence_core.py | `test_row_not_in_extraction` | row not in extraction |
| test_evidence_core.py | `test_row_table_or_page_changed_by_interpretation` | row table or page changed by interpretation |
| test_evidence_core.py | `test_column_not_in_extraction_row` | column not in extraction row |
| test_evidence_core.py | `test_scanned_page_is_at_most_partial` | scanned page is at most partial |
| test_evidence_core.py | `test_ocr_text_source_is_at_most_partial` | ocr text source is at most partial |
| test_evidence_core.py | `test_rotated_page_limitation_is_reported` | rotated page limitation is reported |
| test_evidence_core.py | `test_multi_block_reference_is_partial_and_checked_against_the_union` | multi block reference is partial and checked against the union |
| test_evidence_core.py | `test_ids_are_deterministic` | ids are deterministic |
| test_evidence_core.py | `test_a_different_source_digest_gives_entirely_different_ids` | a different source digest gives entirely different ids |
| test_evidence_core.py | `test_different_fields_in_the_same_block_have_different_ids` | different fields in the same block have different ids |
| test_evidence_core.py | `test_duplicate_references_are_preserved_and_share_one_reference_id` | duplicate references are preserved and share one reference id |
| test_evidence_core.py | `test_conflicting_candidates_stay_independent` | conflicting candidates stay independent |
| test_evidence_core.py | `test_id_does_not_depend_on_statuses_or_values` | id does not depend on statuses or values |
| test_evidence_core.py | `test_unresolved_type_gives_no_records` | unresolved type gives no records |
| test_evidence_core.py | `test_inputs_of_different_documents_are_rejected` | inputs of different documents are rejected |
| test_evidence_core.py | `test_reading_not_available` | reading not available |
| test_evidence_core.py | `test_wrong_stage_inputs_raise` | wrong stage inputs raise |
| test_evidence_core.py | `test_index_resolves_an_id_to_document_version_field_and_location` | index resolves an id to document version field and location |
| test_evidence_core.py | `test_resolve_never_switches_to_another_version` | resolve never switches to another version |
| test_evidence_core.py | `test_two_sides_can_be_referenced_independently` | two sides can be referenced independently |
| test_evidence_core.py | `test_stage_does_not_claim_comparison_or_approval` | stage does not claim comparison or approval |
| test_evidence_core.py | `test_rules_file_is_consistent_with_the_code` | rules file is consistent with the code |
| test_evidence_integration_ml.py | `test_active_model_and_threshold_are_unchanged` | active model and threshold are unchanged |
| test_evidence_integration_ml.py | `test_every_real_reference_validates_on_stored_readings` x11 | every real reference validates on stored readings |
| test_evidence_integration_ml.py | `test_earlier_stage_outputs_are_not_modified_by_evidence` x4 | earlier stage outputs are not modified by evidence |
| test_evidence_integration_ml.py | `test_unresolved_or_unsupported_documents_are_refused_without_records` | unresolved or unsupported documents are refused without records |
| test_evidence_integration_ml.py | `test_ids_are_deterministic_and_unique_across_documents` | ids are deterministic and unique across documents |
| test_evidence_integration_ml.py | `test_demo_pdfs_end_to_end` x5 | demo pdfs end to end |
| test_evidence_integration_ml.py | `test_demo_reference_total_is_153_and_all_verified` | demo reference total is 153 and all verified |
| test_evidence_integration_ml.py | `test_ambiguous_wrapped_cells_have_no_evidence_but_keep_identity` | ambiguous wrapped cells have no evidence but keep identity |
| test_evidence_integration_ml.py | `test_purchase_order_headers_and_item_rows` | purchase order headers and item rows |
| test_evidence_integration_ml.py | `test_safe_refusal_pdf` | safe refusal pdf |
| test_evidence_integration_ml.py | `test_a_document_cannot_be_evidenced_with_another_documents_reading` | a document cannot be evidenced with another documents reading |
| test_evidence_integration_ml.py | `test_evidence_of_one_file_is_invalid_against_a_changed_file` | evidence of one file is invalid against a changed file |
| test_evidence_integration_ml.py | `test_real_rotated_copy_of_a_demo_pdf_is_partially_verified_and_not_drawn` | real rotated copy of a demo pdf is partially verified and not drawn |
| test_evidence_integration_ml.py | `test_cli_pdf_summary_and_json` | cli pdf summary and json |
| test_evidence_integration_ml.py | `test_cli_safe_refusal_exit_1` | cli safe refusal exit 1 |
| test_evidence_integration_ml.py | `test_cli_missing_model_is_an_error_not_a_fallback` | cli missing model is an error not a fallback |
| test_evidence_integration_ml.py | `test_cli_clear_errors` | cli clear errors |
| test_evidence_integration_ml.py | `test_cli_stored_json_files_digest_check_and_report` | cli stored json files digest check and report |
| test_evidence_render.py | `test_annotated_copy_is_written_and_the_original_is_untouched` | annotated copy is written and the original is untouched |
| test_evidence_render.py | `test_boxes_come_from_runtime_references_only` | boxes come from runtime references only |
| test_evidence_render.py | `test_invalid_and_missing_references_get_no_highlight` | invalid and missing references get no highlight |
| test_evidence_render.py | `test_ambiguous_value_with_valid_location_is_marked_not_confirmed` | ambiguous value with valid location is marked not confirmed |
| test_evidence_render.py | `test_changed_file_gets_no_highlight` | changed file gets no highlight |
| test_evidence_render.py | `test_output_may_not_overwrite_the_original` | output may not overwrite the original |
| test_evidence_render.py | `test_rotated_page_is_not_drawn_and_reported` | rotated page is not drawn and reported |
| test_evidence_render.py | `test_non_text_layer_page_is_not_drawn` | non text layer page is not drawn |
| test_evidence_render.py | `test_html_report_content` | html report content |
| test_evidence_render.py | `test_report_files_are_written` | report files are written |
| test_evidence_render.py | `test_stage_box_builders_use_real_references` | stage box builders use real references |
| test_evidence_render.py | `test_stage_annotated_pdfs` | stage annotated pdfs |

## 5. Matrix D — required coverage -> tests

| Required coverage | Tests |
|---|---|
| valid references | test_valid_references_are_location_verified, test_every_real_reference_validates_on_stored_readings (12 documents), test_demo_pdfs_end_to_end (5 PDFs), test_demo_reference_total_is_153_and_all_verified |
| wrong version | test_wrong_version_in_reference, test_application_version_supplied |
| wrong digest / changed source file | test_changed_pdf_bytes_fail_source_identity_for_every_reference, test_wrong_digest_in_reading_fails_against_the_file, test_missing_digest_gives_at_most_partial, test_evidence_of_one_file_is_invalid_against_a_changed_file, test_cli_stored_json_files_digest_check_and_report, test_changed_file_gets_no_highlight |
| missing page | test_missing_page (5 bad values) |
| missing block | test_missing_block (5 bad values), test_block_no_disagreement |
| invalid coordinates | test_invalid_coordinates (6 shapes), test_box_moved_inside_the_page_is_caught |
| quote mismatch | test_quote_mismatch, test_quote_found_but_different_from_the_candidate, test_quote_with_different_white_space_is_traceable |
| missing evidence | test_state_driven_statuses, test_ambiguous_cell_without_reference_keeps_identity_and_invents_nothing, test_missing_optional_quote_or_box_is_partial_not_invalid, test_ambiguous_wrapped_cells_have_no_evidence_but_keep_identity |
| ambiguous evidence | test_value_status_and_evidence_status_are_separate, test_ambiguous_value_with_valid_location_is_marked_not_confirmed (render), test_purchase_order_headers_and_item_rows |
| multi-page documents | test_multi_page_document, test_cell_reference_on_the_wrong_page_is_invalid (a 2-page real PDF built in a temp folder) |
| row / cell references | test_item_rows_and_cells_keep_table_identity, test_row_not_in_extraction, test_row_table_or_page_changed_by_interpretation, test_column_not_in_extraction_row, test_cell_reference_on_the_wrong_page_is_invalid |
| interpretation preservation | test_interpretation_that_altered_a_reference_is_invalid, test_interpretation_that_added_a_reference_is_invalid, test_interpretation_that_invented_a_reference_for_an_ambiguous_cell_is_invalid, test_interpretation_that_changed_the_raw_value_is_invalid, test_interpretation_that_changed_the_extraction_state_is_invalid, test_candidate_values_are_copied_unchanged |
| unresolved types | test_unresolved_type_gives_no_records, test_unresolved_or_unsupported_documents_are_refused_without_records (stored readings), test_safe_refusal_pdf, test_cli_safe_refusal_exit_1 |
| tampered references | all of the negative tests above + test_malformed_reference_object, test_precision_other_than_block_is_not_accepted_as_proof, test_reference_to_another_document, test_reference_without_document_id, test_inputs_of_different_documents_are_rejected |
| deterministic ids | test_ids_are_deterministic, test_a_different_source_digest_gives_entirely_different_ids, test_id_does_not_depend_on_statuses_or_values, test_duplicate_references_are_preserved_and_share_one_reference_id, test_ids_are_deterministic_and_unique_across_documents, test_cli_pdf_summary_and_json (byte-identical files) |
| regression with earlier stages | test_active_model_and_threshold_are_unchanged, test_earlier_stage_outputs_are_not_modified_by_evidence, test_inputs_are_never_modified, the whole earlier suite (684 tests, unchanged): full run 792 passed |
| rotated / scanned / unsupported | test_rotated_page_limitation_is_reported, test_scanned_page_is_at_most_partial, test_ocr_text_source_is_at_most_partial, test_multi_block_reference_is_partial_and_checked_against_the_union, test_real_rotated_copy_of_a_demo_pdf_is_partially_verified_and_not_drawn, test_rotated_page_is_not_drawn_and_reported, test_non_text_layer_page_is_not_drawn |
| comparison-ready lookup | test_index_resolves_an_id_to_document_version_field_and_location, test_resolve_never_switches_to_another_version, test_two_sides_can_be_referenced_independently, test_stage_does_not_claim_comparison_or_approval, test_conflicting_candidates_stay_independent |
| visual inspection | test_annotated_copy_is_written_and_the_original_is_untouched, test_boxes_come_from_runtime_references_only, test_invalid_and_missing_references_get_no_highlight, test_output_may_not_overwrite_the_original, test_html_report_content, test_report_files_are_written, test_stage_box_builders_use_real_references, test_stage_annotated_pdfs |
| command line | test_cli_pdf_summary_and_json, test_cli_safe_refusal_exit_1, test_cli_missing_model_is_an_error_not_a_fallback, test_cli_clear_errors, test_cli_stored_json_files_digest_check_and_report |

## 6. Coverage summary

| Item | State |
|---|---|
| Capabilities implemented | source identity (digest, version token, application version slot), 16 reference/record checks + 3 input checks, 6 evidence statuses, value/evidence status separation, deterministic evidence + reference ids, id index and `resolve`, duplicate and conflicting-candidate handling, HTML report, annotated PDF copies (reading / extraction / interpretation / evidence), CLI with JSON-file mode, six-stage walkthrough |
| Tested automatically | 108 Stage 06 tests (61 core on a real PDF + hand-built Extraction + real Interpretation, 12 render, 35 end-to-end with the active ML model including 12 stored synthetic readings, 5 demo PDFs, a real rotated copy and the CLI); full suite 792 passed |
| Demo scenarios run by the assistant | 37 (6 end-to-end, 27 tamper, 4 visual), 183 checks, all PASS; walkthrough 71 + 40 checks |
| **Tested manually by the user** | **0 — none yet** |
| **Awaiting the user's verification** | **all of Matrix A, B and the guide's checklist** |
| Document types in the manual demo | invoice, purchase order, packing slip, unresolved. Credit note, shipping order, goods received note: automated only (stored synthetic readings) |
| Known gaps | block-level only; ambiguous cells have no reference (Extraction 0.1); no OCR page ever tested with a real OCR engine (the scanned case is simulated by editing Reading's page status); rotated page: boxes unavailable (OI-25), reported; no application version supplied; no real documents; no comparison, findings, approval or human review |


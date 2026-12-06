# Phase 07 - end-to-end test matrix (generated)

Generated from `evidence/acceptance_results.json` by `services/document-processor/local_agent/tests/render_matrix.py`. Every scenario runs the REAL local workflow: the real seven-stage chain per PDF in a subprocess, the real Stage 08 engine and the real Stage 09 advisory adapter. Two exceptions are stated in the Limitations column: stub scripts replace the comparison engine in S12 and the worker in two S14 cases, to prove how the orchestrator handles a bad engine or a crashing worker.

| ID | Scenario | Required scenario | Assertions | Result |
|---|---|---|---|---|
| S01 | Two compatible documents with matching values | required scenario 1 | 7 / 7 | PASS |
| S02 | Golden path: Invoice quantity 10 versus Packing Slip quantity 9 (IP03) | required scenario 2 / golden path | 16 / 16 | PASS |
| S03 | Partial shipment (IP04) | required scenario 3 | 4 / 4 | PASS |
| S04 | Missing and ambiguous fields (IP06 and G09) | required scenario 4 | 4 / 4 | PASS |
| S05 | Unsupported document pair (credit note + purchase order; purchase order + invoice) | required scenario 5 | 6 / 6 | PASS |
| S06 | Classifier refusal (non-trade document, score below the threshold) | required scenario 6 | 6 / 6 | PASS |
| S07 | Invalid PDF inputs | required scenario 7 | 18 / 18 | PASS |
| S08 | Missing evidence / unavailable overlays | required scenario 8 | 5 / 5 | PASS |
| S09 | Tampered source digest | required scenario 9 | 4 / 4 | PASS |
| S10 | Unresolved relationship | required scenario 10 | 4 / 4 | PASS |
| S11 | Different units of measure (IP05) | required scenario 11 | 3 / 3 | PASS |
| S12 | Missing or malformed comparison output | required scenario 12 | 16 / 16 | PASS |
| S13 | Repeat processing and deterministic results | required scenario 13 | 6 / 6 | PASS |
| S14 | Failed processing stage | required scenario 14 | 10 / 10 | PASS |

S15 (UI loading, empty and error states) is covered by the frontend tests, see `FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md` and `FINAL_VALIDATION_REPORT.md`.

## S01 - Two compatible documents with matching values

- **Expected (written before the run):** Invoice + Packing Slip (same transaction, same quantities): category matched_within_checked_scope; no MISMATCH finding.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP01, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP01, second, `ps_base.pdf`, `9f32da6198c80c95c91da51ed4100cb7e87290b7ef5a3fe1d908886f4fb8f570`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `matched_within_checked_scope`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] both documents processed by all seven stages
  - [x] comparison compared
  - [x] category is matched_within_checked_scope
  - [x] no finding is a MISMATCH
  - [x] the quantity finding IP-12:BK-R201 is MATCH
  - [x] relationship is an assumption, never verified
  - [x] advisory built and non-authoritative
- **Evidence files:** [`evidence/S01/report.md`](evidence/S01/report.md)

## S02 - Golden path: Invoice quantity 10 versus Packing Slip quantity 9 (IP03)

- **Expected (written before the run):** Real processing of both PDFs, Stage 08 outcome potential_mismatch with IP-12:BK-R201 = MISMATCH (invoice 10, packing slip 9, SKU BK-R201); never forced to MATCH.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP03_invoice_packing_quantity_discrepancy, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP03_invoice_packing_quantity_discrepancy, second, `ps_short9.pdf`, `1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `potential_mismatch`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] document digests equal the manifest digests
  - [x] seven stages ran for both documents
  - [x] Output processed for both
  - [x] document types are invoice and packing_slip
  - [x] comparison outcome is potential_mismatch
  - [x] IP-12:BK-R201 exists and is MISMATCH
  - [x] invoice raw 10 / packing slip raw 9
  - [x] normalized 10 versus 9
  - [x] SKU is BK-R201
  - [x] both sides carry evidence ids with a verified location
  - [x] reason code QUANTITY_DIFFERS
  - [x] the second finding HL-K330 is a MATCH (genuine result for the other item)
  - [x] advisory built from the real comparison
  - [x] advisory is non-authoritative and binds no Backend version
  - [x] report.json and report.md exist
  - [x] the source PDF and the Stage 06 evidence report are available per document
- **Evidence files:** [`evidence/S02/report.md`](evidence/S02/report.md), [`evidence/S02/report.json`](evidence/S02/report.json)

## S03 - Partial shipment (IP04)

- **Expected (written before the run):** Invoice 10 versus packing slip with ordered/shipped/backordered: REQUIRES_REVIEW (never MATCH, never silently MISMATCH).
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP04, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP04, second, `ps_partial.pdf`, `82d2106dcddac17d6974e130d80345d9d66fe5024c7e578042d379c1a8373143`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `potential_mismatch`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] compared
  - [x] category potential_mismatch
  - [x] IP-12:BK-R201 is REQUIRES_REVIEW
  - [x] human review is flagged as needed by the engine
- **Evidence files:** [`evidence/S03/report.md`](evidence/S03/report.md)

## S04 - Missing and ambiguous fields (IP06 and G09)

- **Expected (written before the run):** Missing link references -> MISSING_VALUE and insufficient_data; ambiguous dates stay AMBIGUOUS (no value invented).
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP06, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP06, second, `ps_no_link_refs.pdf`, `d26714447f1a4f0a13d94c62c83b6a7b7d1fbf877a1297b101813d9f28c6e464`
  - G09, first, `grn_ambiguous_dates.pdf`, `ba744339dc78a92d0e32827477eeb54e17c45ba337a391d355782b01e9676a73`
  - G09, second, `po_base.pdf`, `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `insufficient_data`, refusal codes [], advisory `built`
  - second_run_category: matched_within_checked_scope
- **Assertions:**
  - [x] IP-01 and IP-02 are MISSING_VALUE
  - [x] category insufficient_data
  - [x] a missing side is absent, not zero or empty text
  - [x] G09: the ambiguous dates stay AMBIGUOUS
- **Evidence files:** [`evidence/S04/report.md`](evidence/S04/report.md)

## S05 - Unsupported document pair (credit note + purchase order; purchase order + invoice)

- **Expected (written before the run):** The engine refuses: PAIR_NOT_CONFIGURED; no field is compared; no pair is invented.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - U02, first, `cn_full.pdf`, `efc65be08c49936fc9c7d39fcb2f6cfddebe058e74e5f928cf6b765bc5a44bee`
  - U02, second, `po_base.pdf`, `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52`
- **Actual:** run `completed`, outcome `COMPARISON_REFUSED`, comparison `refused`, category `None`, refusal codes ['PAIR_NOT_CONFIGURED'], advisory `built`
- **Assertions:**
  - [x] comparison refused
  - [x] refusal code PAIR_NOT_CONFIGURED
  - [x] no findings and no result category
  - [x] the outcome is COMPARISON_REFUSED, not a failure of processing
  - [x] purchase order + invoice is refused too (G12)
  - [x] a pair id that does not fit the two types is refused (PAIR_TYPES_MISMATCH)
- **Evidence files:** [`evidence/S05/report.md`](evidence/S05/report.md)

## S06 - Classifier refusal (non-trade document, score below the threshold)

- **Expected (written before the run):** Understanding refuses (no guess, no rules fallback); Output says not_processed; the comparison is refused with DOCUMENT_NOT_PROCESSED; the refusal is shown, not hidden.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - G11, first, `REFUSED_DEMO_D.pdf`, `41805a06e1d258d1530486b091aa816e79999c49b1eb463412e152bae3baa9d7`
  - G11, second, `po_base.pdf`, `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52`
- **Actual:** run `completed`, outcome `COMPARISON_REFUSED`, comparison `refused`, category `None`, refusal codes ['DOCUMENT_NOT_PROCESSED'], advisory `built`
- **Assertions:**
  - [x] the refused document is not_processed
  - [x] no document type was assigned
  - [x] score is below the (unchanged) threshold 0.26 and not calibrated
  - [x] no candidates were manufactured
  - [x] comparison refused with DOCUMENT_NOT_PROCESSED
  - [x] the other document was still processed independently
- **Evidence files:** [`evidence/S06/report.md`](evidence/S06/report.md)

## S07 - Invalid PDF inputs

- **Expected (written before the run):** Each invalid input is rejected by the EXISTING Intake rules (or the documented local bound) with a stable code; nothing downstream runs; the comparison is refused; no result is manufactured.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - text file named .pdf, first, `fake.pdf`, `bfb3f849ad263b9d7270e814b2d2ad9b1a8b39ead39b823858349e6d1a8291a2`
  - PDF header with garbage body, first, `broken.pdf`, `83ae33f58d3a65605b12a603160419d253efc055b7dd72ec972bc7fed3056deb`
  - password-protected PDF, first, `locked.pdf`, `6db122aa6fe94c387e8fd240f18b0cd104041f68061334bb0197df85b2669322`
- **Actual:** run `completed`, outcome `COMPARISON_REFUSED`, comparison `refused`, category `None`, refusal codes ['DOCUMENT_NOT_PROCESSED'], advisory `built`
- **Assertions:**
  - [x] text file named .pdf: Intake rejected it with not_a_pdf
  - [x] text file named .pdf: no later stage ran
  - [x] text file named .pdf: Output reports failed, zero candidates
  - [x] text file named .pdf: comparison refused (DOCUMENT_NOT_PROCESSED)
  - [x] text file named .pdf: the uploaded bytes were not modified
  - [x] PDF header with garbage body: Intake rejected it with corrupted_pdf
  - [x] PDF header with garbage body: no later stage ran
  - [x] PDF header with garbage body: Output reports failed, zero candidates
  - [x] PDF header with garbage body: comparison refused (DOCUMENT_NOT_PROCESSED)
  - [x] PDF header with garbage body: the uploaded bytes were not modified
  - [x] password-protected PDF: Intake rejected it with encrypted_pdf
  - [x] password-protected PDF: no later stage ran
  - [x] password-protected PDF: Output reports failed, zero candidates
  - [x] password-protected PDF: comparison refused (DOCUMENT_NOT_PROCESSED)
  - [x] password-protected PDF: the uploaded bytes were not modified
  - [x] empty file is refused at upload (EMPTY_UPLOAD)
  - [x] file over the size limit is refused at upload (UPLOAD_TOO_LARGE)
  - [x] a PDF over the local page limit is rejected as too_many_pages
- **Evidence files:** [`evidence/S07/report.md`](evidence/S07/report.md)
- **Limitations:** Structure checks are exactly the existing Intake rules (header, open, encryption, first page). Malware scanning and deep PDF sanitising are not performed; documents are only parsed in a bounded subprocess.

## S08 - Missing evidence / unavailable overlays

- **Expected (written before the run):** A missing evidence file is reported as unavailable (never fabricated); an absent value has no evidence id; the metadata that exists is still shown.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP06, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP06, second, `ps_no_link_refs.pdf`, `d26714447f1a4f0a13d94c62c83b6a7b7d1fbf877a1297b101813d9f28c6e464`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `insufficient_data`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] a value that is absent has no evidence id and no location (nothing fabricated)
  - [x] the deleted overlay is reported unavailable by the run view
  - [x] the other document's overlay is still available
  - [x] serving the missing overlay is refused (FILE_UNAVAILABLE)
  - [x] the evidence metadata (ids, page, block) is still in the comparison
- **Evidence files:** [`evidence/S08/report.md`](evidence/S08/report.md)
- **Limitations:** Evidence boxes are block-level only and are drawn by the existing Stage 06; this scenario does not test overlay rendering accuracy.

## S09 - Tampered source digest

- **Expected (written before the run):** A fixture whose bytes differ from the manifest digest is never used; a Stage 07 output edited after processing is refused by the engine; a declaration bound to other digests is invalid.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP03, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - IP03, second, `ps_short9.pdf`, `1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `potential_mismatch`, refusal codes [], advisory `built`
  - after_tamper: {'comparison_state': 'refused', 'refusal_codes': ['INPUT_INVALID']}
- **Assertions:**
  - [x] a tampered sample is refused (SAMPLE_DIGEST_MISMATCH)
  - [x] a tampered Stage 07 output is not compared
  - [x] the engine names an input problem (not a silent success)
  - [x] the declaration is bound to exactly the two SHA-256 digests of the run
- **Evidence files:** [`evidence/S09/report.md`](evidence/S09/report.md)

## S10 - Unresolved relationship

- **Expected (written before the run):** Without a declared relationship the engine refuses (RELATIONSHIP_UNRESOLVED); the documents are still processed; nothing is linked by their contents; a declaration without the synthetic attestation is refused up front.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - G13, first, `grn_base.pdf`, `b894cb9c0c777a38f798e364af6fdf34183b21eaf3ad064262f138bd89dc128a`
  - G13, second, `po_base.pdf`, `e57002c0bb31ba1d271433fd66c923319a3a980a552de577687fefabe5d5ba52`
- **Actual:** run `completed`, outcome `COMPARISON_REFUSED`, comparison `refused`, category `None`, refusal codes ['RELATIONSHIP_UNRESOLVED'], advisory `built`
- **Assertions:**
  - [x] both documents processed
  - [x] comparison refused with RELATIONSHIP_UNRESOLVED
  - [x] no findings
  - [x] a declared relationship without the attestation is refused (ATTESTATION_REQUIRED)
- **Evidence files:** [`evidence/S10/report.md`](evidence/S10/report.md)

## S11 - Different units of measure (IP05)

- **Expected (written before the run):** EA versus BOX: NOT_COMPARABLE; no conversion; category not_comparable.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - IP05, first, `inv_uom_ea.pdf`, `12adcf58be726ef7ce2be9d08e7f46dbfb7e773deb501b5923ba14bfa41cd76a`
  - IP05, second, `ps_uom_box.pdf`, `62a1031f883f92f2d5655d247abbaf89bd8e86cbdc6438dd8f5d6ab197a28ce5`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `not_comparable`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] quantity finding is NOT_COMPARABLE
  - [x] category not_comparable
  - [x] the conversion policy is 'never'
- **Evidence files:** [`evidence/S11/report.md`](evidence/S11/report.md)

## S12 - Missing or malformed comparison output

- **Expected (written before the run):** A comparison that crashes, writes garbage, writes a structurally wrong result or writes nothing is reported as an error; no advisory is built and no result is served.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - stub comparison: not JSON, both, `inv_base.pdf + ps_short9.pdf`, `a1082f697f19773d + 1c71641ddf495eac`
  - stub comparison: valid JSON, wrong structure, both, `inv_base.pdf + ps_short9.pdf`, `a1082f697f19773d + 1c71641ddf495eac`
  - stub comparison: exit code 2, both, `inv_base.pdf + ps_short9.pdf`, `a1082f697f19773d + 1c71641ddf495eac`
  - stub comparison: exit 0 but no file, both, `inv_base.pdf + ps_short9.pdf`, `a1082f697f19773d + 1c71641ddf495eac`
- **Actual:** run `None`, outcome `None`, comparison `None`, category `None`, refusal codes None, advisory `None`
  - not JSON: error
  - valid JSON, wrong structure: error
  - exit code 2: error
  - exit 0 but no file: error
- **Assertions:**
  - [x] not JSON: comparison state is error
  - [x] not JSON: outcome COMPARISON_ERROR
  - [x] not JSON: no advisory built, no comparison served
  - [x] not JSON: the documents' own processing results are still reported
  - [x] valid JSON, wrong structure: comparison state is error
  - [x] valid JSON, wrong structure: outcome COMPARISON_ERROR
  - [x] valid JSON, wrong structure: no advisory built, no comparison served
  - [x] valid JSON, wrong structure: the documents' own processing results are still reported
  - [x] exit code 2: comparison state is error
  - [x] exit code 2: outcome COMPARISON_ERROR
  - [x] exit code 2: no advisory built, no comparison served
  - [x] exit code 2: the documents' own processing results are still reported
  - [x] exit 0 but no file: comparison state is error
  - [x] exit 0 but no file: outcome COMPARISON_ERROR
  - [x] exit 0 but no file: no advisory built, no comparison served
  - [x] exit 0 but no file: the documents' own processing results are still reported
- **Limitations:** The comparison engine is replaced by stub scripts ONLY in this scenario, to prove the orchestrator's handling of a bad engine; every other scenario uses the real engine.

## S13 - Repeat processing and deterministic results

- **Expected (written before the run):** The same two PDFs and the same declaration give identical output ids, comparison id, advisory and report content digest in two independent runs.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - run 1, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - run 1, second, `ps_short9.pdf`, `1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a`
  - run 2, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - run 2, second, `ps_short9.pdf`, `1c71641ddf495eac71288153b301022bd8408bde2d0a527eddb9347ef5b1614a`
- **Actual:** run `completed`, outcome `COMPARED`, comparison `compared`, category `potential_mismatch`, refusal codes [], advisory `built`
- **Assertions:**
  - [x] the two runs have different run ids
  - [x] output ids equal
  - [x] comparison ids equal
  - [x] advisory documents are identical
  - [x] report content digests equal
  - [x] the same relationship declaration (case id) is produced
- **Evidence files:** [`evidence/S13/report.md`](evidence/S13/report.md)

## S14 - Failed processing stage

- **Expected (written before the run):** A stage failure, a worker crash and a timeout are each reported against the document; no processed result is manufactured; the comparison is not run.
- **Result:** PASS
- **Inputs** (label, role, document, SHA-256):
  - stub worker: stage error in extraction, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
  - stub worker: worker dies without a status file, first, `inv_base.pdf`, `a1082f697f19773dad9253c66536a21f47991005da7114dba7f69de6c392a78e`
- **Actual:** run `None`, outcome `None`, comparison `None`, category `None`, refusal codes None, advisory `None`
- **Assertions:**
  - [x] stage error in extraction: the document is failed at extraction
  - [x] stage error in extraction: no Output result was manufactured
  - [x] stage error in extraction: the comparison was not run
  - [x] stage error in extraction: no advisory
  - [x] worker dies without a status file: the document is failed at unknown
  - [x] worker dies without a status file: no Output result was manufactured
  - [x] worker dies without a status file: the comparison was not run
  - [x] worker dies without a status file: no advisory
  - [x] a real worker killed by the timeout is reported as failed (Timeout)
  - [x] a timed-out document has no Output and the comparison is not run
- **Limitations:** A failing worker is simulated by stub scripts (extraction failure, crash); the timeout case uses the real worker. A missing ML model is not simulated because the model folder is part of the repository.

## Fixture sweep - all bundled synthetic scenarios through the local workflow

Each case was run through the real local workflow and compared with the expectation the NLP engineer wrote in the case manifest BEFORE running the engine. **34 of 34 behaved as declared.**

| case | pair | expected category | actual category | comparison | refusal codes | as expected |
|---|---|---|---|---|---|---|
| CI01_credit_note_full | credit_note_invoice | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| CI02_credit_note_partial | credit_note_invoice | potential_mismatch | potential_mismatch | compared |  | yes |
| CI03_credit_note_exceeds_invoice | credit_note_invoice | potential_mismatch | potential_mismatch | compared |  | yes |
| CI04_credit_note_other_invoice_reference | credit_note_invoice | potential_mismatch | potential_mismatch | compared |  | yes |
| CI05_credit_note_currency_symbol_differs | credit_note_invoice | not_comparable | not_comparable | compared |  | yes |
| G01_grn_po_matched | grn_po | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| G02_grn_po_different_layouts | grn_po | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| G03_grn_ordered_quantity_differs | grn_po | potential_mismatch | potential_mismatch | compared |  | yes |
| G04_grn_partial_receipt | grn_po | potential_mismatch | potential_mismatch | compared |  | yes |
| G05_grn_over_receipt | grn_po | potential_mismatch | potential_mismatch | compared |  | yes |
| G06_grn_missing_po_reference | grn_po | insufficient_data | insufficient_data | compared |  | yes |
| G07_grn_other_po_reference | grn_po | potential_mismatch | potential_mismatch | compared |  | yes |
| G08_grn_item_not_on_po | grn_po | potential_mismatch | potential_mismatch | compared |  | yes |
| G09_grn_ambiguous_dates | grn_po | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| G10_grn_suspicious_table_row | grn_po | insufficient_data | insufficient_data | compared |  | yes |
| G11_refused_document | grn_po | - | - | refused | DOCUMENT_NOT_PROCESSED | yes |
| G12_unsupported_combination | - | - | - | refused | PAIR_NOT_CONFIGURED | yes |
| G13_unresolved_relationship | grn_po | - | - | refused | RELATIONSHIP_UNRESOLVED | yes |
| IP01_invoice_packing_same_template | invoice_packing_slip | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| IP02_invoice_packing_different_layouts | invoice_packing_slip | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| IP03_invoice_packing_quantity_discrepancy | invoice_packing_slip | potential_mismatch | potential_mismatch | compared |  | yes |
| IP03b_invoice_packing_short_shipment_no_backorder | invoice_packing_slip | potential_mismatch | potential_mismatch | compared |  | yes |
| IP04_invoice_packing_partial_shipment | invoice_packing_slip | potential_mismatch | potential_mismatch | compared |  | yes |
| IP05_invoice_packing_different_uom | invoice_packing_slip | not_comparable | not_comparable | compared |  | yes |
| IP06_invoice_packing_missing_link_references | invoice_packing_slip | insufficient_data | insufficient_data | compared |  | yes |
| IP07a_invoice_with_first_packing_slip | invoice_packing_slip | potential_mismatch | potential_mismatch | compared |  | yes |
| IP07b_invoice_with_second_packing_slip | invoice_packing_slip | potential_mismatch | potential_mismatch | compared |  | yes |
| IS01_invoice_shipping_order_matched | invoice_shipping_order | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| IS02_invoice_shipping_order_quantity | invoice_shipping_order | potential_mismatch | potential_mismatch | compared |  | yes |
| IS03_invoice_shipping_order_suspicious_row | invoice_shipping_order | insufficient_data | insufficient_data | compared |  | yes |
| PS01_packing_shipping_order_matched | packing_slip_shipping_order | matched_within_checked_scope | matched_within_checked_scope | compared |  | yes |
| PS02_packing_shipping_order_packages_and_weight | packing_slip_shipping_order | potential_mismatch | potential_mismatch | compared |  | yes |
| PS03_packing_shipping_order_partial | packing_slip_shipping_order | potential_mismatch | potential_mismatch | compared |  | yes |
| U02_unsupported_credit_note_po | - | - | - | refused | PAIR_NOT_CONFIGURED | yes |

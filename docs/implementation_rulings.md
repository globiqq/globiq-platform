# Implementation rulings

Decisions taken during implementation where the plan or spec left a choice, with the cost if wrong. Extracted from the build ledger.

- add field `exif_rotation:int=0` to PageImage — spec §8 requires boxes in uploaded frame — cost if wrong: one unused field.
- TDD skill not loaded as separate file; TDD followed per plan steps — saves context — cost if wrong: none functional.
- blur flag threshold 0.15 (sigma>=2 at 300dpi) — sigma 1.5 still reads well and a blur flag blocks not_present claims — cost if wrong: some blurred pages claim absence; measured in Task 14
- box round-trip test checks centre+containment, not corners — axis-aligned boxes of rotated regions grow by design — cost if wrong: evidence boxes on skewed pages slightly larger than text
- median filter instead of NL-means — 3.5s/page cost — cost if wrong: noisier pass B
- find_value_for_label gains label_boxes param and reading_order gains atomic_regions — a value/label distinction and table row order need page-level knowledge — cost if wrong: none, optional params
- 'between' is raised on the left label only (values are not looked for to the left of a label) — label-after-value layouts are rare — cost if wrong: a right-hand label misses a value printed before it
- '2,500' normalizes to 2500 (comma+3 digits = thousands in English docs, D1) while '2.500' stays ambiguous — plan Review Focus 4 named only the dot case — cost if wrong: a European-format number in an English doc is misnormalized (raw kept)
- tax ids split into supplier_tax_id/buyer_tax_id; generic 'Tax ID' attributed to party block above — spec §6 'attributed to party' — cost if wrong: unattributed tax id reported ambiguous
- extract_header_fields returns (candidates, label_hits_per_pass) — states need where labels were seen — cost if wrong: none
- PageCoverage gains label_value_ink — spec §7 'unreadable' needs ink evidence in the value area — cost if wrong: none
- other-party roles reported as fields 'role:<name>' and output under parties[] — spec §6 — cost if wrong: naming only
- line_item_candidates takes pass_id; Table carries per-page regions for reading order — needed by pipeline — cost if wrong: none
- candidates inside table regions are dropped from header extraction; table Total row supplies total_value/net/gross/packages/cbm (link table_total) — header labels in table headers produced garbage pairs — cost if wrong: a label-value pair printed inside a table area is missed
- tempfile.tempdir pointed at private workdir during processing — pytesseract writes temp images — cost if wrong: not thread-safe; one call at a time
- score = min word conf of value (kind tesseract_word_conf_min) — spec says engine word score; multi-word values need one number — cost if wrong: naming
- family 4 uses FreeSans (reportlab cannot embed Inter OTF) — fonts still differ across families — cost if wrong: less font variety
- truth-box test allows CER<=0.15 on crop — it tests box placement, not OCR — cost if wrong: none
- mixed_pdf built in dataset step from 2-page docs (page1 text layer + page2 raster); text_layer_mismatch covered by pipeline unit test only — keeps generator single-purpose — cost if wrong: mismatch rate not measured on dataset
- line fields matched to truth by evidence-box IoU>=0.2, not row index — one missed row would otherwise shift every later row — cost if wrong: a value read from the wrong cell at the right place counts as matched (then scored by text)
- under coverage-risk conditions (blur, stamp, crop, shadow, noise) absent fields may be not_present or not_processed — spec §7 coverage rule — cost if wrong: lenient for those states
- page transforms held in a module-level map during one process_file call — simplest way to map every output box — cost if wrong: not safe for concurrent threads (processes fine)
- TEXT_LAYER_CHECK_CONF=50 — lower than acceptance so a partly hidden overlay still counts — cost if wrong: some OCR slips flag correct text-layer values as ambiguous
- threshold kept at 80 (look-alike 90), not the spec rule's literal 'minimum silent-error rate' (that is always the highest threshold: 95 gives 0 errors but 77% recall); 80→85 avoids 1 error for 111 more held-back values — cost if wrong: team may prefer a stricter point; curve reported
- fix both, re-run test labelled 'not independent', and add fresh layout family 6 (never used for tuning) as the new held-out — cost if wrong: none; v1 kept as the honest held-out figure

# ragab_nlp — NLP / PDF workstream of Globiq's Document Agent

> **Current state: documentation, configuration, and four pipeline stages.** This folder contains this README, a machine-readable configuration set in [`config/`](config/), [`intake/intake_stage.py`](intake/intake_stage.py) (Stage 01), [`reading/reading_stage.py`](reading/reading_stage.py) (Stage 02), [`understanding/`](understanding/) (Stage 03: Phase 1 zones, labels and document type by explainable rules; the **OI-22 item-table and party-label fix**; **Phase 3 party roles**, a proposal) and [`extraction/`](extraction/) (**Stage 04 Extraction 0.1**: candidate header fields and item rows, raw values with source references, six document types, text-layer PDFs only; section 11.4). They were run on real dataset documents and evaluated against the dataset generator's labels (sections 11.3 and 11.4), not against human-reviewed answers. **Stage 05 Interpretation 0.1** ([`interpretation/`](interpretation/), section 11.6; status **Implemented — Pending Manual MVP Acceptance**) turns Extraction raw values into typed values with a separate `interpretation_status`. **Stage 06 Evidence 0.1** ([`evidence/`](evidence/), section 11.7; status **Implemented — Pending Manual MVP Acceptance**) validates the source references, binds them to the PDF's SHA-256 and gives every candidate a deterministic evidence id. There is **no Output stage, no comparison, no OCR engine, no ML classifier in the pipeline, and no contract between the pipeline stages**. Since 2026-11-24 the **document type is decided by the TF-IDF + Logistic Regression classifier** (the PRIMARY and default method of Understanding, section 11.5; code in `understanding/classification/ml/`, trained model in `understanding/classification/ml/artifacts/primary/`); the rule-based classifier is an **experimental baseline**, used only for comparison and reachable only by explicit opt-in, never as a fallback. An **OCR handoff, interface 0.1** (a starting proposal approved by the project owner on 2026-11-21, **not a final contract**) is in [`contracts/ocr_handoff/`](contracts/ocr_handoff/) with its implementation in [`ocr_integration/`](ocr_integration/): page renderer, response validator/adapter, page merger, package builder (section 4.2). It has only been tested on synthetic inputs; **no output of a real OCR engine exists**. The automated tests are the Intake, Understanding, ML and OCR handoff tests, all on synthetic inputs. Folders other than `config/`, `contracts/ocr_handoff/`, `intake/`, `reading/`, `understanding/`, `extraction/` (its `type_specific/` subfolder is empty: per-type behaviour is configuration), `ocr_integration/`, `evaluation/` (scripts and `results/`, `ocr_samples/`) and `tests/intake/`, `tests/understanding/`, `tests/ocr_handoff/`, `tests/extraction/`, `tests/fixtures/` are empty placeholders. The **general** technical contract between Ragab NLP and Asmaa OCR/CV (fields, evidence, results) remains **intentionally deferred** until real extraction and OCR outputs have been examined (section 4.1). Read section 2 before relying on anything here. **Update 2026-12-04:** Stage 07 Output 0.1 (`output/`, internal provisional schema `out-0.1`) is implemented — Pending Manual MVP Acceptance (section 11.8); Stage 06's manual acceptance is still pending and unchanged; Output is not the Backend contract and makes no comparison.

The project documentation is in Arabic with English technical terms; this README is in English so the package can be shared. Documentation paths below are relative to the project root (the folder that contains both `documentation/` and `ragab_nlp/`).

Labels used throughout (same as the project documentation): **D** decision · **G** guide · **U** UI reference · **P** proposal · **O** open.

---

## 1. Purpose and relationship to Globiq

Globiq's **Document Agent** reads trade documents, extracts fields with their evidence, prepares them for comparison, and supports human review. `ragab_nlp` is the **NLP / PDF-text** part of that agent: turning text that can be read from a PDF into fields that have a meaning, a source and a reading status, and into a form that comparison can use later.

The Document Agent is shared by two people (D): **Mohamed Ragab** (AI / NLP) and **Asmaa** (AI / OCR / CV). The Marketplace data track (Metwally, Mariam) is separate and is not part of this folder.

This folder does **not** approve, reject or certify anything. A "matched" result is not an approval; a human decision is separate (D).

## 2. Implementation status

| Status | What |
|---|---|
| **Implemented** | `README.md` and the ten configuration files + manifest in `config/` (version `0.4.0`). They passed **configuration validation** and a documentation-consistency check (section 11), which is *not* a test of extraction accuracy or pipeline readiness. Six of them are read by code: `document_types.json`, `label_vocabulary.json`, `type_anchors.json`, `party_role_rules.json` (Understanding) and `extraction_rules.json`, `field_catalog.json` (Extraction). **Understanding: OI-22 fix** (item-table regions from column headings + geometry, party headings) and **Phase 3** (party regions, issuer, roles with resolved/ambiguous/unresolved/conflicting outcomes, document references; section 11.3). **Stage 04 Extraction 0.1** (section 11.4): header fields and item rows as printed, with references, for invoice, purchase order, packing slip, shipping order, credit note and GRN. Also **Stage 01 Intake** and **Stage 02 Reading**, minimal: run by hand on real dataset documents (section 11); this is *not* extraction evaluation. Also **Stage 03 Understanding, Phase 1** (U0 gate, U1 matching view, U2 zones, U3 labels, U4 document type by rules with `unresolved` allowed), its unit tests (synthetic inputs) and a document-type evaluation script (section 11). Also the **ML document-type classifier** (`understanding/classification/ml/`): a TF-IDF + Logistic Regression model, first built as a separate experiment (section 11.1, trained and saved, compared with the rules on the same documents) and, since 2026-11-24, the **primary classifier of Understanding** (section 11.5, now moved inside Understanding): bundle loading with a loud failure when the model is missing, a confidence threshold chosen on validation data, training and evaluation scripts, and a separate rule-based baseline for comparison. The primary bundle lives in `understanding/classification/ml/artifacts/primary/`. Also the **OCR handoff, interface 0.1** (section 4.2): specification, JSON Schemas and examples, PDF page renderer, standalone response validator, adapter, page merger and the package builder, with 190 synthetic tests; a sample set of 10 synthetic page-image documents; and the separate `for_asmaa/` package. |
| **Planned** | The work in the AI Implementation Plan, tasks N01–N05 (PDF reading baseline, field interpretation, merging text and image results, comparisons, evaluation) and I01–I03 (integration). N02 (field interpretation: type, parties, items, units) is started by Extraction 0.1 for six types; normalization and everything after it have not been executed. |
| **Proposed (P)** | The folder layout below (it is not defined in the project documentation; even the folder name `ragab_nlp` was marked open), the six field-state names, Ragab as comparison coordinator (N04), the split "Asmaa owns visual reading, Ragab owns interpretation", **the party-role conventions of `party_role_rules.json`** (guide 05 section 6.2 sample table, OI-19) and **every Extraction rule in `extraction_rules.json`** (heading-to-field maps, item-column maps, coverage, 'Total TTC' filling Total value). None of these is approved. |
| **Pending / open (O)** | The technical Ragab–Asmaa contract (deliberately deferred, section 4.1), reading tool and table method (N01), Receipt subtype approval and samples, mixed-PDF workflow, weight-unit table, label maps, evaluation thresholds. Register: section 15 and `open_items` in [`config/manifest.json`](config/manifest.json). |
| **Not implemented** | The general Ragab–Asmaa technical contract for fields, evidence and results (no schema or API beyond the OCR handoff 0.1; no placeholder files), document version (the application supplies it), extraction of types other than the six above and of OCR pages, Stage 07 Output (Stage 06 Evidence, section 11.7, validates references and gives evidence ids; nothing compares documents), an application-assigned document version (Evidence uses the PDF's SHA-256 only as a content token), OCR itself (no OCR engine runs here; Asmaa chooses hers) and any test against a real OCR engine, comparison itself (Evidence only prepares ids and an index), correction tracking, any evaluation other than the document-type check, any contract or schema other than the OCR handoff 0.1, any financial reconciliation, any legal/banking/compliance approval. |

Evidence that PDF text can be read exists only as exploration (section 12): the first PDF of each dataset config was read with PyMuPDF text blocks, by two scripts that live **outside** this folder. Those results are single-sample observations, not extraction accuracy.

## 3. Ragab's responsibilities and boundaries

Assignment (D): work on PDF/text data inside the Document Agent shared with Asmaa. From the Ragab guide, the work to document and later build:

1. **Document identity** — type and how it was decided (user choice vs detection), transaction/case reference, document version; record a conflict between the chosen type and the content.
2. **Field meaning** — keep supplier/seller, buyer, shipper, consignee, manufacturer apart; consignee is not automatically buyer.
3. **Headers vs items** — header fields stay separate from item rows (invoice number ≠ order number; document total ≠ unit price; item quantity ≠ package count).
4. **Raw and interpreted values** — keep the original text next to the interpretation; an ambiguous date or a bare `$` stays ambiguous.
5. **Evidence** — document/version/page, short quote, location when available; never invented coordinates.
6. **Availability** — Extracted / Not present / Unreadable / Ambiguous / Not applicable / Not processed-Failed; a missing value is not zero.
7. **Comparison readiness** — link, party role, shipment scope, item row, unit, currency and version before any judgement.
8. **Human correction** — shown as an edit attributed to the reviewer; the original value is kept; dependent comparisons need re-checking.

Not Ragab's, and not in this folder: reading images or scanned pages (Asmaa), Marketplace data (Metwally/Mariam), application screens and review decisions (the application), final commercial approval (nobody in the AI team). Contract drafting and comparison aggregation have **no confirmed single owner** (O); Ragab coordinating the comparisons is a proposal.

## 4. Asmaa OCR/CV handoff

A PDF extension does not tell which path a page needs: a text-layer PDF is Ragab's path, a PDF of scanned page images is Asmaa's, and a mixed file needs page-level coordination with page order preserved.

| Area | Owner |
|---|---|
| OCR/CV, scanned pages, visual tables, visual evidence (locations, image-quality issues), values that need the eye | **Asmaa** |
| NLP/PDF text interpretation, field meaning and normalization, party roles, document understanding, evidence-aware interpretation | **Ragab** |
| Shared: field meanings (guide 05), document identity and references, mixed-PDF coordination, the shared conceptual extraction/output requirements (the *technical* contract is deferred, section 4.1) | **Both** |

The split of "visual fidelity" (Asmaa) vs "interpretation" (Ragab) is a proposal (P) that the team should confirm.

**What Asmaa's guide says she hands over (P):** document and page identity; text as read; reading order; table rows and their relations; evidence locations; candidate fields where the meaning is clear; image-quality problems; undecided values with alternatives. **What comes back:** a suspect value is returned to her with its location reference; if it stays undecided it goes to the human reviewer. An OCR difference is not by itself evidence of a business error.

**Under the OCR handoff 0.1 (4.2) the OCR side hands over less than the guide lists:** recognized text, line-level blocks, reading order, image-pixel positions, the engine's own confidence when it has one, and image-quality flags. Table relations, candidate fields and field-level understanding are **not** part of it: they belong to Ragab's NLP. A proposed redline of the guide is in [`contracts/ocr_handoff/GUIDE_ADDENDUM_OCR_ONLY.md`](contracts/ocr_handoff/GUIDE_ADDENDUM_OCR_ONLY.md); it is a **proposal and has not been applied** to `documentation/`.

**What is established vs. not:**

| Established (documentation) | Not established — gaps |
|---|---|
| Both paths must give the same field the same meaning; state, evidence and ambiguity are shared concepts ([`config/field_states.json`](config/field_states.json), [`config/record_requirements.json`](config/record_requirements.json)). | **No general technical contract exists, by decision** (fields, evidence, results): deferred, see 4.1 (OI-01). The one exception is the OCR page-image handoff, **interface 0.1, a starting proposal** (4.2), in `contracts/ocr_handoff/`. `record_requirements.json` records shared *conceptual* requirements, not a schema. |
| Page and item-row references must survive a handoff between paths. | OCR handoff 0.1 fixes 1-based page numbers and an opaque document id for the OCR exchange only. **No agreed evidence coordinate convention** for fields (OI-14). For the OCR response: image pixels, origin top-left (4.2); never checked against a real OCR engine. |
| Confidence, if the OCR path produces one, must state its meaning and source; the 60% in the guide is illustrative. | Handoff 0.1 makes the OCR side document its engine, the confidence meaning and any `low_confidence` rule; no universal threshold. The engine, and so the real semantics, are unknown (OI-15, OI-24). |
| Mixed PDFs must keep page order and non-text parts. | Handoff 0.1 defines the page-level merge on Ragab's side (one source per page, original order), tested only on synthetic mixed PDFs (OI-20). The dataset has **no mixed PDFs**: text-layer PDFs and scanned images are separate files (project-owner observation), so no mixed sample exists here (OI-13). Mixed files stay a documented requirement. |
| The `scans` dataset config holds page images (OCR/CV domain). | Whether `scans` rows correspond to PDFs in the typed configs is **unverified** (OI-16). A sample of 10 synthetic page-image documents was prepared from it for interface testing (4.2). |

### 4.1 Contract development strategy (deferred by decision)

By project-owner decision (D, 2026-11-20), the technical contract between Ragab NLP and Asmaa OCR/CV is **not finalized at this stage**. No general JSON/API/schema contract is defined, no placeholder files are created in `contracts/`, and no config file may be read as a transport schema. **Exception (D, 2026-11-21):** the owner approved the OCR page-image handoff as a *starting* technical proposal, interface 0.1 (4.2). It is not a final global contract and finalizes no other deferred contract; the milestones below still apply to everything else (CM2, actual OCR outputs, has not started).

It will be developed from **two sources of evidence**:

- **A. Project documentation:** the Requested Fields Guide, the Ragab and Asmaa guides, evidence requirements, field states and comparison rules, the AI Implementation Plan and related documents. This is already reflected as *shared conceptual requirements* in `config/`: what must be preserved and kept distinct, not how it is transported.
- **B. Actual results:** real extraction outputs from text-based PDFs and real OCR outputs from scanned/image-based documents. Text reading exists (Stage 02) but its output has not been compared with reference answers, no field extraction exists, and no OCR output exists.

From B the team must learn what each side can **reliably produce**, and which fields, evidence, page references, coordinates, confidence information and processing metadata **genuinely need to be exchanged**. Only then is the technical contract defined (P02/I01).

Conditions before the contract can be finalized (tracked as `contract_strategy.milestones` in the manifest; all *not started*):

1. **CM1** — implement and test the relevant reading stages for text-based PDFs and inspect the actual outputs.
2. **CM2** — obtain and inspect actual OCR/CV outputs from scanned/image documents (Asmaa).
3. **CM3** — document what each side reliably produces (fields, evidence, page references, coordinates, confidence, processing metadata).
4. **CM4** — decide which of those items must actually be exchanged.
5. **CM5** — settle the dependent open items: OI-14 (coordinates, page identity), OI-15 (confidence), OI-20 (mixed-PDF workflow and merged-result ownership), and OI-03 where relevant.
6. **CM6** — joint Ragab–Asmaa review and project-owner approval, then draft the contract.

The numbering and order of these milestones is a proposal (P); the two evidence sources and the "not before real outputs" rule are the owner's decision.

### 4.2 OCR handoff, interface 0.1 (starting proposal, implemented and tested on synthetic inputs only)

**Status:** approved by the project owner on 2026-11-21 as the starting technical handoff proposal, version 0.1. **Not** a final global contract; it does not finalize any other deferred contract. Specification: [`contracts/ocr_handoff/HANDOFF_SPEC.md`](contracts/ocr_handoff/HANDOFF_SPEC.md), with [`ocr_request.schema.json`](contracts/ocr_handoff/ocr_request.schema.json), [`ocr_response.schema.json`](contracts/ocr_handoff/ocr_response.schema.json) and two examples.

**Who does what.**

| Ragab's side (this folder) | OCR/CV side (Asmaa) |
|---|---|
| Renders PDF pages to PNG (150 dpi default, rotation applied and recorded), decides which pages need OCR (Reading `needs_ocr = yes` only; `possible` pages stay flagged for review, configurable), creates a random opaque `document_id`, validates the response, merges OCR pages with text-layer pages, converts pixels to PDF points, all NLP | Reads the page images with an engine of her choice and returns recognized text exactly as read, **line-level** blocks (`level` kept so word-level can come later), reading order, coordinates in **image pixels with a top-left origin**, the engine's own confidence only if it has one, image-quality flags, a page status (`text_found`, `no_text_found`, `failed`) and the engine name and version. Never classifies, finds fields, runs NER, interprets or normalizes, or infers table structure |

**Transport:** folders, no API. `outgoing/<document_id>/request.json` plus `pNNNN.png` (written by Ragab), `incoming/<document_id>/response.json` (written by the OCR side), `private/id_map.json` (Ragab only: opaque id to Reading document; never shared).

**Code ([`ocr_integration/`](ocr_integration/); the existing Reading, Intake and Understanding code is unchanged):**

| File | Purpose |
|---|---|
| `ocr_handoff_validator.py` | Standalone (standard library only) validator for requests and responses, also shipped to the OCR side. Rejects unknown keys (no fields/tables/type), wrong or mismatched `document_id`, missing, extra or duplicate pages, bad statuses, image size different from the request, bad boxes; warns about confidence without documented semantics, `low_confidence` without a documented rule, normalized or out-of-image boxes |
| `render_pages.py` | PDF page renderer: selects pages, renders PNG, writes `request.json` and the private id map; refuses a PDF that is not the one Reading read |
| `ocr_adapter.py` | Converts a validated OCR page into a Reading-style page (`text_source: ocr`, pixel boxes plus `bbox_points` in PDF points) and the pixel-to-point conversion, rotation included |
| `merge_pages.py` | Merges Reading and OCR: one text source per page, original page order, rejected responses change nothing, text-layer pages can never be replaced |
| `build_for_asmaa.py` | Builds and verifies the separate `for_asmaa/` folder and `for_asmaa.zip` from an allowlist |

**Provenance (owner decision, final audit).** A page read by OCR is mapped internally to Reading status `text_readable` and **always keeps `text_source: ocr`** (its blocks carry `source: ocr`; native PDF text carries `text_layer`, also per block), so OCR text can never be mistaken for native text. The marker survives merging, a JSON round trip and Understanding: `input.page_sources`, every label match and every evidence entry carry `text_source`; a plain Reading result with no field is reported as `text_layer`.

**Coordinates (owner decision, final audit).** The OCR `bbox` is in **image pixels, top-left origin**, kept value for value (integers stay integers). `bbox_points` is a **derived** Ragab-side value (PDF points, unrotated page space, from `bbox`) and never replaces it. Every merged page declares the unit and space of its boxes and of its `width`/`height` in `coordinates` (`image_pixels` for OCR pages, `pdf_points` for text-layer pages), plus the rotation applied. Understanding reads `bbox` with the same page's `width`/`height` (same unit) and never reads `bbox_points`; its repeated-block key includes the unit, so pixels are never compared with points. The **Reading rotation inconsistency is not fixed** and is recorded separately as OI-25.

**Document precedence.** `HANDOFF_SPEC.md` governs the exchange; `OCR_RESPONSIBILITY.md` summarizes it; `GUIDE_ADDENDUM_OCR_ONLY.md` is a PROPOSAL (shipped in the package, marked so) that modifies and replaces nothing; the original shared Asmaa guide in `documentation/` is **unchanged**. No document silently overrides another.

**Merged page statuses** (Understanding uses `text_readable` pages only): a page read by OCR becomes `text_readable` with `text_source: ocr` (the original Reading status is kept in `reading_before_ocr`); OCR `no_text_found` becomes `ocr_no_text_found`; OCR `failed` becomes `ocr_failed` and still needs OCR; pages not sent keep their Reading status and say why in `ocr`. OCR blocks without a box are kept in the page but typed `text_no_position`, so Understanding ignores them instead of crashing.

**Tests** ([`tests/ocr_handoff/`](tests/ocr_handoff/), 190, synthetic): valid and invalid responses, mismatched document ids, missing and duplicate pages, low-confidence blocks, failed and empty OCR pages, mixed PDFs, page order, coordinate conversion (against PyMuPDF's own matrices and on real rendered pixels for rotations 0/90/180/270), and **Understanding compatibility**: an OCR page gives the same type and zones as its text-layer twin; there are no table zones on OCR pages; thresholds work on pixel geometry; a null box would crash Understanding if it were typed `text` (characterization); failed or empty OCR pages are skipped with the right reason. Two limitations are pinned as tests: Understanding ignores OCR confidence, and repeated blocks are not recognised across text-layer and OCR pages (OI-24).

**Samples:** [`evaluation/ocr_samples/`](evaluation/ocr_samples/) builds a small set of **synthetic** page images from the dataset's `scans` config (image bytes only, random ids, metadata stripped; no label, ground truth, boxes, profile, parameters or source identifier is shared). They are interface/testing samples, **not an OCR benchmark**; the inspection and its limits are in `evaluation/ocr_samples/sample_set_report.md`. The id-to-source mapping stays in `evaluation/ocr_samples/private/` and is never packaged.

**Open points and limits:** OI-24 (no real OCR output yet; Understanding ignores confidence and flags; a header repeated across a text-layer and an OCR page is not recognised; `possible` pages not sent; synthetic tests only) and OI-25 (the existing Reading rotation inconsistency, unfixed). OI-14, OI-15 and OI-20 are partly addressed for the OCR exchange and stay open.

## 5. Directory structure (actual)

```
ragab_nlp/
├─ README.md                  this file
├─ config/                    11 files: manifest + 10 config files (section 10)
├─ contracts/
│  └─ ocr_handoff/            OCR handoff 0.1 (starting proposal): HANDOFF_SPEC.md, ocr_request/ocr_response schemas,
│                             example_request/example_response.json, GUIDE_ADDENDUM_OCR_ONLY.md (PROPOSED redline, not applied)
├─ data/                      EMPTY
├─ evaluation/
│  ├─ classification_eval.py  document-type evaluation of the RULE-BASED classifier (not part of the pipeline; unchanged)
│  ├─ evaluate_classifier.py  evaluates ONE classifier (ml | rules_baseline) through the real pipeline on a held-out split (the one classification evaluation tool; replaces compare_classifiers.py, retired 2026-11-24)
│  ├─ compare_primary_vs_baseline.py  side-by-side table; refuses runs over different documents
│  ├─ title_masked_check.py   supplementary check: both classifiers with the title block removed
│  ├─ dataset_overlap_check.py company/template overlap between train, validation and test (metadata only)
│  ├─ title_census.py         Phase 1.1: title wordings per class over ~100 distributed documents (findings only)
│  ├─ robustness_check.py     Phase 1.1: masked titles, removed anchors, wrong declared types, page 1 removed
│  ├─ supporting_weights_check.py  Phase 1.1: do supporting labels improve results? (ablation)
│  ├─ zone_review_render.py   Phase 1.1: draws zones and labels on real PDF pages for manual review
│  ├─ template_holdout.py     Phase 1.1 Track A: template-level holdout verified from metadata
│  ├─ extraction_truth.py     fetches the generator's answer keys (rendered values, boxes) into the OS temp folder; evaluation only
│  ├─ extraction_eval.py      Stage 04 evaluation per type, field, header/item, source references (section 11.4)
│  ├─ party_roles_eval.py     OI-22 / Phase 3 evaluation: item-table rows, party regions, issuer, roles (section 11.3)
│  ├─ region_review_render.py draws regions and party links on real PDF pages for manual review
│  ├─ real_pdf_eval/          Track B: protocol, manifest template, strict type-only runner, prepare_track_b.py,
│  │                          annotation_template.json, run_track_b.py (zones, labels, roles; no documents yet)
│  ├─ manual_review/          inspect_document.py (HTML/PNG overlay report of one PDF), make_synthetic_pdfs.py, run_interpretation_demo.py, run_evidence_demo.py (37 scenarios), run_six_stage_walkthrough.py (one PDF through six stages + combined report)
│  ├─ ocr_samples/            builds the synthetic sample images for the OCR side (build_ocr_samples.py); staging/ = shareable,
│  │                          private/ = id-to-source mapping and inspection (never packaged); sample_set_report.md
│  ├─ results/                comparison_*, title_masked_check, dataset_overlap_check, title_census, robustness_check,
│  │                          supporting_weights_check, template_holdout (.json/.md), manual_review_zones_labels.md,
│  │                          extraction_eval_{development,held_out,held_out_frozen_rules}, party_roles_eval(_frozen_rules)
│  │                          (.json/.md), manual_review_regions_parties.md
│  ├─ metrics/                EMPTY
│  └─ splits/                 EMPTY
├─ evidence/                  Stage 06 Evidence 0.1: evidence_stage.py (validation, ids, index, resolve, command line), evidence_render.py (HTML report, annotated PDF copies) (section 11.7)
├─ extraction/                Stage 04 Extraction 0.1 (flat folder, like understanding/)
│  ├─ extraction_stage.py     E0 wiring, states, coverage, command line (named so it does not clash with understanding/pipeline.py)
│  ├─ candidate_matcher.py    E1 printed headings paired with their values; cell shapes
│  ├─ header_fields.py        E2 header fields per type, party names from roles, currency as printed, Incoterms
│  ├─ line_items.py           E3 item rows: cells to columns without silent shifting
│  └─ type_specific/          EMPTY (per-type behaviour lives in config/extraction_rules.json)
├─ intake/                    intake_stage.py  (Stage 01, implemented)
├─ interpretation/            Stage 05 Interpretation 0.1: interpretation_stage.py, number_reader.py, date_reader.py, currency_reader.py, weight_reader.py (section 11.6)
├─ ocr_integration/           OCR handoff 0.1, Ragab's side (section 4.2)
│  ├─ ocr_handoff_validator.py standalone request/response validator (also shipped to the OCR side)
│  ├─ render_pages.py         PDF page renderer (needs_ocr pages to PNG + request.json)
│  ├─ ocr_adapter.py          validated OCR page to Reading-style page; pixel/point conversion
│  ├─ merge_pages.py          merges OCR and text-layer pages (one source per page)
│  ├─ build_for_asmaa.py      builds and verifies for_asmaa/ and for_asmaa.zip
│  └─ for_asmaa_templates/    README, responsibility statement, samples note shipped in the package
├─ output/                    Stage 07 Output 0.1: output_stage.py (assembler, checks, command line), output_summary.py (summary generated from the JSON), out-0.1.schema.json (section 11.8)
├─ reading/                   reading_stage.py (Stage 02, implemented; unchanged by the OCR handoff)
├─ review_compat/             EMPTY
├─ tests/
│  ├─ comparison_ready/       EMPTY
│  ├─ output/                 output_fixtures.py, test_output_core.py, test_output_integration_ml.py, test_output_summary.py, test_output_runners.py (138 tests; the integration file runs the active ML model)
│  ├─ evidence/               evidence_fixtures.py, test_evidence_core.py, test_evidence_render.py, test_evidence_integration_ml.py (108 tests; the integration file runs the active ML model)
│  ├─ extraction/             test_extraction.py (44 tests, synthetic inputs)
│  ├─ fixtures/               synthetic_docs.py: synthetic Reading-style documents shared by the tests (invented values)
│  ├─ interpretation/         test_interp_readers.py, test_interp_stage_contract.py, test_interp_integration_ml.py (179 tests; the integration file runs the active ML model)
│  ├─ ocr_handoff/            test_validator.py, test_render_pages.py, test_merge_pages.py, test_understanding_compat.py,
│  │                          test_provenance_coordinates.py, test_build_for_asmaa.py, ocr_test_support.py (190 tests, synthetic inputs)
│  ├─ reading/                EMPTY
│  ├─ intake/                 test_intake_rate_limit.py (16 deterministic tests, fake HTTP and clock)
│  └─ understanding/          test_understanding.py (51), test_real_pdf_runner.py (5), test_regions_oi22.py (27),
│                             test_party_roles.py (15); synthetic inputs
└─ understanding/             Stage 03: Phase 1, OI-22 fix, Phase 3 (flat folder, no sub-packages)
   ├─ pipeline.py             U0 gate + wiring + command line
   ├─ matching_view.py        U1 derived text for label matching (raw text untouched)
   ├─ zone_detector.py        U2 position-based zones
   ├─ label_matcher.py        U3 known EN/FR labels per block
   ├─ type_names.py          canonical type names and the declared-type lookup (shared by every method; classifies nothing)
   └─ classification/        document-TYPE classifiers (U4)
      ├─ ml/                 PRIMARY: TF-IDF + Logistic Regression
      │  ├─ ml_classifier.py      features, model, prediction, text extraction (migrated from the first experiment)
      │  ├─ primary_model.py      bundle load (fails loudly), threshold decision, threshold selection
      │  ├─ ml_type_resolver.py   the resolver the pipeline calls (`unresolved` below the threshold; never a rules fallback)
      │  ├─ train_primary.py      trains the primary model: train fits, validation chooses the threshold, test never read
      │  ├─ dataset_access.py     sampling, row metadata (CV groups and audit only), split-leakage audit
      │  ├─ PRIMARY_CLASSIFIER_RUNBOOK.md  the commands to train, evaluate and compare
      │  └─ artifacts/primary/ (trained bundle) and artifacts/legacy_experiment/ (archived first experiment, history only)
      └─ rule_based/         EXPERIMENTAL BASELINE (explicit opt-in only)
         ├─ type_classifier.py    rule scoring + resolver (title/label matching; unchanged)
         └─ rule_baseline.py      baseline wrapper used by load_config(type_method="rules_baseline")
   ├─ table_regions.py        U2b item tables from column headings + geometry (OI-22)
   ├─ party_roles.py          U5 party regions, issuer, roles with outcomes, document references (Phase 3)
   └─ regions.py              region of every block (item table, party, issuer, summary, section, metadata, unassigned)
```

The layout is a **proposal (P)** made in an architecture review; the documentation does not define it. Most folders exist only as a skeleton. The intended responsibility of each (built parts are marked):

| Folder | Intended responsibility |
|---|---|
| `config/` | Machine-readable configuration (exists). |
| `contracts/` | The general technical Ragab–Asmaa contract stays deferred until real extraction/OCR outputs are examined (4.1); no placeholders are created. It contains only `ocr_handoff/`, the OCR handoff 0.1 starting proposal (4.2), by owner decision of 2026-11-21. |
| `ocr_integration/` | The OCR handoff on Ragab's side: validator, page renderer, adapter, page merger, package builder (4.2). Does not modify Reading, Intake or Understanding. |
| `intake/` | Per-page inspection (text layer / image only / mixed) and routing; keeps page order and references. |
| `reading/` | Reading text-layer pages, table/row representation, and merging Asmaa's results by page (no OCR here). |
| `understanding/` | Type resolution (declared vs detected), identity, party roles. **Built:** gate, zones, labels, type by the ML classifier (primary, 2026-11-24) or, only on explicit request, by rules (experimental baseline; Phase 1 code); item-table and party regions (OI-22 fix); party roles and context (Phase 3, proposal). The ML classifier exists only as a separate experiment in `ml/` and is not wired in. |
| `understanding/classification/` | Document-TYPE classifiers inside Understanding (U4). `ml/` is the **primary** TF-IDF + Logistic Regression classifier (code, training, bundle loading, trained artifacts, the first experiment's archived artifacts); `rule_based/` is the **experimental baseline** (explicit opt-in, comparison only). Evaluation lives in `evaluation/` (section 11.5). |
| `extraction/` | Header fields and item rows, kept apart. **Built: Extraction 0.1** for six types (section 11.4). `type_specific/` stays empty: per-type rules are configuration. |
| `interpretation/` | Normalization (amounts, dates, units, currency) and field states. **Built: Interpretation 0.1** (section 11.6); reads `config/interpretation_rules.json`. |
| `evidence/` | Attaching document/version/page/quote/location to each value. **Built: Evidence 0.1** (section 11.7); reads `config/evidence_rules.json`. |
| `output/` | The per-document result and a comparison-**ready** view (no comparison logic). **Built: Output 0.1** (section 11.8, internal provisional `out-0.1`); reads `config/output_rules.json`. |
| `review_compat/` | Shape of correction tracking (original, corrected, reviewer, stale dependents). |
| `evaluation/` | Metric definitions and development vs independent split manifests. |
| `tests/` | Per-layer tests and fixtures. |
| `data/` | Sample inventory (P01) and dataset access. |

## 6. Processing flow (documented concept — not implemented)

This is the documented/proposed flow, not a description of running code. **Implemented so far (minimal): Intake** (the file-level part of step 1: fetch one document, validate it, assign an id) **and Reading** (steps 2–3 for text pages: per-page status, raw text, blocks with coordinates, best-effort tables, OCR-needed pages flagged but not read). **Understanding, Phase 1** (part of step 4: which zone each block is in, which known labels it carries, which document type the page titles point to, declared-vs-detected conflict) is also implemented, with item-table and party regions (OI-22 fix) and **party roles (Phase 3, proposal)**; identity beyond the type is not. **Step 5 Extraction is implemented as version 0.1** for six types (candidate values as printed, item rows, references for evidence). Steps 6–9 (Interpretation, Evidence linking, Output, comparison-ready view) are not implemented. The agreed order is Intake → Reading → Understanding → Extraction.

1. **Input** arrives with case reference, document reference/version and an optional declared type; the application supplies these.
2. **Page inspection** classifies each page as text, image or mixed and records the page order.
3. **Text pages** go to text reading (Ragab); **image pages** go to the OCR/CV path (Asmaa); results are merged by page. If a PDF has no useful text, its fields are *not* recorded as missing — it may need OCR.
4. **Document understanding:** type (conflicts recorded), identity, party roles.
5. **Extraction:** header fields and item rows separately; tables keep description, quantity, unit and weight/price linked.
6. **Interpretation:** raw value plus interpreted value, unit/currency kept, ambiguity recorded.
7. **Evidence linking:** page, quote, location — or an explicit "location unavailable".
8. **Output:** a per-document structured result including failed or unsupported parts.
9. **Comparison-ready view:** a representation only; linking uses references, versions, roles and scope, never document type or an order number alone.

Corrections come later from the application; dependent results are then marked as needing a re-check, and the old result is never silently overwritten.

## 7. Extraction, interpretation, evidence and output

- **Extraction** finds candidate values and their level (header/item/package/shipment). **Interpretation** gives them meaning without changing it. They are kept distinct because formatting changes are not meaning changes.
- **Raw vs interpreted:** the raw text is always kept first. Rules are in [`config/normalization_rules.json`](config/normalization_rules.json): no assumed decimal separator, no assumed currency from a symbol, no assumed unit, no unit conversion without a known relation, ambiguous dates stay ambiguous unless another date in the same document settles the order.
- **Total Weight** (D, 2026-11-20): a separate field, never Net or Gross; canonical unit **kg**; raw value and raw unit preserved; converted only when the source unit's meaning is established. A metric tonne converts ×1000 only with explicit wording, a definition in the document, or an approved source rule; **a bare `t`, `ton` or `tons` is Ambiguous and not converted**; a missing unit never defaults to kg. The accepted-unit table is not complete (open).
- **Evidence** requires document, version and page, and keeps quote and location when available. See `evidence_reference` in [`config/record_requirements.json`](config/record_requirements.json).
- **Output** must show: identity, header fields, item rows, raw and interpreted values, state, evidence, unreadable/unsupported parts. *Processed* is not *Approved*.

## 8. Document types and fields

Scope classes ([`config/document_types.json`](config/document_types.json)):

| Class | Types | Status |
|---|---|---|
| **Core (confirmed, D)** | The 12 types in the trade-documents guide (PO, PI, Invoice / Commercial Invoice, L/C, collection documents, B/L, AWB, Packing List, Certificate of Origin, inspection/conformity, health/agricultural, customs/permits) + Credit Note, Receipt, GRN, Shipping Order, Packing Slip | In scope. No dataset sample exists for many of them (OI-13). |
| **Additional candidates (P)** | Quote, Work Order | Comparison rules pending; no pair; joining the supported scope is open. |
| **Future supporting (P)** | Inventory Report, Account Statement | Context only; financial reconciliation is not a feature. |
| **Dataset-only / out of scope (P)** | Payslip, Employment Certificate | No fields are configured. |

`all` and `scans` are dataset configs, not document types.

**Invoice (D, 2026-11-20):** "Invoice", "Commercial Invoice" and the dataset label `invoice` are naming variations of **one** document type. The canonical id is **`invoice`**, display name **"Invoice (Commercial Invoice)"**, with all three labels kept as aliases in [`config/document_types.json`](config/document_types.json). Why `invoice`: the dataset config is already named `invoice`; the three approved pairs that involve it and their ids say "Invoice"; the core field is "Invoice number". Proforma Invoice stays a separate type (`proforma_invoice`). Dataset labels and pair labels are not renamed. Only the matching of alias labels in future code remains, which is an implementation detail (OI-12 is closed).

**Receipt (P, pending approval):** a *family* with possible subtypes **Payment Receipt**, **Goods Receipt** and **Unspecified Receipt**. The word "Receipt" alone does not decide. **GRN is a separate type**: a document titled GRN is always GRN, and not every Goods Receipt is a GRN. No pair or identifier is created for Goods Receipt or Payment Receipt. Recording *both* subtypes (each with its own evidence) for a document that independently proves both payment and receipt of goods is only a **proposal**: it is **not an approved final behavior** and stays pending until there are sufficient samples and project-owner approval (OI-06). The dataset has one Receipt sample (consistent with Payment Receipt) and no Goods Receipt sample outside GRN.

**Fields** ([`config/field_catalog.json`](config/field_catalog.json)):

- **The 12 core fields (D12), unchanged:** Supplier name, Buyer name, Invoice number, PO number, Total value, Currency, Incoterms, Item description, Quantity, UOM, Net Weight, Gross Weight. They are a start, not a ceiling, and not mandatory in every document: applicability is recorded per type and case.
- **Total Weight** is adjacent to them and separate (section 7).
- **Additional fields** (P/G) from the guide: per-type groups and fields seen in dataset samples (Sales Order Number, dates by role, tax ID, bank details, amount breakdown, declared value, package count, item code, per-column quantities, …) with their source label. Consignee and Destination are listed as pending definitions (U).
- **Header vs item level** is recorded for each field.

## 9. Comparison readiness and the five pairs

The five initial pairs are confirmed (D) and unchanged: **Invoice↔Packing Slip, Invoice↔Shipping Order, Packing Slip↔Shipping Order, Credit Note↔Invoice, GRN↔PO** ([`config/comparison_pairs.json`](config/comparison_pairs.json)). They are an initial evaluation focus, not an exhaustive list of types.

Result categories: *Matched within checked scope*, *Potential mismatch*, *Insufficient data*, *Not comparable*; plus the independent states *Not applicable*, *Not run*, *Failed*, which are never successful matches.

Rules kept in config: two documents in one case do not prove the link; compare the same meaning, role, item, unit, currency and version; partial shipment/receipt/credit is not an automatic error; **a missing value is not zero and two missing values are not a successful match** (the result is *Insufficient data*); no new pairs; no financial reconciliation; no automatic legal, banking or compliance approval.

This folder prepares data for comparison. **Comparison logic is not implemented**, and who aggregates comparisons is open (N04).

## 10. Configuration files

All in [`config/`](config/), JSON (UTF-8). JSON was chosen because the repository has no existing config/schema format and no dependency file: it parses with the Python standard library and any other tool. Every file carries the same `config_version` (`0.4.0`; the manifest's `version_policy` lists what changed).

| File | Purpose |
|---|---|
| `manifest.json` | Index; label legend; source documents pinned by SHA-256; decisions applied; the deferred-contract strategy and milestones; validation status; the open-items register (`OI-01…OI-26`, each with status and reason). |
| `document_types.json` | Scope classes, canonical types and aliases, Receipt family and proposed subtypes, dataset-config mapping. *Type names and aliases are read by Understanding.* |
| `field_catalog.json` | The 12 core fields, Total Weight, additional/proposed fields, party roles, per-type groups, levels. |
| `field_states.json` | The six field states and rules separating them from comparison results and human decisions. |
| `normalization_rules.json` | Total Weight → kg, amount/currency/date/unit rules. |
| `comparison_pairs.json` | The five pairs, result categories, preconditions, guards. |
| `record_requirements.json` | **Shared conceptual requirements:** information each result must preserve (identity, field instance, item row, evidence, human correction, processing outcome). **Not** a transport schema and **not** the Ragab–Asmaa contract (deferred, 4.1). |
| `label_vocabulary.json` | English/French label texts Understanding looks for, by kind: document titles, supporting headings, party headings, item-table column headings, header/summary field headings (with `section` / `refers_to` attributes) and section headings. Texts only: no field meaning, no value reading. Written from TRAIN documents (the 0.4.0 additions from a census of 347 train documents of the six extraction types, or marked as documented role names); the French list holds only wording that was seen (OI-08). *Read by code.* |
| `type_anchors.json` | Which title/supporting labels point to which type id, and the decision thresholds (`min_score`, `min_margin`). The type registry is not repeated here. *Read by code (by the experimental rule baseline only, since 2026-11-24).* |
| `party_role_rules.json` | **Proposal (P).** What each party heading names (billing party, delivery party, named supplier, ...), which headings name a role explicitly, the document-type conventions of guide 05 section 6.2 (issuer → supplier on invoices, buyer on purchase orders, shipper on shipping orders, no role on GRNs), issuer evidence and association tolerances, and what is never inferred (consignee ≠ buyer, shipper ≠ supplier, SHIP TO gives no role). *Read by code (Understanding Phase 3).* |
| `extraction_rules.json` | **Proposal (P).** Which heading feeds which `field_catalog` field per type, item-column → field map and cell shapes, Incoterms codes, the currency-as-printed rule and the per-type coverage of Extraction 0.1. Defines no new field. *Read by code (Extraction).* |

Ids are stable snake_case strings for cross-reference; they are **not** a final API, field-name or transport schema. Each definition carries a basis label so decisions, proposals and open items stay distinguishable. The manifest pins the version (and checksum) of each source guide; if a checksum no longer matches, review the config against the changed document.

## 11. Setup and tests

**Setup:** there is no dependency file or environment definition. Intake and Reading use only **PyMuPDF** (`pymupdf`) and **requests**, both already used by the exploration scripts; Understanding Phase 1 uses only the Python standard library; no new dependency was introduced. Running the unit tests needs **pytest** (9.0.3 in the authoring environment). Versions in the authoring environment (Python 3.14, PyMuPDF 1.28.2, requests 2.34.2) are an observation, not pinned requirements. Network access to `datasets-server.huggingface.co` is required for dataset documents.

**Dataset access (verified against the live API):** dataset `AyoubChLin/Company-document-dataset-v2`; splits `train`, `validation`, `test` (for every config); the PDF is in column `pdf` (a `{"src": <signed url>}` object). Access is remote through the datasets-server REST API: one request per document row, then only that one PDF is downloaded. The full dataset is never downloaded and the `datasets` library is not used, so no Hugging Face cache exists. The only local file is the accepted PDF, written to `<OS temp>/ragab_nlp_intake/<document_id>.pdf`; it is not deleted automatically. The datasets-server **rate-limits** repeated requests (HTTP 429): Intake retries with bounded exponential backoff and `Retry-After`, and reports `source_rate_limited` if the limit persists (see limitations). The evaluation scripts additionally wait and retry on their own.

**Run (from the project root):**

```
# Stage 01 alone: fetch + validate one or more dataset documents
python ragab_nlp/intake/intake_stage.py --config invoice --offset 0
python ragab_nlp/intake/intake_stage.py --config invoice,purchase_order --split validation --length 2 --out intake.json

# Stage 02 alone: on a local PDF, or on the file Intake wrote with --out
python ragab_nlp/reading/reading_stage.py --pdf pdfs_for_testing/pdf2.pdf --summary
python ragab_nlp/reading/reading_stage.py --intake-json intake.json --out reading.json

# Stage 01 -> Stage 02 together, straight from the dataset
python ragab_nlp/reading/reading_stage.py --from-dataset --config invoice --offset 0 --summary

# Stage 03 (Understanding, Phase 1): on a local PDF, on a Reading result, or Intake -> Reading -> Understanding
python ragab_nlp/understanding/pipeline.py --pdf pdfs_for_testing/pdf2.pdf --summary
python ragab_nlp/understanding/pipeline.py --reading-json reading.json --summary
python ragab_nlp/understanding/pipeline.py --from-dataset --config invoice --offset 0 --summary
python ragab_nlp/understanding/pipeline.py --from-dataset --config invoice --declared-type "Commercial Invoice" --summary

# Understanding unit tests (synthetic inputs, no network)
set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests -q -p no:cacheprovider      # 425 tests (2026-11-24): intake 16, understanding 164 (incl. the ML classifier), ocr_handoff 190, extraction 44, manual_tools 11

# Stage 04 Extraction 0.1 (runs Reading and Understanding first; section 11.4)
python ragab_nlp/extraction/extraction_stage.py --pdf pdfs_for_testing/pdf2.pdf --summary
python ragab_nlp/extraction/extraction_stage.py --from-dataset --config invoice --offset 0 --summary
python ragab_nlp/extraction/extraction_stage.py --reading-json reading.json --out extraction.json

# Extraction / Phase 3 evaluation against GENERATOR labels (needs the caches; the first command uses the network once)
python ragab_nlp/evaluation/extraction_truth.py
python ragab_nlp/evaluation/extraction_eval.py --set development        # train split: the rules were written from it
python ragab_nlp/evaluation/extraction_eval.py --set held_out           # validation + test
python ragab_nlp/evaluation/party_roles_eval.py
python ragab_nlp/evaluation/region_review_render.py --out-dir <folder for PNG files>

# OCR handoff 0.1 (section 4.2), Ragab's side
python ragab_nlp/ocr_integration/render_pages.py --pdf some_scanned.pdf --handoff-dir handoff_run          # pages with needs_ocr=yes -> PNG + request.json
python ragab_nlp/ocr_integration/ocr_handoff_validator.py --request handoff_run/outgoing/d_xxx/request.json --images-root handoff_run/outgoing --response handoff_run/incoming/d_xxx/response.json
python ragab_nlp/ocr_integration/merge_pages.py --reading-json reading.json --handoff-dir handoff_run --ocr-document-id d_xxx --out merged.json
python ragab_nlp/evaluation/ocr_samples/build_ocr_samples.py --inspect-only        # network: diversity/provenance check of the scans config; without the flag it builds staging/
python ragab_nlp/ocr_integration/build_for_asmaa.py                                # builds for_asmaa/ and for_asmaa.zip next to ragab_nlp/ and verifies them

# Document-type evaluation on dataset documents (network; rules written from train, checked on validation, then test)
python ragab_nlp/evaluation/classification_eval.py --split validation --per-type 10
python ragab_nlp/evaluation/classification_eval.py --split test --per-type 10 --shift 37   # a fresh sample of the same split
python ragab_nlp/evaluation/classification_eval.py --split test --offline                  # re-score cached documents, no network

# Primary ML classifier (section 11.5; full runbook: understanding/classification/ml/PRIMARY_CLASSIFIER_RUNBOOK.md)
python ragab_nlp/understanding/classification/ml/train_primary.py
python ragab_nlp/evaluation/evaluate_classifier.py --method ml --split test --per-type 20
python ragab_nlp/evaluation/evaluate_classifier.py --method rules_baseline --split test --per-type 20
python ragab_nlp/evaluation/compare_primary_vs_baseline.py --split test
# analysis of the archived first experiment (title removed); pass --models-dir to analyse another bundle
python ragab_nlp/evaluation/title_masked_check.py
python ragab_nlp/evaluation/dataset_overlap_check.py
```

`--summary` prints a compact per-page table; without it the full JSON is printed (stdout is pure JSON; PyMuPDF's one-time notice goes to stderr). Both scripts exit with code 1 if any document is not accepted/completed.

**What the stages do — and do not do:** Intake validates the file only (HTTP/source access, `%PDF-` header, size limit, opens without error, not encrypted, has pages), assigns a deterministic `document_id` (hash of dataset|config|split|row offset), and keeps source reference and a few identification columns. It does **not** carry the dataset's label/ground-truth columns (`document_type`, `extracted_data`, `file_content`, `rendered`, `boxes`, `words`, company/amount columns); their names are listed in the output as `dataset_columns_not_carried`. Reading gives, per page, a technical status (`text_readable`, `likely_scanned`, `image_only`, `graphics_only`, `empty`, `failed`), raw text, blocks with order and bounding boxes, and tables from `Page.find_tables`. It never cleans, interprets, classifies or runs OCR; pages that need OCR are listed under `ocr_handoff` with page number, status and a source reference.

**Understanding, Phase 1 — what it does and does not do:** it takes a Reading result and (U0) skips pages that are not `text_readable`, saying why (a scanned document is reported as `needs_ocr`, never as "fields missing"); (U1) builds a derived, case/accent/punctuation-insensitive view of each block for matching only, never replacing the raw text; (U2) labels every text block with a position-based zone (`page_marker`, `footer`, `repeated`, `table`, `above_table`, `below_table`, `body`) and flags the title region; (U3) finds known English/French labels (`config/label_vocabulary.json`) per block; (U4) scores document types from title and supporting labels (`config/type_anchors.json`) and either reports a type with its evidence (label, page, block, quoted raw text) or `unresolved` with the candidates, never forcing the nearest type. A declared type, if passed with `--declared-type`, is compared with the detected one and a conflict is recorded, not overwritten. The dataset config and file name are never used as the type. It does **not** read values, normalize, assign party roles, extract fields, use machine learning or run OCR.

**Validation — different kinds (do not mix them up):**

| Kind | Status |
|---|---|
| **Configuration validation** — JSON syntax, ids, cross-file references, canonical types and aliases, pair references, open-item ids and statuses, the 12 fields and 5 pairs preserved, README/config consistency | **Done** (ad-hoc script kept **outside** the repository; not part of this package) |
| **Documentation consistency check** — config compared with the guide text; documentation checksums | **Done** |
| **Manual stage runs** of Intake and Reading on real dataset documents and on synthetic edge cases (see the task report) | **Done** by hand with the commands above. Not an automated suite; the synthetic edge-case script is outside the repository |
| Automated unit tests | **425 tests, all passing when last run (2026-11-24; the earlier figure of 358 left out the 11 manual-tools tests, and 56 tests were added with the primary ML classifier and its architecture checks):** Intake rate limiting 16 (`tests/intake`), Understanding 98 (`tests/understanding`: Phase 1 51, Track B runner 5, OI-22 regions 27, Phase 3 party roles 15), the ML classifier module 10, the primary model and training 16, the evaluation scripts 10 and the pipeline integration and architecture checks 30 (all in `tests/understanding/`, which is now 164 tests; the former `tests/ml/` folder no longer exists), Extraction 44 (`tests/extraction`: field identity, item rows, failure handling, evidence), **OCR handoff 190** (`tests/ocr_handoff`: validator and schemas, renderer, merger and adapter incl. coordinate conversion, Understanding compatibility, provenance and coordinate-space audit, package builder). Synthetic inputs, generated PDFs and fake HTTP: they show how the code behaves, not how it performs on documents or how any OCR engine performs. None for the rest of Intake or for Reading |
| **OCR handoff integration** (section 4.2) | **Done on synthetic inputs only.** No real OCR engine output exists; the sample images are synthetic interface samples |
| **Document-type evaluation** (Understanding Phase 1; `evaluation/classification_eval.py`, answer key = dataset config name, never given to the pipeline) | **Done on this dataset; see below.** It is not extraction evaluation |
| Extraction evaluation against **generator labels** (section 11.4) | **Done** for Extraction 0.1 on 628 dataset documents of six types, development and held-out reported separately; header and item, per field, source references, ambiguity |
| Extraction evaluation against **human-reviewed** references | **Not done** — no human-reviewed set exists (OI-23); no real trade document was extracted |
| End-to-end pipeline validation | **Partly done on synthetic data only** — the seven-stage walkthrough (Intake → Output) passes its own automatic checks on demo documents (section 11.8); not validated on real documents; manual acceptance of Stages 06 and 07 is the owner's and pending |

**Document-type evaluation, in order (every number is for this dataset only):**

1. Rules written from **64 train documents** (4–5 per type, 13 types).
2. **Validation split, first run** (117 scored, 9 skipped by network errors): 0 wrong, 7 unresolved — French titles not present in train (`DEVIS`, `ÉTAT DES STOCKS`). Three French texts were added (validation-derived); validation became a development set.
3. **Test split, rules frozen** (130 scored): **110 right, 2 wrong, 18 unresolved.** The 18 unresolved were French titles never seen (`ORDRE DE FABRICATION` for all 10 work orders, `BON DE RÉCEPTION` for 8 GRNs). The **2 wrong** were GRNs labelled *receipt*, which violates rule R1: a lone word `Reçu` as one line of a table-header block had scored 0.6 as a "title", exactly `min_score`, so one weak signal decided the type. Fixes (both after seeing the test result): a title found only as a line inside a larger block now scores 0.5, below `min_score`; and the two French titles were added (test-derived). From then on the test split is no longer independent.
4. **Fresh-offset test sample, rules frozen** (`--shift 37`): **103 distinct documents, 103 right, 0 wrong, 0 unresolved.** Small types are thinly covered (employment certificate 3, inventory report 1, payslip 1), and the same templates recur, so this is weak evidence of generalization.
5. Re-scoring all cached documents after the fixes: train 64/64, validation 117/117, test 130/130 (development data, not independent).

What this shows: wording that was not written into the vocabulary comes out `unresolved` (the intended safe behaviour) rather than as a wrong type, and one real design flaw was found and fixed. What it does **not** show: performance on real, non-template documents; types with no dataset sample (PI, L/C, B/L, AWB, Packing List, Certificate of Origin: untested); documents in other languages or layouts; field extraction.

Passing configuration validation, the unit tests, the manual runs or the document-type evaluation says **nothing** about extraction accuracy, coverage on real documents, contract soundness or pipeline readiness.

### 11.1 Second approach: TF-IDF + Logistic Regression (a real trained model)

Kept **separate** from the rule-based classifier, which is unchanged. **This first experiment was migrated into Understanding on 2026-11-24:** its code is now [`understanding/classification/ml/ml_classifier.py`](understanding/classification/ml/ml_classifier.py) (reused by the primary classifier); its trainer `train.py` and comparison script `compare_classifiers.py` were retired (superseded by `train_primary.py` and `evaluation/evaluate_classifier.py`; the results below are history and were produced by them). Archived artifacts: `understanding/classification/ml/artifacts/legacy_experiment/` (not included in this repository copy) (`tfidf_vectorizer.joblib`, `logreg_model.joblib`, `training_report.json`). Comparison: `evaluation/compare_classifiers.py` (retired script, not included) → `evaluation/results/comparison_report.md` (generated; not included).

- **Input:** only the text Reading produced (the page `text` of the text-readable pages, joined). No file name, folder, dataset config, document id or label is an input feature; the label is only the training target and the answer key.
- **Training data:** a limited sample of the **train** split: 30 documents per class at evenly spaced row offsets = **390 documents, 13 classes**, none failed to download. Labels = the dataset config name (generator label; see limitations). The vectorizer and the model are fitted on these documents only. The 10 in-scope document types with no dataset sample (for example proforma invoice, L/C, B/L, Packing List) have no training data and **cannot be predicted**; the model always answers one of its 13 classes (no `unresolved`, no confidence threshold).
- **Features (chosen by 5-fold stratified cross-validation inside the training sample, vectorizer re-fitted per fold):** candidates were word 1–2-grams (letters only, digits ignored), character 2–5-grams (inside words) and both, each with C in {1, 10, 100}; lower-casing, accent stripping, sublinear TF, `min_df=2`. All C ≥ 10 reached 100% CV (C=1: 99–99.7%), so the tie-break (smaller C, simpler features) chose **word 1–2-grams, C=10**. `LogisticRegression(solver="lbfgs", class_weight="balanced", max_iter=3000, random_state=0)`, multinomial. CV is optimistic (random folds can put the same company in both parts).
- **Evaluation data:** validation split, 10 per class at evenly spaced offsets = **126 documents, all obtained** (the 9 documents that failed to download in the earlier rule-based run downloaded this time); and a secondary **fresh test sample** of 103 documents. Both approaches were scored on exactly the same documents against the same labels. Neither validation nor test was used to train or tune the ML model.

| Evaluation set | approach | evaluated | correct | wrong | unresolved | accuracy | macro P | macro R | macro F1 | weighted F1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| validation | Rule-based | 126 | 126 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| validation | TF-IDF + LogReg | 126 | 126 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| test (fresh sample) | Rule-based | 103 | 103 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |
| test (fresh sample) | TF-IDF + LogReg | 103 | 103 | 0 | 0 | 1.0 | 1.0 | 1.0 | 1.0 | 1.0 |

**How to read this honestly:** both are perfect, so these results **cannot rank** the two approaches. The rule-based vocabulary was written from train documents and later adjusted using validation and test errors, so its scores are *not* independent; the ML model never saw validation or test documents, so its scores are. The per-type tables and both confusion matrices are in the comparison report (all diagonal).

**Supporting checks** (`evaluation/results/`):

- *Splits are company-disjoint (in a 985-row metadata sample, `dataset_overlap_check.py`):* no company and no layout/theme/variant template appears in more than one split, for any type. Train has 10–17 companies per type; validation and test only 2–6. So perfect ML scores on validation are not explained by template leakage, but they rest on only a few companies per type.
- *No near-duplicates:* no evaluation document has text identical to a training document (raw or with digits masked); the median nearest-training cosine similarity is 0.51 (validation) and 0.54 (test); none reaches 0.80.
- *Title removed (`title_masked_check.py`, analysis only, 126 validation documents):* **rule-based 0/126 correct (all `unresolved`, by design: it relies on the title); TF-IDF + LogReg 126/126.** The ML model therefore uses other cues (field labels and wording). This is the one place the two approaches differ, and it applies to this template-generated dataset.
- *Labels:* in the 985 sampled rows the config name, the dataset's `document_type` column and the file-name prefix always agree. They come from the same generator, so this shows internal consistency, not human verification.

**Limits:** the dataset looks template-generated (unproven); validation/test cover few companies per type; the ML model cannot name types absent from the dataset and cannot abstain; neither approach was tested on real, non-template, scanned or other-language documents; the saved `.joblib` files only load with a compatible scikit-learn (1.9.0 here) and Python; the training sample was limited (30 per class) because of the datasets-server rate limit, not because of a data shortage.

*Status after the Phase 1.1 decisions (superseded on 2026-11-24, see 11.5: the ML classifier is now the primary classifier of Understanding and the rule-based classifier is the experimental baseline):* the ML classifier is **postponed**. It was built earlier at the owner's request, and it is **not** part of Phase 1.1, was **not** retrained, and is not wired into Understanding; the rule-based classifier remains the baseline. Its artifacts and results are kept as they were.

### 11.2 Understanding Phase 1.1: hardening (what was done and what it shows)

**Four kinds of evidence are kept apart. Only the last two can say anything about generalization, and neither can say it about real trade documents.**

| Kind | What it is | Results | What it can support |
|---|---|---|---|
| **Development results** | Documents the rules were written from or adjusted with (train dev documents; validation and test errors that led to added wording) | train 64/64; validation 126/126; fresh test 103/103 (section 11 and 11.1) | Nothing about generalization: the rules were fitted to them |
| **Frozen-rule results** | The rules were not changed while these were measured, but the documents come from all splits, so some informed earlier rule changes | Title census 1,246 documents: 1,244 right, 2 unresolved, 0 wrong. Robustness check, 1,300 documents (below) | That a given rule set behaves consistently on a large, varied sample of this dataset |
| **Template-level holdout (Track A)** | Train-split documents from companies and templates that never occur among the documents that informed the rules, verified from metadata | 129 documents obtained: **127 right, 2 unresolved, 0 wrong** (below) | Independence from the *development templates* only; **not** wording independence (title wordings are shared by all companies, and some were added after seeing validation/test errors) |
| **Real-document test (Track B)** | A small human-reviewed set of real text-based trade PDFs | **None: the set does not exist yet** (protocol and strict runner in `evaluation/real_pdf_eval/`, OI-23) | The only thing that could say anything about real documents |

**1. Intake HTTP 429**: fixed and tested (section 13, 16 tests).

**2. Language handling**: an audit of the vocabulary against the language of 748 documents found one wrongly tagged text: `transaction` (English-only in the vocabulary, but printed in 28 French receipts), which made French receipts come out "mixed". It is now language-neutral (config 0.3.1) and the language hint was made robust: "mixed" needs at least 2 labels and 25% of the other language, one label each gives "unknown". The hint now agrees with the title language on all 747 documents that have a title. 6 tests.

**3. GRN vs Receipt (rule R1)**: 10 regression test cases (English and French titles, a "Reçu"/"Received" column header, a GRN without title, both titles present). A GRN is never a receipt; a GRN with its title missing stays `unresolved`.

**4. Robustness** (`evaluation/robustness_check.py`; 1,300 distinct cached documents; frozen rules; also 15 unit-test cases for the same situations on synthetic input):

| Condition | Outcome |
|---|---|
| normal | 1,297 right, 3 unresolved |
| title blocks masked | 1,300 unresolved (none wrong) |
| the document's own type removed from the anchors | 1,300 unresolved (no neighbouring type is forced) |
| wrong declared type passed in | detected type unchanged in 1,300; conflict recorded as expected in 1,300 |
| correct declared type | 1,297 "agrees" |
| page 1 removed (213 multi-page documents) | 213 unresolved (the title is only on page 1); none wrong |

**5. Title census** (`evaluation/title_census.py`; 1,246 documents: 100 per class for 10 classes, 98 quote, 97 purchase order, and all 51 inventory reports, which is every inventory report in the dataset; spread over train/validation/test; no rule changed): every class shows **exactly two title wordings, one English and one French**, always as a whole block in the title region. Two documents were not resolved, both safely `unresolved`, both new template variants: an account statement whose title is split over two blocks (`STATEMENT OF` / `ACCOUNT`) and an invoice whose title is letter-spaced (`I n v o i c e`). The receipt title reaches 39% of the page height, close to the 40% title-region limit. Reported, not changed.

**6. Manual review of zones and labels** (`evaluation/results/manual_review_zones_labels.md`; 12 text-based documents, 14 pages, looked at on the real pages): titles, boxes, footers and standard labels were right everywhere. Problems recorded in OI-22: the detected "table" is only the header band, never the item rows; the title region also covers page 2 and later; repeated table headers on page 2 are not recognised; a split title is not matched; several label ids mix unrelated texts; party labels such as consignee, carrier and fournisseur are missing. A human review of a handful of template documents, not a measurement.

**7. Supporting labels** (`evaluation/supporting_weights_check.py`; 1,297 documents): in the normal scenario they changed **no decision** (0 of 1,297). In a synthetic transformation where the title is only one line of a larger block (score 0.5, below the decision threshold), titles + supporting labels resolved 816 documents correctly with none wrong, while titles alone resolved none. So they matter only in that one situation, and there they help. **Decision: kept**, because removal is not justified by the results; their weights were not tuned. Caveat: the transformation is synthetic.

**8. Track A, template-level holdout** (`evaluation/template_holdout.py`): from 13 classes, 129 train documents (6–10 companies per class) whose company and template never appear among the documents that informed the rules: **0 shared companies and 0 shared templates in every class**, verified from the metadata of the same rows. Frozen rules: 127 right, 2 unresolved (the same two variants as in the census), 0 wrong; 1 document not obtained (`source_unreachable`). Limits: wording independence is not established; the metadata covers a sample of the train split; the dataset looks template-generated.

**9. Track B**: protocol, manifest template and a strict runner (refuses to run on an empty or altered manifest; 5 tests with synthetic PDFs). **No real documents exist yet.**

**Not claimed:** that the classifier generalizes to real trade documents. Every dataset result above comes from a template-generated dataset (unproven inference) with two title wordings per type.

**Recommendation for Phase 3 (written in Phase 1.1, now acted on):** decide OI-22 and the party-label vocabulary first, then start Phase 3 with a small party-label list and with item/total separation decided outside the PyMuPDF `table` zone. Done in 11.3, as a proposal.

### 11.3 Understanding: OI-22 fix and Phase 3 party roles (2026-11-22)

**Baseline before any change:** 272 tests passed (intake 16, understanding 56, ml 10, ocr_handoff 190), configuration validation 326 passed, 0 failed; classification on the 1,300 cached documents 1,297 right, 3 unresolved, 0 wrong.

**OI-22 root causes (measured on the cache):** (a) `table` was only PyMuPDF `find_tables` output, which on these templates finds the shaded header band or the key/value grid: of the 1,515 tables it detected on the 1,300 cached documents, 1,042 have a single row; item rows have no ruling lines, so every row, total and note was `below_table`. (f) the vocabulary had only four party headings (`bill_to`, `ship_to`, `supplier`, `customer`); CONSIGNEE, DESTINATAIRE and TRANSPORTEUR only existed inside the supporting label `pickup_date`.

**Fix (smallest justified change, `understanding/table_regions.py`, `zone_detector.py`, `label_matcher.py`, `config/label_vocabulary.json`):**
- An item table is found from **column headings** (new kind `column_header`, written from the train census of header bands) on one horizontal band, at least 3 distinct columns including a description column; consecutive heading lines are joined when they name a column together ("Prix / unitaire"). Its body is the blocks below the header in its horizontal extent, up to the first **summary or notes heading** (new kinds `field_label` with `section`, and `section_label`), the next header, a vertical gap > 24 pt, or the footer. Body blocks are grouped into rows; an indented block without numbers under a row is that row's **detail** text, not a new item. A table at the top of the next page with the same columns continues the previous one; its repeated header is a header.
- `zone_detector.detect_zones(pages, item_tables)` puts header, rows and details in `table`; without `item_tables` it behaves exactly as before. Pages in image pixels (OCR) are not processed (thresholds are in points), so OCR pages still get no table zone (OI-24 unchanged).
- Every zone entry also gets a `region`: `item_table` (header/row/detail), `page_furniture`, `party` (label/value), `issuer`, `document_title`, `summary`, `section`, `metadata`, or `unassigned` when there is no evidence.
- Party headings added from the train census: vendor, deliver to / adresse de livraison, consignee / destinataire, carrier / transporteur, fournisseur (supplier), livrer à (ship to); shipper, manufacturer, seller, buyer as documented role names only (untested on documents).
- Regression tests reproduce both defects (they failed on the old code: item rows `below_table`, CONSIGNEE only a supporting label) and pass now (`tests/understanding/test_regions_oi22.py`, 27 tests).

**Phase 3 (`understanding/party_roles.py`, `config/party_role_rules.json`, proposal):** (1) every party heading is linked to its block (same block "Carrier\nName", block just below in the same column, or block to the right), two equally near blocks → `ambiguous`; (2) the **issuer** (header company without a heading) is chosen from evidence — a contact block next to it, a legal form, the name printed elsewhere — and needs two kinds to be `resolved`; (3) a **role** comes only from an explicit role heading (CONSIGNEE, SUPPLIER, VENDOR, ...) or from a **document-type convention** (guide 05 section 6.2 sample table). Outcomes per role: `resolved`, `ambiguous`, `unresolved`, `conflicting_evidence`. BILL TO is a billing party and becomes the buyer only through the invoice/credit-note/packing-slip convention; SHIP TO and DELIVER TO never give a role; consignee is never the buyer; a shipper is not the supplier; a manufacturer stays separate; a GRN issuer is the receiving party with no buyer role; an unresolved type gives no convention role. Every candidate keeps page, block, name line and block box. Context: billing and delivery regions, references to other documents (headings with `refers_to`: PO number, order no., original invoice). 15 tests.

**Evaluation (generator labels of a template-generated dataset; `evaluation/party_roles_eval.py`, results in `evaluation/results/party_roles_eval*.md`):**

| check | development (train, 347 docs) | held-out (validation + test, 281 docs) |
|---|---|---|
| item rows found = generator item count | 1,297 / 1,297 rows, 347 / 347 documents | 972 / 972 rows, 281 / 281 documents |
| party heading linked to the right block | 486 / 487 | 391 / 392 |
| issuer name right | 347 / 347 (37 of them `ambiguous`, right name among candidates) | frozen rules: 232 / 281 (49 `resolved` with a truncated name); after one fix: 281 / 281 |
| classification on all 1,300 cached documents | 1,297 right, 3 unresolved, 0 wrong — **unchanged**; language hint agrees with the title language on all 1,297 titled documents | |

The one fix made after seeing the held-out set: a party name wrapped before its legal form ("Meridian Components & Co." / "Ltd") now keeps the "Ltd" line; for that case the held-out set is no longer independent (the frozen-rules result is kept in `*_frozen_rules.*`). For invoice-like types the generator places issuer and BILL TO exactly as the 6.2 convention does, so these numbers check that names and regions are found, **not** that the convention is right for real documents (OI-19). A manual review of 8 real dataset documents with regions drawn on the pages is in `evaluation/results/manual_review_regions_parties.md`.

**OI-22 status:** (a), (c) for item tables and (f) are fixed with regression tests and evaluation; **closure of these parts is proposed, not decided**. (b) title region on page 2+, (d) a title split into two blocks and (e) mixed-meaning supporting label ids are still open (left unchanged so the classifier is unchanged).

### 11.3a Manual testing (2026-11-23)

Hands-on workflow for a person to run the pipeline on chosen PDFs and judge the output: [`MANUAL_TESTING_GUIDE.md`](MANUAL_TESTING_GUIDE.md) (inspection report with overlays, party-role table, synthetic scenario PDFs, Track B preparation and runner). Manual review and the synthetic Track B demo are **not** an independent evaluation; Track B has no documents yet. Three findings from the manual runs (F-1 to F-3) are listed there and were not fixed.

### 11.4 Stage 04 Extraction 0.1 (2026-11-22)

**What it does (`extraction/`, `config/extraction_rules.json`, proposal):** from a Reading result and its Understanding result it returns CANDIDATE values **exactly as printed**, never normalized: header fields (E1 heading/value pairing: "Label\nValue" blocks, header-grid cells, value to the right; E2 field per type, party names from Phase 3 roles, currency as printed, Incoterms only under its heading) and item rows (E3: cells to columns). Each value carries document id, page, block order, quote, block box (`location_precision: block`; Reading has no line boxes), zone, region, method and alternatives, for Stage 06 Evidence. Document version is `null` (the application supplies it).

**Rules that keep meanings apart:** the document's own number goes to `document_reference` and to the typed field only where the catalog has one (invoice_number, po_number on a PO, credit_note_reference, grn_reference); `Order no.` is sales_order_number, never po_number; `Total` and `Total TTC` fill total_value, never Subtotal, `Total HT`, Freight, Tax, Declared value or a unit price; Packages is package_count, never a quantity; Total weight is total_weight, never Net or Gross; ORIGINAL INVOICE is original_invoice_reference, never the credit note's own number; several tax lines are kept separately, never summed; a bare `$`, `€`, `£` is kept as printed and reported `ambiguous` (Interpretation decides); dates stay as printed; a printed dash is an empty cell, not zero; a heading without a value never takes its neighbour's value (FS7).

**Item rows without silent shifting:** cells (lines of the row's blocks, left to right; a code broken at a hyphen stays one cell) are given to columns in order only where the cell's shape fits the column; a column whose cell is the same in every possible alignment is resolved, otherwise `ambiguous` with the candidates; column start positions learned from fully resolved rows of the same table settle some missing cells; no possible alignment → the row is `unaligned` and its raw cells are kept. Wrapped descriptions are allowed only when one line per cell is impossible. Separate quantity columns (ordered/shipped/received/...) are separate fields and are not copied into `quantity`.

**States and coverage:** a field listed for the type (`type_coverage`) is `extracted`, `ambiguous`, `not_present` (all pages processed and none of its configured headings found, with that basis) or `not_processed_failed` (a page was not processed, FS3). A field not listed has no state (`not covered`). An unresolved document type gives no field claims (the heading/value pairs are listed for review); unsupported types (receipt, quote, work order, account statement, inventory report, types without samples) claim nothing.

**Evaluation (`evaluation/extraction_eval.py`; answer keys = the dataset generator's rendered values and boxes, fetched by `extraction_truth.py` into the OS temp folder, evaluation only):**

| | development (train, 346 extracted docs; rules written from it) | held-out, frozen rules (validation + test, 281 docs) | held-out after the one fix |
|---|---|---|---|
| header values right / wrong | 3,161 / 1 | 2,545 / 36 | 2,578 / 3 |
| ambiguous (right value among alternatives / not) | 22 / 0 | 1 / 0 | 1 / 0 |
| false absence / false presence | 0 / 0 | 0 / 0 | 0 / 0 |
| absence reported correctly (field not printed) | 573 | 457 | 457 |
| source reference contains the printed value | 2,087 / 2,087 | 1,689 / 1,689 | 1,722 / 1,722 |
| item rows found / key | 1,270 / 1,270 | 972 / 972 | 972 / 972 |
| rows with every checked cell right / ambiguous / unaligned | 1,215 / 55 / 0 | 949 / 19 / 4 | same |
| wrong item cells | 0 | 0 | 0 |

Per type and field (correct, wrong, ambiguous, false absence/presence, not covered, source references) and per item column: `evaluation/results/extraction_eval_development.md`, `extraction_eval_held_out.md`, `extraction_eval_held_out_frozen_rules.md`. Remaining errors: names or values wrapped over two lines for another reason than a legal form ("Competition Bike Training" / "Systems"; a credit reason in a two-heading box). Ambiguous rows: a wrapped packaging text and the description in one block (packing slips), a missing item weight that learned positions could not settle (shipping orders). Values compared 'digits only' (subtotal, tax, freight, unit price, quantities) are weaker evidence because the key is not printed in that form; item weights are not scored (the key is not the printed value). Incoterms, Net Weight and Gross Weight are never printed in the dataset: they were checked as correctly absent and tested only on synthetic input.

**Coverage by type (fields with rules and an evaluation):**

| type | header fields covered | item fields covered |
|---|---|---|
| invoice | document reference, invoice number, dates, customer id, PO number, sales order number, supplier, buyer, subtotal, freight, tax amount and rate, total value, total before/after tax, currency, payment terms, Incoterms | item code, description, quantity, UOM, unit price |
| credit note | document reference, credit note reference, dates, customer id, original invoice reference, credit reason, supplier, buyer, amounts as for invoices, currency, Incoterms | as invoice |
| purchase order | document reference, PO number (its own), dates, account no., supplier, buyer, carrier, amounts as for invoices, currency, payment terms, Incoterms | as invoice |
| packing slip | document reference, dates, customer id, PO number, sales order number, supplier, buyer, carrier, tracking number, package count, total weight, net weight, gross weight | item code, description, UOM, quantity ordered, quantity shipped (quantity: not present, separate columns) |
| shipping order | document reference, dates, sales order number, carrier, consignee, package count, total weight, net/gross weight, declared value, freight, Incoterms (no supplier/buyer: shipper ≠ supplier, consignee ≠ buyer) | item code, description, quantity, UOM |
| GRN | document reference, GRN reference, dates, PO number, supplier, carrier (no buyer: the issuer is the receiving party) | item code, description, quantity ordered/received/rejected/accepted |

Not supported: receipt (subtypes pending, OI-06), quote, work order, account statement, inventory report, payslip, employment certificate and the types without dataset samples. Limits are listed in OI-26.

### 11.5 Primary document-type classifier: TF-IDF + Logistic Regression in Understanding (2026-11-24)

**Owner instruction (2026-11-24):** the TF-IDF + Logistic Regression classifier is the PRIMARY and default document-type method of the pipeline; the rule-based classifier is a separate experimental baseline, used only for comparison and evaluation, never as a fallback.

**How the pipeline uses it.** `understanding/pipeline.py`: `load_config()` defaults to `type_method="ml"` and builds the resolver of `understanding/classification/ml/ml_type_resolver.py` from the bundle in `understanding/classification/ml/artifacts/primary/`. `understand()` hands the text of the text-readable pages to the model and puts its answer into the existing `type_resolution` (the keys Extraction and Phase 3 already read: `status`, `detected_type`, `reason`, `declared_type`, `conflict`, `candidates`, plus an `ml` block with the model version, raw prediction, probabilities, threshold and `agrees_with_declared`). Labels, zones, item tables, party roles and Extraction are unchanged.

**Rules of the integration.** (1) The model needs nothing but page text: no file name, config name, id or label. (2) If the bundle is missing, incomplete, corrupt or saved with an incompatible scikit-learn, `load_config` raises `MLClassifierUnavailable` with the training command; the command-line tools exit with code 2. Nothing else answers in its place. (3) If the top probability is below the threshold stored in `decision_policy.json`, the type is `unresolved` (Extraction then claims no field); the rule-based classifier is not asked. (4) A declared type stays as declared; the model's answer is compared with it (`agrees` / `conflict` / `not_verified`) and a disagreement is shown, also when the model is below the threshold (`ml.agrees_with_declared`). Nothing is overwritten; Extraction still follows the detected type and records the conflict, as before (OI-21(a) open). (5) The rule-based classifier (`rule_baseline.py`, `type_classifier.py`) is reachable only with `load_config(type_method="rules_baseline")` or `--type-method rules_baseline`; its scoring code is unchanged.

**Training and split strategy (`understanding/classification/ml/train_primary.py`, `understanding/classification/ml/dataset_access.py`).** The TRAIN split fits the vectorizer and the model; features and C are chosen by cross-validation inside the training sample, grouped by company when the row metadata could be read (so one company is never on both sides of a fold). The VALIDATION split is used only to choose the confidence threshold: the largest threshold that still accepts at least 95% of the validation documents the model classified correctly (a coverage-floor policy, a proposal; the full table is in the report). Validation documents that share a company with the training sample or have identical text are excluded from that choice and listed. The TEST split is never read by training. Track B and real documents are never used. The original dataset splits are kept. Training and evaluation both audit shared companies, shared templates, identical text and near-duplicates (cosine). Company, template and locale metadata are used for groups and audit only, never as features.

**Limits found while auditing the splits (not hidden):** the dataset is template-generated and the labels are the generator's labels (the template variant name carries the document type, so the labels are derived from the template); every type has only two title wordings; in the 985-row metadata sample of `dataset_overlap_check.json` validation had 8 companies and test 8 against 34 in train, and the language mix differs (train 65% English, validation 76% English, test 83% French), so a threshold chosen on validation may not transfer to test. The earlier title-masked check showed the model does not depend on the title alone. Results are SYNTHETIC DATASET RESULTS.

**Evaluation (`evaluation/evaluate_classifier.py`, `evaluation/compare_primary_vs_baseline.py`).** One script evaluates one method through the real pipeline on a held-out split and writes JSON, Markdown and a confusion CSV; the comparison refuses two runs that did not see exactly the same documents. Unresolved and no-text documents stay in the denominator and are never correct; coverage is reported separately from accuracy; classes without evaluated documents are listed with support 0 and left out of the averages. The ML model is refused on its own training split. The rule vocabulary was adjusted using validation and test errors, so the rule-based test result is not independent.

**Architecture (2026-11-24, owner requirement):** the classifier lives INSIDE Understanding: `understanding/classification/ml/` (primary) and `understanding/classification/rule_based/` (baseline); the shared type-name helpers moved to `understanding/type_names.py` so the production path imports no rule-based module. Evaluation stays in the existing top-level `evaluation/` folder (one evaluation system, not two).

**Status:** implemented and covered by 54 new synthetic tests (primary module 16, evaluation scripts 10, pipeline integration 28). The scripts were also smoke-run offline on cached data into a scratch folder (not the repository) to check that they run. The owner has since trained the primary model (bundle in `understanding/classification/ml/artifacts/primary/`, threshold 0.26) and run the test-split evaluation; its outputs are in `evaluation/results/primary_classifier/` and are described by those files, not here (commands: `understanding/classification/ml/PRIMARY_CLASSIFIER_RUNBOOK.md`). The extraction and party-role evaluation scripts were not re-run with the ML type; they now request the rule baseline explicitly so their documented numbers stay reproducible. Limits and open decisions: OI-27.

What can be checked by hand with files that exist: JSON syntax, from this folder, with the Python standard library: `python -m json.tool config/manifest.json` (repeat per file).

### 11.6 Stage 05 Interpretation 0.1 (2026-11-28) — Implemented — Pending Manual MVP Acceptance

**What it is.** A separate, deterministic stage that reads the Stage 04 Extraction JSON only (never the PDF) and adds, next to every raw value, an `interpretation_status` (`interpreted`, `ambiguous`, `not_present`, `not_applicable`, `unsupported`, `invalid`, plus the proposed `passed_through` and `not_processed`), the interpreted value, the rule id and rule version, and the unchanged source reference. Extraction states are preserved; an extracted value is never modified and an ambiguous result is never turned into a confirmed one. Owner decisions Q1–Q6 (2026-11-28) are recorded in `config/interpretation_rules.json` and in the manifest. Details: [`INTERPRETATION_IMPLEMENTATION.md`](INTERPRETATION_IMPLEMENTATION.md), [`INTERPRETATION_MANUAL_TESTING_GUIDE.md`](INTERPRETATION_MANUAL_TESTING_GUIDE.md), [`INTERPRETATION_TEST_MATRIX.md`](INTERPRETATION_TEST_MATRIX.md), [`INTERPRETATION_MVP_CLOSURE.md`](INTERPRETATION_MVP_CLOSURE.md).

**What it does not do.** No currency code from a bare symbol; no quantity × unit price or subtotal/tax/freight checks (deferred, Q5, OI-28); no unit conversion beyond kg and an explicitly worded metric tonne; no Evidence, Output or comparison. All tests use synthetic documents; no real-world accuracy is claimed.

```
python -m pytest ragab_nlp/tests/interpretation -q -p no:cacheprovider      # 179 tests (full suite: 684 passed on 2026-11-28)
python ragab_nlp/evaluation/manual_review/run_interpretation_demo.py          # 47 scenarios, real PASS/FAIL
python ragab_nlp/interpretation/interpretation_stage.py --pdf <file.pdf> --summary
```

### 11.7 Stage 06 Evidence 0.1 (2026-11-29) — Implemented — Pending Manual MVP Acceptance

**What it is.** A separate, deterministic stage (`evidence/evidence_stage.py`, `evidence/evidence_render.py`, `config/evidence_rules.json`, rules `ev-0.1.0`) that takes the **Interpretation**, **Reading** and **Extraction** results of one document (the PDF is optional) and validates every source reference: same document, page and block exist, box inside the page and equal to the Reading block box, quote found in the block, candidate consistent with the quote, reference preserved by Interpretation, table/row/column identity kept. Each candidate gets a **deterministic evidence id** bound to the document identity and the **SHA-256 of the exact PDF bytes** (`source_digest`; `evidence_source_version` = `sha256:<digest>`; `application_document_version` stays null because the application supplies it). Changed bytes fail source-identity validation and ids change; evidence never silently moves to a newer file. Statuses: `location_verified`, `location_partially_verified`, `invalid_reference`, `missing_evidence`, `not_required`, `not_available`; **value status and evidence status are separate**, and `location_verified` means location support only, never truth or approval. An id index and `resolve()` make the records referenceable by a future comparison. An HTML report and **annotated PDF copies** (block-level boxes, nothing drawn for invalid/missing references, none on rotated pages, originals never modified) are review aids, not authoritative evidence. Details: [`EVIDENCE_IMPLEMENTATION.md`](EVIDENCE_IMPLEMENTATION.md); tests: [`EVIDENCE_TEST_MATRIX.md`](EVIDENCE_TEST_MATRIX.md); manual guide (including the **one-command six-stage walkthrough**, PDF → Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence): [`EVIDENCE_MANUAL_TESTING_GUIDE.md`](EVIDENCE_MANUAL_TESTING_GUIDE.md); status and Stage 07 handoff: [`EVIDENCE_MVP_CLOSURE.md`](EVIDENCE_MVP_CLOSURE.md).

**What it does not do.** No matching or comparison of documents, no discrepancy finding, no business rule, no approval, no human review, no change to any extracted or interpreted value, no invented reference or box; no line/word/cell boxes (block-level only); ambiguous item cells have no reference (Extraction 0.1 limit) and are `missing_evidence`; scanned pages are at most partially verified (OI-14), rotated pages are partially verified and not drawn (OI-25). Stage 07 Output is not implemented. All tests use synthetic documents; the statuses, checks and id scheme are proposals (OI-30).

```
python -m pytest ragab_nlp/tests/evidence -q -p no:cacheprovider            # 108 tests (full suite: 792 passed on 2026-11-29)
python ragab_nlp/evaluation/manual_review/run_evidence_demo.py                # 37 scenarios, real PASS/FAIL
python ragab_nlp/evaluation/manual_review/run_six_stage_walkthrough.py        # one PDF, six stages, combined report
python ragab_nlp/evidence/evidence_stage.py --pdf <file.pdf> --summary
```

**Owner-reported (2026-11-29):** the owner ran the Stage 05 manual demonstration (47/47 scenarios, 529/529 checks, 684 passed). Stage 05 may be described as manually demonstrated for the graduation MVP (owner-reported); no signed approval exists. Not production readiness.

### 11.8 Stage 07 Output 0.1 (2026-12-04) — Implemented — Pending Manual MVP Acceptance

**What it is.** A pure, deterministic, **read-only assembler** (`output/output_stage.py`, `output/output_summary.py`, `output/out-0.1.schema.json`, `config/output_rules.json`, rules `out-0.1.0`) that turns the Stage 01–06 results of **one document** into **one complete canonical JSON** (internal provisional schema `out-0.1`): identity and SHA-256, classification with the uncalibrated score, pages, header fields, item tables, every candidate with raw value, interpreted value (incl. the currency object), value status, evidence id, evidence status, references and checks, not-covered/unmapped lists, attention counts, stable issue codes, its own cross-stage checks OUT-V1…V10, a deterministic `output_id` and links to the existing Stage 06 HTML report and annotated PDF. A summary is generated **from the JSON**. Processing outcomes: `processed`, `partial`, `not_processed`, `failed`, `rejected_inputs`; the six native stage statuses are kept. **`processed` is not approved.**

**What it does not do.** No comparison, matching, finding, comparison eligibility, approval or human review; no change to any value, status or reference; no second PDF renderer; no re-validation of evidence; **no Backend adapter, ingress or Backend-shaped schema** (the Backend integration gaps are recorded, not resolved: `OUTPUT_BACKEND_INTEGRATION_GAPS.md`); no OCR. `out-0.1` is **not** the Backend–AI interface and **not** the Ragab–Asmaa contract (OI-01). `packing_slip` is **not** mapped to `PACKING_LIST` (owner decision Q8). Future comparison shapes are documented separately in `OUTPUT_FUTURE_EXTENSIONS.md`.

**Documents.** `OUTPUT_IMPLEMENTATION.md`, `OUTPUT_CONTRACT.md`, `OUTPUT_MANUAL_TESTING_GUIDE.md`, `OUTPUT_TEST_MATRIX.md`, `OUTPUT_MVP_CLOSURE.md`, `OUTPUT_BACKEND_INTEGRATION_GAPS.md`, `OUTPUT_FUTURE_EXTENSIONS.md`; manifest OI-31.

```
python ragab_nlp/output/output_stage.py --pdf <file.pdf> --report-dir <dir> --out <dir>/07_output.json --summary-out <dir>/07_output_summary.md --summary
python ragab_nlp/output/output_stage.py --check <dir>/07_output.json                         # verify a finished Output file
python ragab_nlp/evaluation/manual_review/run_output_demo.py                                 # 29 scenarios, real PASS/FAIL
python ragab_nlp/evaluation/manual_review/run_seven_stage_walkthrough.py                     # one PDF, seven stages, combined report
```

**Verified by the assistant (2026-12-04; not manual acceptance, synthetic data only):** 138 Stage 07 tests; the whole project **930 passed** (792 earlier + 138); `run_output_demo.py` 29/29 scenarios; `run_seven_stage_walkthrough.py` 102/102 (demo B) and 61/61 (safe refusal). **The project owner has not run the manual guide; Stage 07 is not accepted, and Stage 06's acceptance is unchanged and still pending.** Not production readiness.

## 12. Existing exploration code (outside this folder)

Not part of `ragab_nlp`, and not tested or supported as a deliverable:

- `prepearing_for_the_project/Trying_company_data.py` — imports `pymupdf` and `requests`; queries the public Hugging Face datasets-server for the dataset `AyoubChLin/Company-document-dataset-v2`, takes the first PDF of each config and prints text blocks. It needs network access. PDF links returned by the server are signed and expire.
- `prepearing_for_the_project/pdfextraction.py` — imports `pymupdf`; reads one PDF from a **hard-coded absolute local path** and prints page-0 blocks; the path must be edited to run elsewhere.

Versions present in the authoring environment (PyMuPDF 1.28.2, requests 2.34.2) are an observation, **not** pinned requirements.

## 13. Known limitations

- Intake, Reading, Understanding, Extraction 0.1, Interpretation 0.1 and Evidence 0.1 (the last two pending manual acceptance) exist, and Output 0.1 (internal provisional, pending manual acceptance) exists; comparison does not. Reading was not evaluated against reference answers; Extraction was evaluated only against generator labels of a template-generated dataset (11.4).
- **Extraction 0.1 limits (OI-26):** Reading gives block boxes, not line boxes, so cell columns come from order, shape and learned column starts; a wrapped text sharing a block with the next column stays ambiguous; a name wrapped over two lines for another reason than a legal form keeps only its first line; currency symbols stay ambiguous; only six types are covered; Incoterms and Net/Gross Weight rules are tested only on synthetic input; values are located by their block's box.
- **Party roles (OI-19):** the conventions are the guide 6.2 sample table, a proposal; the generator places parties the same way, so the evaluation cannot show whether they hold for real documents.
- **Reading limits:** page status uses simple thresholds chosen here (fewer than 20 non-space characters with at least 50% image coverage = `likely_scanned`). Text embedded in an image on a page that also has selectable text is not detected. Text and block order is position-sorted (top-to-bottom, left-to-right), not true reading order for multi-column layouts, and page text vs blocks can differ in sequence (same characters). Tables come from PyMuPDF layout analysis and may be missed or wrongly detected. Coordinates are PyMuPDF values in points; rotation is recorded but not applied; no coordinate convention has been agreed with the OCR side (OI-14). The dataset PDFs read so far are 1–2-page template PDFs (14 of them, one per config); no long, multi-column, rotated or genuinely scanned PDF from the dataset was read, and the dataset has no mixed PDFs, so the OCR-needed page statuses were exercised only on synthetic files.
- **Label leakage risk for Understanding:** the dataset's config name, the `file_name` prefix (for example `invoice/...pdf`) and the `document_type` column all reveal the document type. Intake keeps the config and file name in the source reference for traceability, but Understanding never reads them (it reads only Reading's pages) and a classifier must not use them as input. Only the evaluation script reads the config name, as the answer key.
- **Understanding Phase 1 limits:** the vocabulary and anchors were written from 4–5 train documents per type, so unseen templates or wording are missed (they come out `unresolved`, by design). French coverage is only what was seen: the French titles for quote (`devis`), inventory report, work order and GRN were added **only after** validation/test runs showed them missing (so the first test result was 18 unresolved), and any other wording variant, or another language, will again come out `unresolved` until it is added. Types with no dataset sample (PI, L/C, B/L, AWB, Packing List, Certificate of Origin) have title names only and are **untested**. Collection documents, inspection, health and customs documents have no anchors and always come out `unresolved`. Receipt subtypes (OI-06) are not decided. Title position thresholds (title in the top 40% of a page, footer below 94%) and the score thresholds are operational values chosen here. The dataset looks template-generated (unproven), so the evaluation numbers say little about real documents; a title in an unusual place, in an image or in a scanned page would not be found. Matching is exact on whole blocks or lines (after folding): no fuzzy matching, so OCR text with typos would need separate handling later.
- **Intake and HTTP 429 (fixed in Phase 1.1, owner-approved):** the datasets-server rate-limits repeated requests. Intake now retries an HTTP 429 up to 6 times with exponential backoff (2, 4, 8, 16, 32, 60 s), honouring a numeric `Retry-After` (capped at 60 s per wait); the HTTP-date form of `Retry-After` is not parsed. Both the row request and the PDF download are covered, and 429 retries do not use up the transient-error retries. If the limit persists the document is rejected with the new failure code **`source_rate_limited`** (before the fix a 429 became `source_request_rejected`). Every other status behaves as before (404 → `dataset_config_not_found`, other 4xx → `source_request_rejected`, 5xx/network → 3 tries then `source_unreachable`). 16 deterministic tests (fake HTTP layer and clock, no network) in `tests/intake/`. Not changed: document ids, validation, the output record. A rate limit can still outlast the retries during very long runs; the evaluation scripts then wait and retry on their own.
- **Intake JSON is not self-contained:** it points to the PDF in the OS temp folder, so `--intake-json` only works while that temp file still exists. Transient source errors (5xx, non-JSON, timeouts) are retried 3 times; 4xx errors are not retried.
- The dataset sample test used the **first PDF of each config only**; `all` duplicated `account_statement`; `scans` was skipped (no PDF column). Block counts do not establish accuracy or coverage, and the observations are sample-specific, not general rules.
- The dataset PDFs appear template-generated (an unproven inference), so text-reading results on real documents may differ. Its provenance is unverified; the dataset card carries the license tag apache-2.0 (not independently verified; OI-16).
- No dataset sample exists for PI, L/C, B/L, AWB, Certificate of Origin, inspection, health or customs documents, nor for mixed PDFs (the dataset has none: text-layer PDFs and scanned images are separate files, so mixed-file handling, OI-20, cannot be examined on this dataset). English first; some samples use French labels.
- No **general** technical Ragab–Asmaa contract exists, by decision; interface assumptions beyond the OCR handoff 0.1 are deliberately not made before real extraction/OCR outputs are examined (4.1).
- **OCR handoff 0.1 limits (OI-24):** no real OCR engine output has been seen, so nothing says how it behaves with an actual engine, its confidence scale or its line grouping. Understanding does not use OCR confidence or quality flags, ignores OCR blocks without a box, gets no table zones on OCR pages, and does not recognise a header repeated across a text-layer page (points) and an OCR page (pixels): it never compares the two units. A page read by OCR is given the status `text_readable` and always keeps `text_source: ocr` (owner decision; Ragab-side only). **Reading rotation (OI-25, unresolved, not fixed):** Reading reports width/height of the displayed (rotated) page but block coordinates in unrotated space (found on synthetic 90°/270° pages), so zone ratios on rotated text-layer pages are likely computed against the wrong height. `needs_ocr = possible` pages are not sent in the first version. The 10 sample documents cover 10 of the 13 dataset types and are synthetic.
- Receipt subtype classification, and especially recording both subtypes for one document, is a proposal pending samples and project-owner approval; there is one Receipt sample (consistent with Payment Receipt) and no Goods Receipt sample outside GRN.
- The Requested Fields Guide still lists the type as "Commercial Invoice" while the pairs say "Invoice"; the config maps both to one canonical type by owner decision. The guide text was not changed.
- `packing_slip` is not equated with an international Packing List.
- Party-label-to-role observations (BILL TO, SHIP TO, FOURNISSEUR, …) are sample-specific and are *not* configured as rules.
- Evaluation thresholds in the documents (90/85/95) are experimental proposals, not acceptance criteria.

## 14. ZIP packaging considerations (no ZIP of `ragab_nlp/` has been created)

- **The separate OCR package `for_asmaa/` and `for_asmaa.zip` exist** (built by `ocr_integration/build_for_asmaa.py`, next to `ragab_nlp/`). They contain only the OCR-only responsibility statement, the handoff 0.1 specification, schemas and examples, the standalone validator, the synthetic sample images with their requests, a README and checksums. They contain **no** NLP/ML code, models, dataset files, caches, credentials, private id map, ground truth or machine-specific paths; the builder verifies this from the finished zip. It is not a ZIP of this folder.

- **Zip the `ragab_nlp/` folder itself**, not its parent: the parent path contains non-ASCII characters.
- **Empty folders:** most folders are empty; some packaging and version-control tools drop empty directories. Decide whether the skeleton should travel (placeholder files would need separate approval).
- **Documentation is outside the folder.** The config cites `documentation/...` paths relative to the project root and pins checksums. Asmaa needs at least the seven documents listed under `source_documents` in `manifest.json` (Requested Fields Guide v0.7, Comparison guide, Ragab and Asmaa guides, UI Output guide, Implementation Plan, Sources/Open Items), or the package must say they are missing.
- **ML artifacts:** `understanding/classification/ml/artifacts/**/*.joblib` are binary files (about 0.8 MB per bundle) that only load with a compatible scikit-learn and Python; `training_report.json` lists the exact training documents (type, offset, document id, text hash) so the model can be re-trained with `understanding/classification/ml/train_primary.py` (the archived first experiment was trained by the retired `train.py`). `evaluation/results/` holds the comparison outputs (`dataset_overlap_check.json` embeds a sample of dataset row metadata). Decide whether the packaged project should include them.
- **Exclude:** dataset PDFs and downloads, scratch files, editor settings, caches (including the evaluation cache in the OS temp folder). No secrets or local absolute paths are stored in the config.
- **Encoding:** all files are UTF-8 and contain Arabic text; tools used to read or repackage them must preserve UTF-8.
- Include `config_version` (`0.4.0`) in any hand-over note, say which guide version it was built from (v0.7), and state plainly that the general technical contract is deferred and that `contracts/` holds only the OCR handoff 0.1 starting proposal.
- Do not package `evaluation/ocr_samples/private/` (it maps the sample ids to dataset rows and labels).

## 15. Open items (summary)

Authoritative register: `open_items` in [`config/manifest.json`](config/manifest.json), with a reason for every status. 31 items in the manifest: **30 open, 1 closed** (the table below lists OI-01 to OI-27; OI-28 Stage 05 limits, OI-29 Stage 04 documentation discrepancies and OI-30 Stage 06 limits and proposals are in the manifest register only). An item stays open while it needs evidence, implementation, coordination or approval; writing down a proposed assumption does not close it.

| ID | Item | Status | Needs |
|---|---|---|---|
| OI-01 | Technical Ragab–Asmaa contract (intentionally deferred) | open | evidence, implementation, coordination, approval |
| OI-02 | PDF reading tool and table representation | open | implementation, approval |
| OI-03 | Owner of comparison aggregation | open | coordination, approval |
| OI-04 | Quote / Work Order joining the supported scope | open | evidence, approval |
| OI-05 | General meaning of Work Order | open | evidence |
| OI-06 | Receipt subtype classification and the proposed multi-subtype assignment | open | evidence, approval |
| OI-07 | Accepted weight units and conversion factors | open | implementation, approval |
| OI-08 | French/English label map | open | evidence, implementation |
| OI-09 | Definition of Consignee and Destination | open | evidence, approval |
| OI-10 | Per-type applicability matrix | open | evidence, approval |
| OI-11 | Dictionary for collection documents and other types lacking samples | open | evidence |
| OI-12 | Invoice / Commercial Invoice / `invoice` mapping | **closed** 2026-11-20 | — (owner decision; canonical id `invoice`) |
| OI-13 | Sample inventory and reference answers | open | evidence |
| OI-14 | Evidence coordinate convention and page identity | open | evidence, coordination |
| OI-15 | Meaning/source of OCR confidence | open | evidence, coordination |
| OI-16 | `scans` ↔ typed-PDF relation; dataset provenance and licence | open | evidence |
| OI-17 | Word/XLSX/image format support | open | approval |
| OI-18 | Review/correction permissions and retention | open | approval, coordination |
| OI-19 | Verification of party-label-to-role observations *(implemented as a proposal in Phase 3 and checked against generator labels, 2026-11-22)* | open | evidence, approval |
| OI-20 | Mixed-PDF workflow and ownership of the merged result *(added 2026-11-20; the dataset has no mixed PDFs, requirement unchanged)* | open | evidence, implementation, coordination, approval |
| OI-21 | Understanding boundaries and inputs: source of the declared type, where table column roles belong (Extraction vs Understanding), handling of pages that need OCR *(added 2026-11-21 with Understanding Phase 1)* | open | coordination, approval |
| OI-22 | Zone and label limits found in the Phase 1.1 manual review. **Fixed 2026-11-22, closure proposed:** (a) item tables, (c) repeated item-table headers, (f) party labels. **Still open:** (b) title region on every page, (d) split titles, (e) mixed-meaning label ids *(added 2026-11-21)* | open | implementation, approval |
| OI-23 | Track B: a small human-reviewed set of real text-based trade PDFs (source, reviewer, size); protocol and strict runner exist, the set is empty *(added 2026-11-21)* | open | evidence, approval, coordination |
| OI-24 | OCR handoff 0.1 limits and open points: no real OCR output, Understanding ignores confidence/flags and cross-source repeated headers, `possible` pages not sent, synthetic tests only *(added 2026-11-21)* | open | evidence, implementation, coordination, approval |
| OI-25 | Reading rotation inconsistency: width/height are the displayed (rotated) page size but boxes are in unrotated space; found in the OCR audit, **not fixed** *(added 2026-11-21)* | open | implementation, approval |
| OI-26 | Extraction 0.1 limits: block-level boxes only, wrapped values, ambiguous currency symbols, six types only, synthetic-only tests for Incoterms and Net/Gross Weight, generator labels only *(added 2026-11-22)* | open | evidence, implementation, approval |
| OI-27 | Primary ML document-type classifier (2026-11-24): not yet trained here, threshold policy is a proposal, validation/test language mix differs from train, probabilities uncalibrated, unseen types, OCR text untested, declared type vs Extraction undecided *(added 2026-11-24)* | open | evidence, approval |

## 16. Source documents

Authoritative inputs (repository versions are the source of truth): the Requested Fields Guide v0.7, the Ragab NLP guide, the Asmaa OCR/CV guide, the Comparison & Drafting guide, the UI Output guide, the AI Implementation Plan, `documentation/07_AI_Team_Guides/09_SOURCES_CHANGES_AND_OPEN_ITEMS.md`, and the Architecture Baseline, all under `documentation/`. `COMPLETE_READER.md` is a compiled copy of these and is not an independent source.

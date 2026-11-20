# Asmaa — OCR / CV Component Spec

**Project:** Globiq · Document Agent · OCR/CV workstream
**Owner:** Asmaa · **Hands off to:** Ragab (field semantics and comparison)
**Version:** 0.1 — design for review · **Date:** 2026-11-13

> **Status.** This version is a design. Nothing in it has been built or measured yet. It contains no accuracy numbers; section 11 says how they will be produced, and they are added to this file after testing. Field names are functional proposals to agree with Ragab, not a final schema or API.

---

## 1. Purpose and scope

The component reads trade documents that arrive as images or image pages inside PDFs, and returns what is on the page in a form the rest of the Document Agent can use and a reviewer can check against the source.

**It produces:** the text as read, in reading order; table rows with their cell relationships; the location of every value; candidate fields where the meaning is clear; image-quality problems; and alternative readings where a value is not settled.

**It does not do:**

| Out of scope | Who owns it |
|---|---|
| Matched / Mismatch comparison between documents | Ragab / comparison logic |
| Deciding whether a difference matters commercially | Human reviewer |
| Authenticity of stamps, signatures or issuers | Not claimed by any software component |
| XLSX and other structured files | Not an OCR input |
| UI, backend, API endpoints, authentication, database | Other workstreams |
| Whether the caller has the right to process a document | Caller, before invoking this component (SD07) |

## 2. Requirement sources

| ID | Source | Used for |
|---|---|---|
| R1 | Task brief (attachment, 12 Nov) | Phases, metrics, security list, scope boundaries |
| R2 | `03_ASMAA_OCR_CV_DOCUMENT_GUIDE.md` v0.3 | Inputs, handling rules, handoff contents, acceptance examples |
| R3 | `05_REQUESTED_FIELDS_SHARED_GUIDE.md` v0.3 | Field dictionary, document types, six field states |
| R4 | Two UI screenshots | Level of detail expected: field / value / source evidence |
| R5 | Project: SD05 Data/AI boundaries | Output shape, evaluation rules, negative tests NT-01…24 |
| R6 | Project: SD07 Security, SD08 Deployment | Untrusted-document handling, logging, resource bounds |
| R7 | Asmaa's decisions, 12–13 Nov | Language, runtime, test data, document-type tiers |

**Not seen:** the trade-documents guide PDF (versions 2 and 3) that R3 cites as its origin. This spec relies on R3's summary of it.

## 3. Decisions and assumptions

**Decided by Asmaa (R7):**

| # | Decision |
|---|---|
| D1 | Documents are English only. |
| D2 | Processing is offline and CPU-only. No document leaves the machine. |
| D3 | No real sample documents are available; testing uses generated documents, labelled as synthetic. |
| D4 | Tier 1 (built and measured): Commercial Invoice, Packing List, Bill of Lading, Purchase Order. Tier 2 (dictionary and general reading only, untested): the other 13 types in R3. |

**Assumptions (not stated in the requirements; change on request):**

| # | Assumption |
|---|---|
| A1 | Handwriting is not read. Handwritten or stamped regions are detected and flagged. |
| A2 | A PDF page with a usable text layer is read from that layer, in the same output format, and marked as such. |
| A3 | Output is one JSON document per input file. |
| A4 | The caller may supply the document type; if it does not, the component proposes one and marks how sure it is. |

## 4. Inputs

- **Formats:** PNG, JPEG, PDF. A PDF may be scanned, born-digital, or mixed; the route is chosen per page from the page content, never from the file extension (R2).
- **Optional metadata from the caller:** document type, transaction reference, revision. Passed through to the output unchanged; an uncertain type stays uncertain.
- **Limits (configurable defaults):** 25 MB per file, 50 pages per file, 40 megapixels per rendered page, 60 seconds per page. A file or page over a limit is reported as `not_processed` with the reason; it is never silently truncated.
- **Rendering:** PDF pages are rendered at 300 DPI.

## 5. Document types

| Tier | Types | What is delivered |
|---|---|---|
| 1 | Commercial Invoice, Packing List, Bill of Lading, Purchase Order | Full pipeline, candidate fields, measured results |
| 2 | Proforma Invoice, Letter of Credit, Collection documents, Air Waybill, Certificate of Origin, Inspection/Conformity, Health/Agricultural certificates, Customs declarations/permits, Credit Note, Receipt, Goods Received Note, Shipping Order, Packing Slip | Text, reading order, tables and evidence for any page; field labels from R3 loaded in the dictionary; candidate-field results reported as **untested** |

Type detection uses the document title and distinctive labels. The output records `type`, how it was determined (`given_by_caller`, `title_match`, `label_evidence`, `undetermined`) and the evidence. `Receipt` alone is not resolved to payment or goods receipt (R3).

## 6. Field dictionary (Tier 1)

**Levels:** `header` (once per document), `line` (per item row), `package`, `shipment` (totals).

**Applicability:** A = normally present, O = may appear, N = not applicable. Applicability only decides between `not_present` and `not_applicable`; a field marked O that is absent is `not_present`, never an error.

| Field | Level | CI | PL | B/L | PO | Notes from R3 |
|---|---|---|---|---|---|---|
| supplier_name | header | A | O | O | A | As printed, with legal suffix and the role label found |
| buyer_name | header | A | O | O | A | Kept separate from consignee |
| invoice_number | header | A | O | O | N | Code kept verbatim, leading zeros and dashes included |
| po_number | header | O | O | O | A | Verbatim |
| total_value | shipment | A | N | N | A | Amount with the label that defines its scope (subtotal, total, freight) |
| currency | header | A | N | O | A | Code or name as printed; an ambiguous symbol stays ambiguous |
| incoterms | header | A | O | O | A | Text as printed, with place and edition only if printed |
| item_description | line | A | A | O | A | Per row, with item code if present |
| quantity | line | A | A | O | A | Tied to its row and its unit |
| uom | line | A | A | O | A | As printed |
| net_weight | line / shipment | O | A | O | O | Value, unit and scope; never merged with gross |
| gross_weight | line / shipment | O | A | A | O | Value, unit and scope |
| unit_price | line | A | N | N | A | |
| tax_id (supplier, buyer) | header | O | N | N | O | Attributed to the party whose block it is in |
| iban, swift | header | O | N | N | O | Verbatim; never corrected or completed |
| discount | shipment | O | N | N | O | Amount and percentage kept as different things |
| payment_terms | header | O | N | N | A | Text as printed |
| hs_code | line | O | O | O | A | Verbatim |
| package_count, package_type | shipment / line | O | A | A | N | Cartons are not item quantities |
| cbm | shipment / line | N | A | O | N | Volume, not weight |
| bl_number | header | O | O | A | N | |
| carrier, vessel | header | N | N | A | N | |
| container_number, seal_number | shipment | O | O | A | N | May be several; each seal stays linked to its container |
| port_of_loading, port_of_discharge | header | O | O | A | O | |
| shipped_on_board_date | header | N | N | A | N | Not assumed equal to the issue date |
| consignee | header | O | O | A | O | Shown in the UI; role definition to confirm with Ragab |
| destination | header | O | O | O | O | Shown in the UI; reported only where a label says destination, final destination or place of delivery, with that label kept |

**Party roles.** A party is mapped to `supplier_name` only from the labels Seller, Supplier, Vendor, Exporter, and to `buyer_name` only from Buyer, Importer, Sold To, Customer. Shipper, Consignee, Notify Party, Ship To, Carrier and Manufacturer are reported under their own printed role and are not converted into supplier or buyer.

**Every table column is kept** in the table output, whether or not it is a dictionary field.

## 7. Field states

The six states from R3, with the rule that decides each. One state per field, per document.

| State | Rule |
|---|---|
| `extracted` | The value was located, its engine score is at or above the acceptance threshold, all reading passes agree, and its format is valid for the field. |
| `ambiguous` | A value was read but more than one reading is plausible: passes disagree, a look-alike character (O/0, 1/l/I, 5/S, 8/B) sits in a number or code with a low character score, a digit may be missing or doubled, the decimal or thousands separator is unclear, a date such as 03/04 has two meanings, or two candidates fit the same label. All alternatives are listed. |
| `unreadable` | The field's position is found (its label, or its table cell) and there is ink in the value area, but no reading reaches the threshold; or the area is covered (stamp, ink, tear) or cut by the page edge. |
| `not_present` | No label and no value for the field anywhere, **and** every page was processed with adequate quality over its whole area. |
| `not_applicable` | The applicability table marks the field N for this document type, the type is known, and the field was not found. If it is found anyway, it is reported as `extracted`. |
| `not_processed` | The reading could not be carried out: page missing, file rejected, time limit hit, or the field was not found and part of a page was unreadable, so absence cannot be claimed. Reason code required. |

Rules that follow from R2 and R3:

- An unreadable area never produces `not_present`.
- A number that lies between two labels is not assigned to either without layout evidence (same row, same box, or a colon/alignment link); it is reported `ambiguous` with both labels.
- No value is completed, corrected or chosen because it would make documents agree. This component never sees the other document.
- Field state is separate from comparison results and reviewer decisions.

## 8. Output

One JSON document per input file, validated against a schema. Structure:

```
document
  input            file name, SHA-256 digest, byte size, format, caller metadata
  run              component version, engine name and version, model file digest,
                   configuration digest, start time, duration
  type             proposed type, how determined, evidence
  pages[]          index, width, height, DPI, rotation applied, read route
                   (ocr | text_layer), status, quality{}, issues[]
    lines[]        text, box, words[]{text, box, engine_score}
  reading_order[]  ordered line references across pages
  tables[]         page span, header cells, rows[]{index, role, cells[]}
  fields[]         see below
  uncertainties[]  plain-language list of everything unresolved
  business_authority: "none"     external_effect: "none"
```

**Field object:**

| Key | Meaning |
|---|---|
| `name`, `level`, `row_ref` | Dictionary name, level, and the table row it belongs to (line-level fields) |
| `state` | One of the six states |
| `reasons[]` | Codes explaining the state, e.g. `passes_disagree`, `occluded_by_stamp`, `coverage_incomplete` |
| `raw_text` | Exactly what was read. Never altered. |
| `label_text` | The printed label that led to the value, if any |
| `normalized` | `{value, unit, method}` or null. Filled only when the conversion is unambiguous. |
| `alternatives[]` | Other readings, each with its own raw text and source |
| `evidence[]` | `{page, box, source: ocr\|text_layer, pass}` |
| `score` | `{engine, value, kind}` or null |

**Raw and normalized stay separate.** `raw_text` is the reading; `normalized` is an interpretation with its method named (for example `number_with_thousands_comma`). Nothing is inferred into `raw_text`.

**Evidence locations.** Boxes are given in the coordinate system of the page as uploaded, both in pixels at the stated DPI and as fractions of page width and height, so a viewer can highlight the area at any zoom. Any rotation or deskew applied internally is reversed before boxes are written.

**Score.** The value is the OCR engine's own word score (0–100 for Tesseract). It is an engine output, not a probability of being correct and not comparable between engines (R2). Values taken from a PDF text layer have no score. No combined percentage is invented. Section 11 reports what each score band meant in practice on the test set.

**Fit with SD05.** Each field carries the items SD05's draft advisory proposal lists per extracted value (field, value, unit, source reference), unresolved items go in `uncertainties[]`, and the output states that it has no business authority and causes no external effect.

## 9. Pipeline

| # | Stage | What it does |
|---|---|---|
| 1 | Intake | Checks real file type from content, limits, PDF structure. Rejects encrypted or malformed files with a reason. |
| 2 | Page routing | Per page: text layer usable → read it; otherwise render and OCR. A scanned page inside a text PDF is OCR'd. |
| 3 | Quality assessment | Measures sharpness, contrast, effective resolution, skew, orientation, content touching the page edge, and coloured ink over text. Results are stored per page and per region. |
| 4 | Preprocessing | Orientation correction (0/90/180/270), deskew, background and shadow flattening, noise reduction, upscaling of low-resolution pages. |
| 5 | Text reading | Two passes: the page as corrected for orientation only, and the fully cleaned page. Word boxes and scores from both. |
| 6 | Layout | Lines, blocks, reading order, label–value links (same line after a colon, cell below a label, aligned column). |
| 7 | Tables | Ruled tables from detected lines; borderless tables from column alignment under a header row. Rows, cells, multi-page continuation. |
| 8 | Type | Proposes the document type (section 5). |
| 9 | Candidate fields | Dictionary labels + position rules + format checks → value, evidence, alternatives. |
| 10 | State and output | Applies section 7, normalizes where unambiguous, validates and writes the JSON. |

**Details that matter:**

- **Two passes instead of one.** Cleaning can help or hurt a given word. Agreement between passes supports a value; disagreement makes it `ambiguous` and both readings are listed.
- **Text-layer cross-check.** A PDF's text layer can differ from what is visibly printed. For every candidate field taken from a text layer, the same area of the rendered page is OCR'd; a mismatch makes the field `ambiguous` with both readings.
- **Tables.** A header row repeated on a later page is recognized and not counted as an item. Subtotal and total rows are tagged, not counted as items. A description that wraps onto a second line with no values in the other columns is joined to its row. Two rows with the same description remain two rows.
- **Covered areas.** Coloured or dense non-text ink over a value area (a stamp) marks that area as occluded; fields there become `unreadable`, or `ambiguous` if part of the value is still legible.
- **Format checks do not correct.** A container number that fails its check digit, or an IBAN that fails its checksum, is reported as read with the reason `format_check_failed` and state `ambiguous`. It is never repaired.
- **Partial failure.** A failed page does not discard the others. Fields found on good pages keep their evidence; the rest carry their reason.

## 10. Technology selection

**Constraints:** English, printed text, offline, CPU-only, every value traceable to a location, no invented values, no training documents.

| Option | Decision | Reason |
|---|---|---|
| Cloud OCR (Google, Azure, AWS) | Excluded | Breaks D2. SD05 lists the external AI/OCR processor as not connected, with no rights, region or retention approved. |
| Vision-language models (PaddleOCR-VL, GPT-class, Qwen-VL) | Rejected | They generate text and can output plausible values that are not on the page; no native word boxes or scores; slow on CPU. |
| Trained extraction models (LayoutLM family, Donut) | Rejected | Need labelled training documents; none exist (D3). |
| EasyOCR, docTR, Surya | Not selected | Require PyTorch; no advantage identified for clean English print that justifies it. Not installed, so not measured. |
| PP-OCRv5 (detection + recognition, ONNX) | Candidate challenger | Expected to cope better with blurred or photographed pages. Not runnable in the build environment, so unmeasured. |
| **Tesseract 5 (LSTM) + rule-based extraction** | **Selected baseline** | Word boxes, word scores and character alternatives map directly onto the evidence and ambiguity rules. Runs offline on CPU. It is the baseline SD05 asks to test first ("OCR + template extraction"). |

**Engine interface.** All reading goes through one interface: page image in; words with text, box and score out. Tesseract is the implementation delivered. Adding PP-OCRv5 later means writing one adapter and re-running the same evaluation; the choice between engines is then made on measured results.

**Change from the earlier proposal:** a PP-OCRv5 adapter is *not* delivered in this version. Its model files cannot be downloaded or run in the build environment, and untested code would be a liability. The interface and the evaluation harness are ready for it.

**Extraction is rule-based.** Labels, layout and format rules, no learned extractor and no language model. A page cannot instruct this component to do anything; its text is only ever compared against labels and patterns.

**Libraries (all already installed, no downloads):**

| Purpose | Library |
|---|---|
| OCR | Tesseract 5.3.4 via pytesseract 0.3.13, English model |
| Image processing | OpenCV 5.0, NumPy, Pillow, scikit-image |
| PDF rendering | pypdfium2 |
| PDF text layer | pdfplumber |
| Output schema | pydantic 2 |
| Tests | pytest |

Edit distance for CER/WER is implemented inside the evaluation code and unit-tested, because no metrics package is installed.

## 11. Evaluation plan

**Data.** Generated documents (D3), built for this evaluation:

- Tier 1 types, at least 5 layout families per type (different arrangement, label wording, table style, fonts), at least 15 base documents per type.
- Each base document rendered in 9 conditions: clean, blurred, low resolution, skewed, rotated 90°/180°, noise with JPEG compression, shadow and low contrast, stamp over a field, cropped edge. At least 540 page images in total.
- Seeded cases from R2 and SD05: stamp over Gross Weight; 1000 that may read as 100; O/0 in codes; unclear decimal separator; a number between two labels; a field that is truly absent on a clear page; a table continuing over two pages; repeated item descriptions; net and gross weight both present; a mixed PDF (text page + scanned page); text that addresses an AI with instructions; encrypted, malformed and oversized files.

**Labels.** Ground truth (text, field values, states, boxes, table rows) is written by the generator from the values it draws, before any OCR runs. It is exact by construction and independent of the system under test (NT-14). It is **not** manually verified real-world truth.

**Splits.** By layout family, not by page: 3 families per type for development (rules and thresholds), 2 held out for the reported test results (NT-13). All conditions of one base document stay in the same split.

**Metrics:**

| Metric | Definition |
|---|---|
| CER, WER | Edit distance ÷ reference length, on page text, reported overall and per condition |
| Field accuracy | Share of fields whose `raw_text` equals the truth (whitespace collapsed only); a second figure for `normalized` |
| Precision / Recall / F1 | Per field: correct `extracted` values vs all `extracted` (precision) and vs all present values (recall) |
| **Silent-error rate** | Share of `extracted` fields whose value is wrong. The main safety figure. |
| State accuracy | 6×6 confusion matrix of expected vs reported state |
| Abstention | Share of present fields reported `ambiguous` or `unreadable`, split into justified and unnecessary |
| Table rows | Row detection precision/recall; cell accuracy; share of line items with description, quantity and unit correctly linked |
| Evidence | Share of reported boxes overlapping the true location (IoU ≥ 0.5) |
| Score meaning | Observed word accuracy per engine-score band |
| Cost | Seconds per page (median, 95th percentile) and peak memory on the build machine |
| Consistency | Same input twice gives identical output |

**Acceptance threshold.** Chosen on the development split only: the lowest engine score at which the silent-error rate reaches its minimum. The full trade-off curve (silent errors vs abstention) is reported so the team can choose differently.

**Reporting rules (SD05).** Results are broken down by document type, condition and field, not only as totals. Failures and abstentions are listed. No numeric target is set here: targets belong to the product owner and reviewers, before a release decision. No figure will be reported as 100% unless it was measured as such on a stated number of cases.

**Later, with real documents.** The same evaluation command accepts any folder of documents with label files in the documented format, so the 20–30 real labelled documents this project needs, or a sample of the public `Company-document-dataset-v2` named in the Discovery document, can be measured without code changes.

## 12. Security and privacy

| Risk (SD07 reference) | Measure in this component |
|---|---|
| Malicious or malformed upload (SC-04) | File type decided from content, not name. Allow-list of three formats. Encrypted PDFs rejected. PDF JavaScript, attachments and links are never executed or followed; pages are only rendered to pixels. |
| Resource exhaustion (SC-10) | Limits on bytes, pages, pixels and time per page (section 4). Image dimensions checked before decoding. |
| Instructions embedded in a document (TH-05, NT-07) | No language model and no tool calls. Document text is data matched against labels and patterns, and is returned as text. A test document containing instructions verifies this. |
| Text layer differing from the visible page | Cross-check in section 9. |
| Document text in logs (TH-16, DU-08) | Logs hold codes, counts, timings and the file digest only. No extracted text, file names or field values. Verified by a test that scans log output. |
| Leftover files | Working files live in a private temporary directory (owner-only permissions) that is removed when processing ends, including after an error. Verified by a test. |
| Data leaving the machine (D2) | The component makes no network connections. Verified by a test that blocks sockets during a run. |
| Stored results | The component writes only the output file the caller asked for. Storing, sharing and retention of that output are the caller's responsibility. The output necessarily contains the document's text, including bank and tax identifiers if printed. |
| Provenance (SD05 Evidence Passport) | Output records the input's SHA-256 digest and the engine, model and configuration versions, so a reading can be tied to an exact file and run. |
| Rights to process | Not decided here. The caller checks before invoking (SD07, DU-03). |

**External services:** none are used. If the team later evaluates a cloud OCR or a hosted model, the provider's retention, region and training-use terms must be approved first (SD05 EXT-08), and this section must be revised.

## 13. Known limitations

- **Synthetic test data.** Results will be better than on real scans and photos. They show the pipeline behaves correctly under controlled damage, not how it performs on Globiq's future documents.
- **Engine model.** The installed English model is Tesseract's small "fast" variant; the more accurate "best" variant could not be downloaded. Results on a machine with the "best" model may differ and must be re-measured.
- **Few fonts in the build environment,** so generated documents are less varied than real ones.
- **Handwriting, signatures and stamp text are not read.**
- **Arabic and other languages are not supported** (D1). Arabic text on a page will be misread or dropped, and is not detected as a quality problem in this version.
- **Tier 2 types are untested.**
- **Rule-based extraction depends on labels.** A document with unusual wording for a label yields `not_present` or `not_processed` for that field; the raw text and tables are still delivered.
- **Photographs with perspective distortion** (a page shot at an angle) are outside the preprocessing in this version and are flagged by quality assessment.
- **PP-OCRv5 is unmeasured.**

## 14. Deliverables and structure

A Python package, runnable from the command line. No server, no endpoints.

| Unit | Responsibility |
|---|---|
| `intake` | File validation and limits |
| `render` | PDF pages and images to arrays; text-layer reading |
| `quality` | Page and region quality measures |
| `preprocess` | Orientation, deskew, cleaning, upscaling; coordinate mapping back to the original |
| `engines` | Engine interface; Tesseract implementation |
| `layout` | Lines, reading order, label–value links |
| `tables` | Table detection, rows, cells, multi-page joining |
| `doctype` | Type proposal |
| `dictionary` | Field definitions, labels, applicability, format rules (data, not code) |
| `extract` | Candidate values with evidence and alternatives |
| `states` | The six-state decision |
| `normalize` | Numbers, units, dates, currency |
| `schema` | Output model and validation |
| `pipeline`, `cli` | Orchestration; `extract` and `evaluate` commands |
| `safety` | Temporary files, logging rules |
| `evaluation` | Document generator, damage conditions, metrics, report |

Each unit has its own tests. Tests are written before the code they test.

**Delivered with the code:** this spec updated with measured results; the generated dataset with its labels; the evaluation report; run and test instructions.

## 15. Open points for the team

| # | Question | For |
|---|---|---|
| Q1 | Field and key names in the output: keep these, or align to a schema Ragab defines? | Ragab |
| Q2 | `consignee` and `destination`: exact meaning and which labels count (R3 marks both as needing clarification). | Ragab |
| Q3 | A field not found on a partly unreadable page is reported `not_processed` with `coverage_incomplete`. Is that the right state, or should it be `unreadable`? | Ragab |
| Q4 | Who sets acceptance targets for the silent-error rate and abstention, and when? | Product owner |
| Q5 | Real or public sample documents for a credible evaluation, and labels for them. | Asmaa / team |
| Q6 | Is Arabic expected later (customs forms, ACID)? It would need a different engine choice and a new evaluation. | Team |

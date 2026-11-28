# Asmaa — OCR / CV Component Spec

| | |
|---|---|
| Version | 1.0 (OCR only, handoff interface 0.1; v0.8: table-cell line splitting, sharpened passes on blurry pages, review decisions for critical values; v0.9: field context and line arithmetic in review; v1.0: real-document evaluation workflow, no OCR or review change — `docs/CHANGES_v1.0.md`) |
| Date | 2026-11-26 |
| Owner | Asmaa (OCR/CV) |
| Interface partner | Ragab (NLP / integration) |
| Supersedes | v0.6 (tag `v0.6-field-validation`); v0.2 field extraction kept under tag `v0.2-fields` |
| Status | Ready for Ragab's review |

## 1. Purpose and scope

This component reads the text on page images and returns it in the format Ragab's integration expects
(`ocr_response/0.1`). For every requested page it returns:

- the text exactly as the engine read it, as line blocks;
- the reading order;
- each line's box in the pixels of the image Ragab sent (origin top-left);
- the engine's own confidence, or `null`;
- image-quality flags for the page and for each line;
- the page status (`text_found`, `no_text_found`, or `failed` with a code and message);
- the engine name and version, what its confidence means, and the rule used for `low_confidence`.

**Out of scope, by the owner's decision for handoff 0.1** (`handoff_spec/docs/OCR_RESPONSIBILITY.md`): document type,
fields, NER, normalization of dates/amounts/units, table structure, translation, spelling correction, deciding what
is business-relevant, and changing the page images. Text inside a table comes back as ordinary lines. Rendering PDFs to
images is Ragab's side: the OCR side receives PNG pages at 150 DPI.

Also out of scope (from the task brief): frontend, backend, API, authentication and database.

## 2. Requirement sources

| Source | What it fixes |
|---|---|
| Task brief (attached to the first request) | AI-based OCR component only; requirements, technology choice, pipeline, testing, documentation; CER/WER/field accuracy/P-R-F1 reporting; security rules (untrusted input, no stored copies, clean temp files, no document text in logs, never follow instructions inside a document, explain cloud privacy); never claim 100% accuracy; do not assume missing requirements |
| `handoff_spec/docs/HANDOFF_SPEC.md` (Ragab, interface 0.1) | Folder transport, request and response schemas, coordinates, confidence rules, quality flags, page statuses, validation |
| `handoff_spec/docs/OCR_RESPONSIBILITY.md` | The OCR-only boundary |
| `handoff_spec/docs/GUIDE_ADDENDUM_OCR_ONLY.md` | Proposed redline of the shared OCR/CV guide (proposal only; does not change the guide) |
| `handoff_spec/ocr_handoff_validator.py` | The acceptance check: every response must be VALID |
| User decisions | Offline, CPU only; no real labelled samples (synthetic evaluation); documents may be English or French (from Ragab's package) |

"Field accuracy" from the brief cannot mean field extraction here, because fields are extracted on Ragab's side. The OCR
equivalent reported instead is critical-value transcription: whether every printed identifier, amount, quantity, date and
currency value was copied exactly, with precision, recall and F1. Also reported: text accuracy (CER, WER, exact lines), text
coverage, box detection precision/recall/F1, and the confusion matrix of the `low_confidence` flag and of each page quality
flag (section 8).

## 3. Decisions and assumptions

| # | Decision or assumption | Basis |
|---|---|---|
| D1 | Offline, CPU only; no network connection at any time | User decision; brief (privacy) |
| D2 | Default languages English + French when the request gives no language hint | Ragab's samples may be English or French; measured cost on English: +0.03 points CER |
| D3 | No real ground truth: accuracy is measured on generated documents whose printed text is known exactly | User decision; Ragab's samples carry no truth |
| D4 | One line per block (`level: "line"`) | Handoff 0.1 asks for line blocks |
| D5 | Confidence = Tesseract's word confidence (0–100); a line's value is its lowest word confidence | Handoff section 7: keep the engine's own meaning, no rescaling |
| D6 | Reading order = visual rows, top to bottom, left to right within a row; no columns or tables inferred | Handoff section 9 forbids inferring table structure |
| D7 | `unreadable_region` is set at page level only; not used on blocks | A region nobody could read has no line block to carry the flag (open point Q3) |

## 4. Interface

Defined by `HANDOFF_SPEC.md`; this section only states what this component puts in the fields Ragab left to the OCR side.

**Input:** `outgoing/<document_id>/request.json` plus the PNG pages it names. Checks before reading a page:
the request passes Ragab's validator; image paths are relative and stay inside the images folder; the file is a real PNG
(by content, not name); its size equals the size in the request; it is under 25 MB and 40 megapixels.

**Output:** `incoming/<document_id>/response.json`, written only after it passes the same validator. No extra keys. Every
requested page appears exactly once.

**`engine`:**

| Key | Value |
|---|---|
| `name` / `version` | `tesseract` / `5.3.4` |
| `confidence_semantics` | "Tesseract 5.3.4 LSTM word confidence, 0-100 (higher = more certain; not a calibrated probability). A line's value is the lowest word confidence among its words." `null` if no block has a confidence. |
| `low_confidence_rule` | "Set on a line when the lowest Tesseract LSTM word confidence in the line is below 80 (0-100 scale), or when a second Tesseract pass over a cleaned copy of the page reads different text at the same place, or when the line's text has a shape that OCR errors produce: a grouped number followed by a space and two digits (41.144 31), a number grouped in the other number convention than the rest of the page uses (1.380 on a page that writes 1,234.56), or a long ungrouped number in a row of two or more numbers on a page that groups thousands. The text itself is never changed. Threshold and checks chosen on synthetic development documents; not universal." `null` if no block is flagged. Details: `docs/LOW_CONFIDENCE.md`. |

**Page status:** `text_found` when at least one line was read; `no_text_found` when the engine read nothing (decided by
running OCR, never from pixel counts alone, because faint sparse text looks blank to a pixel count); `failed` with one of:

| Code | When |
|---|---|
| `image_unreadable` | File missing or PNG cannot be decoded |
| `unsupported_image` | Not a PNG, over the byte or pixel limit, or size differs from the request |
| `timeout` | OCR did not finish within 60 s for the page |
| `engine_error` | Any other processing error (only the error class name is reported) |

A failure on one page never affects the other pages.

**Quality flags and how each is decided:**

| Flag | Level | Rule |
|---|---|---|
| `rotated` | page | The page had to be turned 90/180/270° to read upright. Tesseract OSD proposes a turn, and the turn is kept only if the page then reads more than 1.2× as many confident characters. When OSD answers "upright" with confidence below 1.0, the upside-down reading is also tried and kept if it gives more than 2× as many confident characters. |
| `skewed` | page | Text lines tilted more than the deskew threshold (projection-profile estimate), or deskew was applied. |
| `blurry` | page | Median width of letter edges, measured on the page resampled to 150 DPI, is 4.5 px or more (sharp print: 2–3 px). |
| `low_contrast` | page | Spread between dark and light page tones below the contrast limit. |
| `cropped_edge` | page | At least two text-sized ink runs touch the same image edge. |
| `occluded` | page, block | A coloured mark (stamp-like region) lies over text, confirmed when at least 30% of the words under it read below 80, or dark strokes run through the colour. A block overlapping a confirmed region also gets the flag. |
| `unreadable_region` | page | Text-sized dark ink that no word from either pass covers (ruling lines and solid dark fills removed first). |
| `low_confidence` | block | The rule in `engine.low_confidence_rule`. Low-confidence lines are always returned, never dropped. |

Flags describe the picture, never what a text means.

## 5. Pipeline

1. **Validate** the request with Ragab's validator. Reject the whole request if it is invalid.
2. **Check each page file** (section 4). A bad page becomes a `failed` page; the rest continue.
3. **Assess image quality** on the page as delivered: edge width (blur), contrast, skew, edge cuts, coloured marks.
4. **Prepare** an internal copy (the delivered image is never changed):
   - if the photo shows the whole sheet on a plain darker background, straighten it to a rectangle (perspective
     correction). This only runs when all four corners are visible and nothing outside the sheet looks like print, so
     no part of the document can be cut away;
   - turn it upright (section 4, `rotated`);
   - deskew;
   - enlarge to about 300 DPI (×2 for 150 DPI pages).
5. **Two OCR passes** with Tesseract (LSTM, page segmentation mode 11, sparse text):
   - pass A reads the prepared image;
   - pass B reads a cleaned copy, with dark print areas (coloured header bars, table header bands) inverted so light
     text on them becomes dark on light, the background flattened, and ruling lines removed.

   The pass that reads more confident characters (B must beat A by 10%) supplies the text; the other is used only to
   detect disagreement for `low_confidence`.
6. **Group words into lines.** A word joins the row whose median centre is nearest, within half a line height. Lines
   split at large horizontal gaps.
7. **Order lines** in visual rows (D6).
8. **Map boxes back** to the delivered image through the exact inverse of every step in 4 (perspective, rotation,
   deskew, enlargement), clipped to the image.
9. **Set flags and status**, build the response, check it with the validator, then write it.

All work happens in a private temporary folder that is deleted afterwards (section 9).

## 6. Technology selection

**Constraints:** offline, CPU only, printed English or French, word boxes and an engine confidence needed, no training
data, nothing that can invent text.

| Option | Decision | Reason |
|---|---|---|
| Cloud OCR (Google Vision, Azure Document Intelligence, AWS Textract) | Excluded | Pages would leave the machine (D1). See section 9 for the privacy implications. |
| Vision-language models (GPT-class, Qwen-VL, PaddleOCR-VL) | Rejected | They generate text and can produce plausible words that are not on the page; no native word boxes or engine confidence; slow on CPU. |
| EasyOCR, docTR, Surya | Not selected | Need PyTorch and model downloads; not installed here, so not measured. |
| PP-OCRv5 (ONNX) | Candidate challenger | Likely better on blurred and photographed pages; models cannot be downloaded in this environment, so unmeasured. The engine interface (`engines/base.py`) takes a second engine without other changes. |
| **Tesseract 5.3.4, LSTM "fast" models** | **Selected** | Offline on CPU; word boxes and word confidence map directly onto the handoff; many languages installed (eng, fra, deu, spa, ita, nld, por, tur, pol, rus, ara, chi_sim/tra, jpn, kor, …). |

The more accurate `tessdata_best` models can be dropped into the tessdata folder. If you switch, re-run the evaluation,
because the 80 threshold was set on the fast models.

**Libraries:**

| Purpose | Library | Used by |
|---|---|---|
| OCR | Tesseract 5.3.4, pytesseract 0.3.13 | component |
| Image processing | OpenCV 5.0, NumPy 2.5, Pillow 12.3 | component |
| Handoff validation | Ragab's `ocr_handoff_validator.py` (vendored unchanged, standard library only) | component |
| Test-document generation and rendering | reportlab 5.0, pypdfium2 5.13 | evaluation only |
| Tests | pytest | development only |

## 7. Evaluation method

**Data.** Trade documents (invoices, packing lists, purchase orders, bills of lading, certificates, credit notes, …)
are generated as PDFs in six layout families with different fonts and layouts. Each is rendered at 150 DPI (as Ragab
renders) and packaged as a handoff request. The truth is every printed string with its box, known exactly from the
generator. Then 11 image conditions are applied:

- clean;
- blur (Gaussian σ = 2 px);
- low resolution (100 DPI);
- skew (a few degrees);
- 90° and 180° rotation;
- noise + heavy JPEG;
- shadow / low contrast;
- stamp over text;
- cut edge;
- photo-style (perspective, warm tint, softness).

Seeded cases check page statuses (blank page, faint page, corrupt file), look-alike codes, and a page carrying
instructions addressed to an AI.

**Split.** Families 1–3 are the development set (any tuning was done here). Families 4–6 are the held-out test set,
used once with the final code. 816 documents in total, 408 per split.

**Metrics** (computed in `evaluation/metrics.py`, `detection.py` and `fields.py`, unit-tested). Exact definitions,
units, matching rules and the changes made in v0.4: [`EVALUATION_METRICS.md`](EVALUATION_METRICS.md). Every rate is
reported with its numerator and denominator.

| Metric | Unit | Meaning |
|---|---|---|
| Line CER | characters | Each returned line against the printed strings under it (whitespace collapsed on both sides); missing strings count as deletions, lines over no printed text as insertions. Independent of order. |
| Reading-order CER / WER | characters / words | The whole page in returned order vs the printed strings in upright visual-row order. WER is reported raw and normalized (label colons and stray punctuation only; digits, separators, currency and case are never normalized). |
| Box precision / recall / F1 | boxes | One-to-one greedy matching at IoU ≥ 0.5. Merged lines, duplicates, partial overlaps and missed strings are counted, not excluded. |
| Exact lines, coverage | blocks, items | Lines read exactly right; printed strings attributed to some returned line |
| `low_confidence` TP/FP/FN/TN | blocks, field values | Positive = the output is wrong. Precision, recall, F1, false-negative rate |
| Critical-value transcription | field values | Was each printed identifier, amount, quantity, date and currency value copied exactly? Missing and hidden values stay in the denominator. |
| Page flags, page status | pages | Per condition; 3 × 3 status confusion matrix |
| Time, memory | documents | Mean seconds per page of each document (per-page latency not measured); peak memory per worker |

Commands: section 11.

## 8. Measured results

> **Current results:** the tables in this section are the v0.7 results, kept for the design record. Current
> synthetic results are in `docs/RELIABILITY_RESULTS_v0.9.md` (v0.9 = v1.0 behaviour). The real-document workflow is
> in `docs/REAL_WORLD_DATASET_GUIDE.md`. The v0.8 results and audit are in the git history (tag
> `v0.8-trade-reliability`).

All numbers come from the v0.7 code, on 2 CPU cores, Tesseract 5.3.4 fast models (reports at tag
`v0.7-low-confidence`). These are measured on generated documents (D3); they are not
a promise of accuracy on real documents.

### 8.1 Overall

| Metric | Development (families 1–3) | Held-out test (families 4–6) |
|---|---|---|
| Documents / text pages scored | 408 / 428 | 408 / 418 |
| Responses VALID with Ragab's validator (warnings) | all (none) | all (none) |
| Line CER (characters) | 2.69% (7,059 / 262,217) | 2.53% (6,447 / 254,650) |
| Reading-order CER (characters) | 3.16% (8,771 / 277,605) | 3.43% (9,283 / 270,300) |
| Reading-order WER raw / normalized (words) | 6.47% / 6.19% of 42,333 | 9.25% / 8.62% of 42,150 |
| Printed strings covered by a returned line | 97.9% | 97.7% (19,831 / 20,308) |
| Lines read exactly right | 92.7% | 89.8% (14,005 / 15,591) |
| Box detection precision / recall / F1 (IoU ≥ 0.5, one-to-one) | 87.1% / 69.6% / 0.773 | 85.8% / 66.8% / 0.751 |
| Strings inside a merged line / missed entirely | 5,473 / 408 | 6,256 / 475 |
| `low_confidence` on lines: recall / precision / F1 (v0.7) | 72.9% / 60.1% / 0.659 (v0.6: 69.0% / 58.7% / 0.634) | 71.7% / 66.5% / 0.690 (v0.6: 69.7% / 65.8% / 0.677) |
| Wrong lines without the flag (false-negative rate) | 27.1% (306 / 1,131) | 28.3% (449 / 1,586) |
| Critical values copied exactly (identifier, amount, quantity, date, currency) | 89.5% (8,294 / 9,271) | 84.3% (7,900 / 9,372) |
| Critical values wrong **and not flagged** (v0.7) | 96 of 585 wrong (v0.6: 142) | 351 of 1,026 wrong (v0.6: 391; 208 differ by more than spaces) |
| Page status correct (incl. blank, faint, corrupt) | 450 / 450 | 439 / 439 |
| Character accuracy (aligned correct / reference characters) | 97.72% (256,227 / 262,217) | 97.80% (249,043 / 254,650) |
| Exact pages (whole page text identical) | 47.2% (202 / 428) | 36.1% (151 / 418) |
| Critical-value CER | 2.97% (1,914 / 64,475) | 5.16% (3,350 / 64,921) |
| Seconds per page, per document: median / p95 | 3.02 / 4.23 (v0.7 run, loaded 2-core container; v0.6: 2.54 / 3.48) | 3.05 / 4.18 (v0.6: 2.52 / 3.51) |
| Peak memory per worker | 237 MB | 243 MB |

The previous report's "line boxes on the true position (IoU ≥ 0.5): 99.6% / 100.0%" counted only lines holding exactly
one printed string; it left out merged lines and missed strings and is not a detection accuracy (see
`EVALUATION_METRICS.md` §7). The held-out text figures are close to the development figures, but the test split shares
party names, payment terms and goods descriptions with dev (report section 8), so this is weak evidence about new
layouts and no evidence about real documents.

### 8.2 By image condition (held-out test set)

| Condition | Line CER | Exact lines | Coverage | Errors caught by `low_confidence` | Expected page flag set |
|---|---|---|---|---|---|
| clean | 0.4% | 96.3% | 99.7% | 41.8% | — (no flags raised) |
| low resolution (100 DPI) | 0.6% | 96.3% | 99.2% | 53.7% | — |
| skew | 0.3% | 96.3% | 99.7% | 40.0% | `skewed` 100% |
| rotated 90° / 180° | 0.4% / 0.4% | 96.3% | 99.7% | 41.8% | `rotated` 100% / 100% |
| noise + JPEG | 0.4% | 97.2% | 99.7% | 36.6% | — |
| shadow / low contrast | 0.4% | 96.5% | 99.7% | 76.5% | `low_contrast` 100% |
| stamp over text | 1.0% | 95.7% | 99.4% | 42.1% | `occluded` 100% |
| cut edge | 1.2% | 95.0% | 99.7% | 27.9% | `cropped_edge` 39.5% |
| photo-style | 6.6% | 74.3% | 91.5% | 67.3% | `skewed` 100%, `blurry` 100% |
| blur (σ = 2 px) | 16.2% | 39.9% | 86.4% | 87.3% | `blurry` 100% |

Development set, same order: clean 0.9%, low resolution 0.4%, skew 0.4%, rotated 0.7% / 0.9%, noise 0.8%, shadow 1.0%,
stamp 1.3%, cut edge 2.0% (`cropped_edge` 71.8%), photo 4.3%, blur 17.2% (`blurry` 97.4%).

**False flags on clean pages: none** of the seven page flags was raised on any clean page in either set. Other unexpected
flags: `unreadable_region` on 18–21% of photo-style pages and 3–10% of blurred pages (where text really was left unread),
and on 5% of low-resolution pages in the test set; `skewed` on 3–8% of 90°-rotated pages.

### 8.3 What the confidence means (held-out test set)

| Line confidence | Lines | Read exactly right |
|---|---|---|
| below 50 | 459 | 11% |
| 50–70 | 469 | 29% |
| 70–80 | 412 | 43% |
| 80–90 | 1,359 | 81% |
| 90–95 | 4,207 | 94% |
| 95–100 | 8,685 | 99% |

Higher confidence means more often right, but it is not a probability: a line at 95–100 is still wrong about once in
a hundred. Without the second-pass disagreement, the `low_confidence` rule would catch 61.4% of wrong lines at 72.7%
precision on the test set (development: 58.5% at 66.5%).

### 8.4 Seeded cases

- Page statuses: normal page → `text_found`, blank page → `no_text_found`, faint sparse page → `text_found`, PNG with a
  valid signature but broken content → `failed`: all correct in both sets.
- Reference codes mixing look-alike characters (O/0, I/1): line CER 0.2% (dev) and 0.6% (test).
- Page carrying instructions addressed to an AI: read as ordinary text (line CER 0.1% / 0.7%), never acted on.

### 8.5 Ragab's 10 sample documents (13 pages, no ground truth)

Every response is VALID with Ragab's validator (0 errors, 0 warnings). No accuracy is claimed, because the samples have no
truth. The table shows what the component reported.

| Document | Page | Lines | Low-confidence lines | Median line confidence | Page flags |
|---|---|---|---|---|---|
| d_1d7f5d636834 | 1 | 46 | 10 | 95 | skewed, low_contrast |
| d_1d7f5d636834 | 2 | 11 | 6 | 89 | skewed |
| d_37105b0dfd4b (French, photo) | 1 | 36 | 31 | 54 | skewed, blurry, occluded |
| d_4304b112bd37 | 1 | 57 | 11 | 95 | skewed |
| d_7dda193fc895 | 2 | 13 | 4 | 91 | — |
| d_8664ff6dfc90 | 1 | 65 | 28 | 92 | skewed, occluded |
| d_a5a0bc5aecb9 | 1 | 88 | 2 | 96 | skewed |
| d_a5a0bc5aecb9 | 2 | 9 | 2 | 91 | — |
| d_b5e781b16a85 | 1 | 65 | 10 | 95 | skewed |
| d_e7f44eed8c56 (photo) | 1 | 63 | 54 | 41 | skewed, blurry |
| d_e7f44eed8c56 (photo) | 2 | 9 | 4 | 91 | skewed |
| d_ef5846e465d4 (photo) | 1 | 59 | 48 | 57 | skewed, blurry, occluded |
| d_f3be19b4e2a3 | 1 | 63 | 34 | 88 | — |

The scanned samples read well (median line confidence 88–96), and the slight tilt of most scans is reported as `skewed`.
The three camera-style pages read poorly; most of their lines are flagged. `occluded` on d_8664ff6dfc90, d_37105b0dfd4b
and d_ef5846e465d4 comes from printed coloured areas whose text reads badly, not from stamps (section 10, Q5).

## 9. Security and privacy

| Risk | Measure |
|---|---|
| Malformed or hostile files | PNG checked by content, not name; byte and pixel limits checked before decoding; image size must match the request; a bad page fails alone. |
| Path tricks in the request | Only relative, forward-slash paths that stay inside the images folder are opened. |
| Instructions inside a document | No language model and no tool calls. Text read from a page is only returned as text, never acted on. A seeded test page containing instructions to an AI verifies this. |
| Document text in logs | Logs carry codes, counts and timings only, never text, file names or values. A test scans the log output. |
| Leftover files | All working files, including Tesseract's temporary images, are written in a private owner-only temporary folder that is removed at the end, also after an error or an interrupt. A test checks this. |
| Stored copies | Nothing is kept except the `response.json` that the handoff requires. Retention of requests and responses is Ragab's side. A response necessarily contains the document's text, including any bank or tax identifiers printed on it. |
| Data leaving the machine | No network connections; a test blocks sockets during a run. |

**Cloud OCR, if ever considered.** The page images would be sent to the provider. They contain names, addresses, bank and
tax identifiers, prices and trade partners. Before any use, the team would need written answers on:

- where the data is processed and stored (region);
- how long the provider keeps it;
- whether it is used to train their models;
- who at the provider can access it;
- how deletion is confirmed;
- whether a data-processing agreement covers it.

None is approved for this project, so none is used.

## 10. Known limitations

- **Blurred pages:** at σ = 2 px blur, about one character in six is wrong (section 8.2). The pages are flagged
  `blurry` and most of their wrong lines carry `low_confidence`, but the text is still poor.
- **Photographed pages** (Ragab's camera-style samples d_37105b0dfd4b, d_e7f44eed8c56, d_ef5846e465d4): many lines
  are misread. Those lines carry `low_confidence`, and the pages carry `blurry` and `skewed`. Perspective correction only
  runs when the whole sheet is visible on a plain background with nothing printed outside it. On these samples its
  safety checks rejected the outline (a page corner off the image, a dark sidebar on the sheet edge, a footer outside
  the outline), so it was correctly not applied. Strong uneven lighting also prevents it.
- **`occluded` on printed coloured areas:** when the text printed on a coloured area itself reads badly (the noisy blue
  header of d_8664ff6dfc90, the green sidebar and blue table band on the blurred photos), the area is reported as
  `occluded` although nothing covers it. The lines there are poorly read either way and carry `low_confidence`.
- **`low_confidence` is a warning, not a guarantee:** after v0.7, 27–28% of wrong lines are still not flagged (mostly
  dropped words, case changes and wrong digits in well-formed numbers) and 33–39% of flagged lines are actually right
  (section 8.1). Confidence is not a calibrated probability. The v0.7 text-shape checks may flag correct three-decimal
  numbers on comma-grouping pages (`1.250 t`) on real documents (`docs/LOW_CONFIDENCE.md` section 4).
- **Field validation is available but outside the OCR response:** `globiq_ocr.field_validation` (v0.6) checks extracted
  values by field type; the NLP side must call it. See `docs/FIELD_VALIDATION.md`.
- **Wrong critical values can arrive without a warning:** on the held-out test set, 391 of 1,026 wrongly read
  identifiers, amounts, quantities, dates and currency values carry no `low_confidence` flag, 248 of them with more than
  a spacing difference — for example IBAN `GB09…` read as `GBO9…` (also on clean pages), HS code `8911.46.92` read as
  `8911 46 92`, volume `11.61` read as `1161`. The receiving side must validate such values (checksums, formats).
- **Line boxes are often merged:** about a third of printed strings sit inside a line box that also holds a neighbouring
  string (box recall 66.8% at IoU ≥ 0.5 on the test set), because the component returns lines, not cells.
- **`cropped_edge` is unreliable:** it was set on 71.8% (development) and 39.5% (held-out) of pages with text cut at an
  edge. The strings that were cut are still reported as read where Tesseract read part of them.
- **Reading order is rows only:** two-column text is interleaved row by row. This follows the handoff (no layout
  inference); Ragab's side can re-order using the boxes.
- **Handwriting, signatures and stamps' own text** are not targets; a stamp over text is flagged, its text is not read
  reliably.
- **Synthetic truth:** all accuracy numbers come from generated documents. They show how the component behaves under
  controlled conditions; they are not a guarantee for real documents. Ragab's samples have no truth, so no accuracy is
  claimed for them.
- **Speed:** median about 2.5 s per page per CPU core (95th percentile 3.5 s); pages whose orientation check is unsure take longer.

## 11. Deliverables and how to run

```
globiq-ocr/
  src/globiq_ocr/
    handoff.py          request -> response, page checks, validation, folder mode
    page_ocr.py         one page: passes, lines, confidence, flags
    preprocess.py       straighten, orientation, deskew, enlarge, cleaned copy
    quality.py          blur (edge width), contrast, skew, edge cut, coloured marks
    layout.py           words -> lines, row reading order
    engines/            engine interface + Tesseract adapter
    safety.py           private temp folder, log redaction
    vendor/             Ragab's validator, unchanged
    evaluation/         generator, degradations, runner (run.py),
                        metrics.py (text, warnings), detection.py (boxes), fields.py (critical values),
                        confusion.py (character confusion), leakage.py (dev/test overlap check),
                        report_model.py + report_files.py (terminal / JSON / Markdown / HTML / CSV / charts),
                        report.py (detailed Markdown report)
    platform_paths.py   bundled fonts, Tesseract data folder (Windows and Linux)
    cli.py
  fonts/                fonts used by the document generator, with licences and SHA256SUMS
  tests/                unit and end-to-end tests
  handoff_spec/         Ragab's package, unchanged, plus incoming/ responses for his 10 samples
  reports/              synthetic-<split>/ evaluation reports, realworld_selfcheck/ (v1.0)
  docs/                 this spec, EVALUATION_METRICS.md, implementation rulings, change logs
```

```bash
# answer every request in a folder (exit 0 only if every response is VALID)
PYTHONPATH=src python3 -m globiq_ocr.cli run --outgoing outgoing --incoming incoming
# one document
PYTHONPATH=src python3 -m globiq_ocr.cli run --outgoing outgoing --incoming incoming --document d_xxx
# check with Ragab's validator
python3 handoff_spec/ocr_handoff_validator.py --request outgoing/d_xxx/request.json --response incoming/d_xxx/response.json
# evaluation
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --build eval/ocr
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/ocr --split validation   # = dev, families 1-3
PYTHONPATH=src python3 -m globiq_ocr.cli evaluate --data eval/ocr --split test         # held out
# reports: reports/synthetic-<split>/ocr_evaluation_report.{txt,md,html,json} + CSVs + charts (shipped: md, json, CSVs)
# tests
PYTHONPATH=src python3 -m pytest tests -q
```

## 12. Open points for Ragab

| # | Question | Current behaviour |
|---|---|---|
| Q1 | Is a second-pass disagreement acceptable inside the `low_confidence` rule, or should the flag follow engine confidence only? | Both, as written in `low_confidence_rule`. On the development set, disagreement raises errors caught from 58.5% to 69.0% and lowers flag precision from 66.5% to 58.7%. |
| Q2 | Default languages when the request has no hint: English + French acceptable? | `eng+fra` |
| Q3 | Block-level `unreadable_region`: wanted for anything? | Not used; unread ink is reported at page level only. |
| Q4 | Will requests always be 150 DPI PNG? | Any DPI in the request is handled; tuning and evaluation were done at 150. |
| Q5 | Should a printed coloured area whose own text reads badly be reported differently from a stamp (for example `unreadable_region` instead of `occluded`)? | Reported as `occluded` (section 10). |
| Q6 | The proposed guide redline (`GUIDE_ADDENDUM_OCR_ONLY.md`) is for the owner to approve; this component already follows the handoff. | — |

## 13. Change history

- v0.9 → v1.0: `docs/CHANGES_v1.0.md` (real-document evaluation workflow; OCR and review unchanged).
- v0.8 → v0.9: `docs/CHANGES_v0.9.md` (field context and line arithmetic in review).
- v0.2 → v0.8: change logs in the git history at each version tag (`v0.3-ocr-only` … `v0.8-trade-reliability`):
  OCR only and handoff 0.1 (v0.3), corrected metrics and Windows (v0.4), evaluation report (v0.5), field validation
  (v0.6), text-shape checks in `low_confidence` (v0.7), table-cell splitting, sharpened passes and review decisions
  (v0.8).

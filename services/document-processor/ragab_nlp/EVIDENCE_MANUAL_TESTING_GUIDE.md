# Stage 06 Evidence — Manual Testing Guide (for beginners)

**Status: Implemented — Pending Manual MVP Acceptance.** Nothing in this guide has been run *by you* yet. Every PowerShell command below was run by the assistant on 2026-11-29 in a fresh Windows PowerShell session and the outputs shown are the ones that came back (except the lines marked **MANUAL-ONLY**, which open a window and were not run by the assistant). Your job is to run them yourself and tick PASS or FAIL. Only your results can move the stage to "accepted"; the assistant's own PASS lines are **not** manual verification.

All documents are **SYNTHETIC** (generated; copied from the project dataset). A PASS proves the stage follows its written rules on those documents. It says **nothing** about accuracy on real documents.

Related: [`EVIDENCE_TEST_MATRIX.md`](EVIDENCE_TEST_MATRIX.md) (one row per test) · [`EVIDENCE_IMPLEMENTATION.md`](EVIDENCE_IMPLEMENTATION.md) (how it works) · [`EVIDENCE_MVP_CLOSURE.md`](EVIDENCE_MVP_CLOSURE.md) (status and limits)

---

## 0. Before you start

### 0.1 What is Stage 06, in plain words?
The pipeline reads a PDF in stages. By Stage 05 we have *candidate values* such as `£720.60 → 720.60`, and for each one a note saying "I found it on page 1, in text block 31". **Stage 06 Evidence checks those notes.** Is that page really there? Is that block really there? Is the box inside the page and equal to the block's box? Does the quoted text really appear in that block? Is it the same PDF file that was read (same SHA-256 fingerprint)? Did the earlier stages keep the note unchanged? Then it gives every candidate a stable **evidence id** and draws the checked places on the page.

Important: Evidence says **where a value came from**. It never says the value is **true**, **correct** or **approved**. A human still decides that.

### 0.2 Words you will see
| Word | Meaning |
|---|---|
| **source digest / SHA-256** | A fingerprint of the exact bytes of the PDF. Change one byte → a different fingerprint. |
| **evidence_source_version** | `sha256:<digest>`: the "version" of the document used by this MVP. It is a content fingerprint, **not** a business version number. |
| **application_document_version** | The version the application would assign. **Not supplied** in this MVP (shows `None`/`null`). Never invented. |
| **evidence id** | `ev_` + 16 characters. Names *which file* + *which field/cell* + *which reference*. Same input → same id. A changed file → different ids. |
| **reference** | The note "page, block number, quote, box" that Extraction wrote and Interpretation copied. |
| **block-level** | The box is the **whole text block** that contains the value (for an item row: the whole row's block), not the value itself. No word or cell boxes exist. |
| **value status** | What Extraction / Interpretation say about the **value**: `extracted`, `ambiguous`, `interpreted`, … |
| **evidence status** | What Stage 06 says about the **location** (table below). Separate from value status. |
| **PASS / FAIL** | PASS = the actual result equals the expected result written here. FAIL = anything else. |
| **exit code** | `0` = fine; `1` = it ran but refused / found something; `2` = it could not run (error message printed). |

### 0.3 The six evidence statuses
| `evidence_status` | Meaning |
|---|---|
| `location_verified` | Every check passed. **Location support only** (block level). *Not* "true", *not* "approved". |
| `location_partially_verified` | Nothing failed, but something could not be checked (rotated page, scanned page, no quote or box, several blocks, no digest). |
| `invalid_reference` | A check failed: wrong document / version / digest, missing page or block, box outside the page or different from the block, quote not found, or an earlier stage changed the reference. |
| `missing_evidence` | The value needs a reference but none exists (e.g. ambiguous wrapped item cells). Nothing is invented. |
| `not_required` | The field is absent / not applicable: nothing to point at. |
| `not_available` | The page was not processed, or the document was refused. |

Remember the two-column idea: an **ambiguous** value can have a **valid** location (`ambiguous` / `location_verified`). The valid location never makes the value look confirmed.

### 0.4 Open PowerShell and set up (do this once per window)
Open **Windows PowerShell** (Start menu → type `PowerShell`). Paste, line by line:

```powershell
Set-Location "d:\منهج\year 4\graduation project"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$P    = "ragab_nlp\evaluation\manual_review\demo_pdfs"
$O    = "ragab_nlp\evaluation\results\evidence_manual"
$EV   = "ragab_nlp\evidence\evidence_stage.py"
$RUN  = "ragab_nlp\evaluation\manual_review\run_evidence_demo.py"
$WALK = "ragab_nlp\evaluation\manual_review\run_six_stage_walkthrough.py"
New-Item -ItemType Directory -Force $O | Out-Null
python --version
```
* Line 1 goes to the project folder (every command is written to be run from there). Line 2 makes the screen show `£`, `€` and accents (if it looks broken, the checks still work; only the display is off).
* Lines 3–7 are shortcuts: `$P` the demo PDFs, `$O` a folder for **your** test outputs, `$EV` the Evidence program, `$RUN` the Evidence demo runner, `$WALK` the six-stage walkthrough. **Define them again in every new PowerShell window.**
* The last line should print `Python 3.x`.
* **Harmless messages:** `Consider using the pymupdf_layout package…` (ignore). When a command prints an `ERROR:` line on purpose (the negative tests), PowerShell may also print red `NativeCommandError` text — that is only PowerShell decorating the message; judge by the message and by the exit code line.

### 0.5 How to record a result
For each test write PASS or FAIL in the results sheet at the end (section 5). If something FAILS, keep the command, the full screen output and the test id.

### 0.6 The PDFs
| File | What it is |
|---|---|
| `demo_B_purchase_order.pdf` | **The main walkthrough PDF**: purchase order, 1 page, 35 blocks, 2 item rows |
| `demo_A1_invoice.pdf`, `demo_A2_invoice.pdf` | Invoices (French / second layout) |
| `demo_C1_packing_slip.pdf` | Packing slip |
| `demo_C2_packing_slip_wrapped.pdf` | Packing slip whose item rows 4 and 5 wrap onto two lines (their description and unit cells are **ambiguous**) |
| `demo_D_safe_refusal.pdf` | A document the classifier must **refuse** (type unresolved) |

They are copies of synthetic dataset documents. The originals are never modified (test V-4 proves it).

---

## 1. Quick path (about 10 minutes)

If you only have time for three commands:

```powershell
# 1. ONE command: the same PDF through all six stages, with a combined report (a few seconds)
python $WALK
"EXIT CODE: $LASTEXITCODE"

# 2. All 37 Evidence demo scenarios (positive, tampered and visual cases)
python $RUN
"EXIT CODE: $LASTEXITCODE"

# 3. The Evidence automated tests (108 tests)
python -m pytest ragab_nlp\tests\evidence -q -p no:cacheprovider
```
Expected: step 1 ends with `AUTOMATIC CHECKS: PASS (71/71)` and `EXIT CODE: 0`; step 2 ends with `RESULT: 37/37 scenarios PASS (183/183 checks)` and `EXIT CODE: 0`; step 3 ends with `108 passed`. Then do Part A (inspect each stage and look at the annotated PDFs) — that is what makes it *your* verification.

---

## PART A — The six-stage walkthrough (same PDF for every stage)

**Goal:** show the whole pipeline at the graduation discussion, and let you verify each stage yourself. The PDF is always `demo_B_purchase_order.pdf` (SHA-256 `d4176f787a17b3fc…`).

### A-0. ONE command for all six stages + combined report

**Command**
```powershell
python $WALK
"EXIT CODE: $LASTEXITCODE"
```
**Expected terminal result** — six sections `STAGE 1 … STAGE 6`, each marked `[PASS]` with its checks and negative scenarios, then:
```
SIX-STAGE RESULT for ragab_nlp\evaluation\manual_review\demo_pdfs\demo_B_purchase_order.pdf  (SHA-256 d4176f787a17b3fc...)
  Stage 1 Intake (local PDF validation only)        PASS   checks 6/6   negative scenarios 4/4
  Stage 2 Reading                                   PASS   checks 11/11   negative scenarios 2/2
  Stage 3 Understanding (active ML classifier)      PASS   checks 8/8   negative scenarios 2/2
  Stage 4 Extraction                                PASS   checks 9/9   negative scenarios 1/1
  Stage 5 Interpretation                            PASS   checks 8/8   negative scenarios 2/2
  Stage 6 Evidence                                  PASS   checks 12/12   negative scenarios 6/6
  AUTOMATIC CHECKS: PASS (71/71)   model tfidf-logreg-378bf20cb5e6, threshold 0.26
  MANUAL VERIFICATION: NOT recorded. ...
EXIT CODE: 0
```
**Expected files** (folder `ragab_nlp\evaluation\results\six_stage_walkthrough\demo_B_purchase_order\`)
```
01_intake.json                      02_reading.json                  02_reading_blocks_annotated.pdf
03_understanding.json               03_understanding_visual\report.html + overlay_p1.png
04_extraction.json                  04_extraction_annotated.pdf
05_interpretation.json              05_interpretation_annotated.pdf
06_evidence.json                    06_evidence_visual\evidence_report.html + demo_B_purchase_order_evidence_annotated.pdf
six_stage_report.html / .md / .json (the combined report, with a manual-verification checklist that is deliberately UNTICKED)
```
**Inspect** — open the combined report (**MANUAL-ONLY**, opens your browser):
```powershell
Invoke-Item "ragab_nlp\evaluation\results\six_stage_walkthrough\demo_B_purchase_order\six_stage_report.html"
```
**PASS if** the exit code is `0`, all six stages say PASS, `AUTOMATIC CHECKS: PASS (71/71)`, and the report lists the files above. **FAIL if** any stage says FAIL, the exit code is not `0`, or a file is missing.
**Negative case** — the walkthrough has negative scenarios built in for every stage (listed under each stage below). Two more, run on other PDFs:
```powershell
# the safe ML refusal path through all six stages (the document must be refused, safely, at every stage)
python $WALK --pdf "$P\demo_D_safe_refusal.pdf"
"EXIT CODE: $LASTEXITCODE"
# a file that is not a PDF: the walkthrough must stop at Stage 1
Set-Content -Path "$O\fake.pdf" -Value "this is not a pdf"
python $WALK --pdf "$O\fake.pdf"
"EXIT CODE: $LASTEXITCODE"
```
Expected: the first prints `Understanding … status : unresolved`, `status type_unresolved` (Extraction), `not_interpreted`, `not_evidenced`, and `AUTOMATIC CHECKS: PASS (40/40)`, exit `0` (the refusal *is* the correct behaviour; the checks verify it). The second prints `REJECTED by Intake's file checks: ('not_a_pdf', …)`, `The walkthrough stops here`, exit **1**.
**Limitation:** `AUTOMATIC CHECKS: PASS` is the assistant's own checking code. The checklist at the end of the report is yours.

### A-1. Stage 1 — Intake (local PDF validation only)

**What it does:** checks the file is a usable PDF and records its size, page count and SHA-256 fingerprint. **This is a local file check, not a dataset/network fetch.** Intake's own command line (`intake_stage.py`) downloads dataset documents and needs the network; it is **not** used here and Stage 01 was **not** modified. For a local file the runner calls Intake's file checks (`validate_pdf_bytes`).

**Command**
```powershell
python $WALK --stage 1
```
**Expected terminal result** (stage section; then the summary table)
```
STAGE 1 - Intake (local PDF validation only)   [PASS]
  file          : demo_B_purchase_order.pdf   (21257 bytes)
  accepted      : yes  (PDF PDF 1.7, 1 page(s), encrypted=False, repaired=False)
  content SHA-256: d4176f787a17b3fc59afcadbdc64569dfd4c802b29407cd58a2a01cb97c0ccd2
  document_id   : doc_d4176f787a17
  mode          : LOCAL validation only (not a dataset/network fetch)
  checks: PASS x6
  negative scenarios:
    PASS  NEGATIVE empty file: rejected   [empty_file: the file has 0 bytes]
    PASS  NEGATIVE text file saved as .pdf: rejected   [not_a_pdf: no '%PDF-' header in the first 1024 bytes]
    PASS  NEGATIVE truncated PDF (first 400 bytes): rejected   [corrupted_pdf: the PDF opened but has no pages]
    PASS  NEGATIVE size limit (100 bytes): rejected   [file_too_large]
```
**Expected file:** `…\six_stage_walkthrough\demo_B_purchase_order\01_intake.json`.
**Inspect:** open `01_intake.json` — `"status": "accepted"`, `"content_sha256"`, `"page_count": 1`, and the note "NOT a dataset fetch". Cross-check the fingerprint yourself:
```powershell
(Get-FileHash "$P\demo_B_purchase_order.pdf" -Algorithm SHA256).Hash.ToLower()
```
Expected: `d4176f787a17b3fc59afcadbdc64569dfd4c802b29407cd58a2a01cb97c0ccd2` (identical to the one in the JSON).
**PASS if** accepted, the SHA-256 equals `Get-FileHash`, and the four negative lines say PASS. **FAIL if** any differs.
**Negative case (yours)** — the `fake.pdf` command in A-0: expected `not_a_pdf`, exit 1.

### A-2. Stage 2 — Reading

**What it does:** reads the PDF's text layer page by page: text, **blocks** (each with a number `order` and a box `bbox` in points), tables, page status. No cleaning, no meaning, no OCR.

**Command**
```powershell
python ragab_nlp\reading\reading_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected**
```
doc_d4176f787a17  status=completed  pages=1  blocks=35  tables=2  ocr_pages=[]
   page  1: text_readable   needs_ocr=no       chars=891    blocks=35  tables=2 images=…
EXIT CODE: 0
```
**Expected files** (from the walkthrough, A-0): `02_reading.json`, `02_reading_blocks_annotated.pdf`.
**Inspect (MANUAL-ONLY)**
```powershell
Invoke-Item "ragab_nlp\evaluation\results\six_stage_walkthrough\demo_B_purchase_order\02_reading_blocks_annotated.pdf"
```
Every text block of the page has a **blue rectangle** and a number `b0 … b34`. These are the numbers Extraction later cites as `block_orders` (e.g. the PO number is `b13`). In `02_reading.json` look at `pages[0].blocks[13]`: `"text": "PO-2015-140148…"` with its `bbox`.
**PASS if** status `completed`, 35 blocks, the PDF shows numbered rectangles on the text. **FAIL if** the counts differ or rectangles sit on empty areas.
**Negative case**
```powershell
python ragab_nlp\reading\reading_stage.py --pdf "$O\fake.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
Expected: `status=failed  pages=0` and `failure: {'stage': 'reading', 'code': 'cannot_open_pdf', …}`, exit **1**. (The walkthrough also shows a rejected-by-Intake record becoming `not_read`.)

### A-3. Stage 3 — Understanding (the active ML classifier)

**What it does:** decides **what kind of document** this is with the trained TF-IDF + Logistic Regression model `tfidf-logreg-378bf20cb5e6` (threshold **0.26**). Below the threshold it says **unresolved** instead of guessing. The confidence is an **uncalibrated score**, not a measured accuracy.

**Command**
```powershell
python ragab_nlp\understanding\pipeline.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected** (the `type:` line)
```
   type: detected -> purchase_order   (ml_probability_at_or_above_threshold)   declared check: not_given
EXIT CODE: 0
```
**Expected files** (walkthrough): `03_understanding.json`; `03_understanding_visual\report.html` and `overlay_p1.png` (made by the existing `inspect_document.py` tool, reused unchanged).
**Inspect:** in the walkthrough output look at `method : ml_tfidf_logreg   model tfidf-logreg-378bf20cb5e6   threshold 0.26`, `status : detected   detected type: purchase_order`, `confidence : 0.605`, `top 3 : purchase_order 0.605, invoice 0.0478, quote 0.0418`. Open `03_understanding_visual\report.html` (**MANUAL-ONLY**): coloured regions on the page.
**PASS if** method `ml_tfidf_logreg`, model id and threshold as above, type `purchase_order`. **FAIL if** the model id differs or any rules-based method appears.
**Negative cases**
```powershell
# (a) safe refusal: the classifier must say "unresolved", not guess
python ragab_nlp\understanding\pipeline.py --pdf "$P\demo_D_safe_refusal.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
# (b) a missing model is an ERROR, never a silent rules fallback
New-Item -ItemType Directory -Force "$O\no_models" | Out-Null
python ragab_nlp\understanding\pipeline.py --pdf "$P\demo_B_purchase_order.pdf" --models-dir "$O\no_models" --summary
"EXIT CODE: $LASTEXITCODE"
```
Expected (a): `type: unresolved -> None   (ml_probability_below_threshold)`; exit `0` (Stage 03's own command line has always exited 0 for "unresolved"; the later stages exit 1). Expected (b): `ERROR: The primary ML document-type classifier is not available: missing file(s) decision_policy.json …` and the sentence that the rule-based classifier is **not** used instead; exit **2**.

### A-4. Stage 4 — Extraction

**What it does:** reads the requested fields **as printed** (raw text) and the item-table rows, each with a **source reference** (page, block, quote, box). Ambiguity stays ambiguity.

**Command**
```powershell
python ragab_nlp\extraction\extraction_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected** (first line, and the walkthrough's field table)
```
doc_d4176f787a17  extracted (ok)  type=purchase_order
…   po_number … PO-2015-140148   (page 1, block 13)
…   total_value … £720.60
EXIT CODE: 0
```
In the walkthrough: 18 header fields (13 `extracted`, 1 `ambiguous` — the currency `£` —, 4 `not_present`), 2 item rows (`p1_t1_r1`, `p1_t1_r2`), 0 ambiguous item cells.
**Expected files** (walkthrough): `04_extraction.json`, `04_extraction_annotated.pdf`.
**Inspect (MANUAL-ONLY)**
```powershell
Invoke-Item "ragab_nlp\evaluation\results\six_stage_walkthrough\demo_B_purchase_order\04_extraction_annotated.pdf"
```
**Purple** boxes mark the block each value was read from; labels are field names (`document_reference`, `po_number`, `total_value`, …); one box over an item row carries all its column names. In `04_extraction.json` open `header_fields.total_value`: `raw_value "£720.60"`, `evidence[0]` with `page_number 1`, `block_orders [31]`, `quote`, `bbox`, `location_precision "block"`.
**PASS if** the values and positions match the page (e.g. the PO number box sits on `PO-2015-140148`). **FAIL if** a box sits on the wrong text.
**Negative case**
```powershell
python ragab_nlp\extraction\extraction_stage.py --pdf "$P\demo_D_safe_refusal.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
Expected: `type_unresolved (document type unresolved)  type=None`, no fields, exit **1**.

### A-5. Stage 5 — Interpretation

**What it does:** turns raw text into **typed candidates** (amounts, quantities, dates, tax rate, currency, total weight) by named rules; keeps the raw value and the unchanged reference; **never guesses** (a bare `£` stays ambiguous).

**Command**
```powershell
python ragab_nlp\interpretation\interpretation_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected** (selected lines)
```
doc_d4176f787a17  interpreted (ok)  type=purchase_order  rules interp-0.1.0
   context: decimal mark from unambiguous amounts '.'; numeric date order {'/': 'mdy'}
   dates_by_role.date     interpreted    '05/09/2015'  -> 2015-05-09    [INT-D2]  p1 b[14]
   total_value            interpreted    '£720.60'     -> 720.60        [INT-A1]  p1 b[31]
   currency               ambiguous      '£'           -> None          [INT-C3]  p1 b[31]
   summary: header {'passed_through': 7, 'interpreted': 6, 'ambiguous': 1, 'not_present': 4}; item cells {'passed_through': 4, 'interpreted': 6}
EXIT CODE: 0
```
**Expected files** (walkthrough): `05_interpretation.json`, `05_interpretation_annotated.pdf`.
**Inspect (MANUAL-ONLY)**
```powershell
Invoke-Item "ragab_nlp\evaluation\results\six_stage_walkthrough\demo_B_purchase_order\05_interpretation_annotated.pdf"
```
**Teal** boxes; labels `total_value=720.60`, `dates_by_role.date=2015-05-09`, and `currency<ambiguous>` for the value that is **not** confirmed. In `05_interpretation.json` the total keeps `raw_value "£720.60"` next to `interpreted_value "720.60"` and the same `evidence` as Extraction.
**PASS if** `£720.60 → 720.60`, the currency is `ambiguous` with no value, and the summary is as shown. **FAIL if** the currency became `GBP` or a raw value changed.
**Negative cases**
```powershell
# (a) the safe refusal passes through: nothing was extracted, so nothing is interpreted
python ragab_nlp\interpretation\interpretation_stage.py --pdf "$P\demo_D_safe_refusal.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
# (b) the wrong kind of JSON is rejected with a clear message (no traceback)
python ragab_nlp\reading\reading_stage.py --pdf "$P\demo_B_purchase_order.pdf" --out "$O\demo_B_reading.json" | Out-Null
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json "$O\demo_B_reading.json" --summary
"EXIT CODE: $LASTEXITCODE"
```
Expected (a): `not_interpreted (extraction status 'type_unresolved' …)`, exit **1**. Expected (b): `ERROR: cannot interpret … Interpretation needs the result of Stage 04 Extraction (stage == 'extraction') …`, exit **2**.

### A-6. Stage 6 — Evidence

**What it does:** the new stage — validates every reference, binds it to the PDF's SHA-256, gives each candidate an evidence id, and draws the validated places.

**Command**
```powershell
python $EV --pdf "$P\demo_B_purchase_order.pdf" --summary --out "$O\demo_B_evidence.json" --report-dir "$O\demo_B_report" | Select-String "evidenced|IC-|summary:|location_verified =|ev_.*(currency|total_value|po_number)"
"EXIT CODE: $LASTEXITCODE"
```
**Expected** (selected lines)
```
doc_d4176f787a17  evidenced (ok)  type=purchase_order  rules ev-0.1.0
   IC-1 pass        document ids {'interpretation': 'doc_d4176f787a17', 'reading': …, 'extraction': …}
   IC-2 pass        content digest present in Reading
   IC-3 pass        the PDF file's SHA-256 equals the recorded content digest
   ev_172c6aef191858c3  po_number    passed_through location_verified   block p1 b[13]
   ev_1595a81ce4b917d1  currency     ambiguous      location_verified   block p1 b[31]
   ev_f341fb37b3277804  total_value  interpreted    location_verified   block p1 b[31]
   summary: 28 records; evidence_status {'location_verified': 24, 'not_required': 4}; references 27 (22 distinct); failed checks none
   location_verified = source LOCATION support only (block level); it never means the value is true or approved.
EXIT CODE: 0
```
**Expected files:** `$O\demo_B_evidence.json`; `$O\demo_B_report\evidence_report.html`; `$O\demo_B_report\demo_B_purchase_order_evidence_annotated.pdf` (two pages: the page with boxes + a legend page). (From the walkthrough: `06_evidence.json`, `06_evidence_visual\…`.)
**Inspect (MANUAL-ONLY)**
```powershell
Invoke-Item "$O\demo_B_report\demo_B_purchase_order_evidence_annotated.pdf"
Invoke-Item "$O\demo_B_report\evidence_report.html"
```
* **Green** boxes = `location_verified`. Each box surrounds the **whole block** containing the value (for the two item rows: the whole row). 13 boxes in total.
* The box around `Total £720.60` carries the label `total_value, currency?`: the `?` marks the **ambiguous currency** — the same block, a valid location, but the value `£` is **not** confirmed.
* In the HTML report find `currency`: value status `ambiguous` · evidence status `location_verified`. Find `freight_charge`: `not_present` · `not_required` and **no** box (nothing to point at).
* In `demo_B_evidence.json`, record `total_value`: `evidence_id`, `document.source_digest`, `candidate.raw_value "£720.60"`, `candidate.interpreted_value "720.60"`, `references[0].as_given.bbox`, and 13 passed checks.
**PASS if** exit `0`, 28 records (24 verified + 4 not_required), the boxes sit on the values named in their labels, and the currency is marked `?`. **FAIL if** a box sits on other text, an ambiguous value looks confirmed, or any check failed.
**Negative cases** — see B-5, B-6, B-7, B-8 (changed PDF, tampered quote, wrong version) and:
```powershell
python $EV --pdf "$P\demo_D_safe_refusal.pdf" --summary | Select-String "not_evidenced|note:"
"EXIT CODE: $LASTEXITCODE"
```
Expected: `not_evidenced (interpretation status 'not_interpreted' … No field was claimed, so there is no evidence to validate)` and the note `Safe refusal: …`, exit **1**; the document is still identified by its digest, but there is no record and no id.

---

## PART B — Every Evidence feature, tested independently

Each test uses the Evidence program or the demo runner and one of the demo PDFs. The demo runner (`$RUN --only ID`) prints **given → actual → expected** and checks the real result; the test ids below match the runner (`E-…`, `T-…`, `V-…`). Use `$RUN --list` to see all 37.

### B-1. Invoice headers (valid references)
**Purpose:** every invoice header value and item cell has a validated block-level reference. **Input:** `demo_A1_invoice.pdf`.
```powershell
python $EV --pdf "$P\demo_A1_invoice.pdf" --summary | Select-String "evidenced|summary:"
"EXIT CODE: $LASTEXITCODE"
python $RUN --only E-A1 | Select-String "PASS|FAIL|RESULT"
```
**Expected:** `evidenced (ok)  type=invoice`; `summary: 37 records; evidence_status {'location_verified': 34, 'not_required': 3}; references 35 (28 distinct); failed checks none`; `[PASS] E-A1 … (checks 17/17)`; `RESULT: 1/1 scenarios PASS`. Exit `0`.
**Files:** `ragab_nlp\evaluation\results\evidence_demo\demo_A1_invoice\` → `evidence.json`, `evidence_report.html`, `demo_A1_invoice_evidence_annotated.pdf` (18 boxes).
**Inspect (MANUAL-ONLY):** `Invoke-Item "ragab_nlp\evaluation\results\evidence_demo\demo_A1_invoice\demo_A1_invoice_evidence_annotated.pdf"` — green boxes on the invoice number, dates, party blocks, totals, item rows.
**PASS if** the numbers match and boxes sit on their values. **Negative case:** B-6.

### B-2. Purchase order headers and item rows
**Input:** `demo_B_purchase_order.pdf`.
```powershell
python $RUN --only E-B | Select-String "PASS|FAIL|headers|duplicates|RESULT"
```
**Expected:** `[PASS] E-B … (checks 21/21)`; the `headers :` line shows `po_number 'PO-2015-140148' location_verified 1/[13]`, `total_value '£720.60' -> 720.60 location_verified`, `currency '£' value=ambiguous evidence=location_verified`; the `duplicates:` line lists fields whose reference appears twice with **one** shared reference id (e.g. `dates_by_role.date (2 entries, 1 reference id)`).
**Files:** `…\evidence_demo\demo_B_purchase_order\` (`evidence.json`, `evidence_report.html`, annotated PDF, 13 boxes).
**Inspect:** in `evidence.json` the 10 item-cell records have paths like `item/p1_t1/p1_t1_r1/col_quantity` — **table, row and column identity is kept**.
**PASS if** 28 records / 10 item cells / duplicates preserved. **Negative case:** B-9 (row identity), B-10 (cell page).

### B-3. Packing slip fields
**Input:** `demo_C1_packing_slip.pdf`.
```powershell
python $EV --pdf "$P\demo_C1_packing_slip.pdf" --summary | Select-String "evidenced|summary:"
```
**Expected:** `evidenced (ok)  type=packing_slip` and `summary: 29 records; evidence_status {'location_verified': 25, 'not_required': 4}; references 26 (21 distinct); failed checks none`. Exit `0`. **Files:** `…\evidence_demo\demo_C1_packing_slip\` (17 boxes via `$RUN --only E-C1`).
**PASS if** as shown. **Negative case:** B-4.

### B-4. Ambiguous item cells → `missing_evidence`
**Purpose:** wrapped item rows give ambiguous cells that have **no** source reference; Stage 06 must say so and invent nothing. **Input:** `demo_C2_packing_slip_wrapped.pdf`.
```powershell
python $EV --pdf "$P\demo_C2_packing_slip_wrapped.pdf" --summary | Select-String "missing_evidence|summary:"
"EXIT CODE: $LASTEXITCODE"
```
**Expected**
```
ev_5b0f8c5990260680  p1_t1/p1_t1_r4/col_description   ambiguous  missing_evidence  none  -
ev_422a400d2ebc6bf9  p1_t1/p1_t1_r4/col_unit          ambiguous  missing_evidence  none  -
ev_69c655cc34e5212b  p1_t1/p1_t1_r5/col_description   ambiguous  missing_evidence  none  -
ev_ddd7cdea68a17fb0  p1_t1/p1_t1_r5/col_unit          ambiguous  missing_evidence  none  -
summary: 38 records; evidence_status {'location_verified': 29, 'missing_evidence': 4, 'not_required': 5}; …
```
**Files / inspect (MANUAL-ONLY):** `Invoke-Item "ragab_nlp\evaluation\results\evidence_demo\demo_C2_packing_slip_wrapped\demo_C2_packing_slip_wrapped_evidence_annotated.pdf"` — rows 061 and 068 have boxes on the item code and on the quantity cells **only**; the wrapped description/unit text has **no highlight**. (The item-code box is tall because its block spans the wrapped lines: block-level precision, shown honestly.)
**PASS if** exactly those four cells are `missing_evidence`, ambiguous, with no box. **Negative case:** T-13 (B-8).

### B-5. Source-digest mismatch (a changed PDF)
**Purpose:** if the bytes change, existing evidence must fail for the new file and never move to it.
```powershell
python ragab_nlp\reading\reading_stage.py --pdf "$P\demo_B_purchase_order.pdf" --out "$O\b_reading.json" | Out-Null
python ragab_nlp\extraction\extraction_stage.py --pdf "$P\demo_B_purchase_order.pdf" --out "$O\b_extraction.json" | Out-Null
python ragab_nlp\interpretation\interpretation_stage.py --pdf "$P\demo_B_purchase_order.pdf" --out "$O\b_interpretation.json" | Out-Null
# (1) the real PDF: verified
python $EV --reading-json "$O\b_reading.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interpretation.json" --source-pdf "$P\demo_B_purchase_order.pdf" --summary --report-dir "$O\b_report3" | Select-String "file check|IC-3|summary:"
"EXIT CODE: $LASTEXITCODE"
# (2) a CHANGED copy of the PDF (one extra line appended): the original is untouched
Copy-Item "$P\demo_B_purchase_order.pdf" "$O\demo_B_changed.pdf" -Force
Add-Content -Path "$O\demo_B_changed.pdf" -Value "% edited later" -Encoding Ascii
python $EV --reading-json "$O\b_reading.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interpretation.json" --source-pdf "$O\demo_B_changed.pdf" --summary --report-dir "$O\b_report_changed" | Select-String "file check|IC-3|summary:"
"EXIT CODE: $LASTEXITCODE"
Get-ChildItem "$O\b_report_changed" | Select-Object Name
```
**Expected (1):** `file check: verified`, `IC-3 pass … equals the recorded content digest`, `summary: 28 records; evidence_status {'location_verified': 24, 'not_required': 4} …`. **Expected (2):** `file check: digest_mismatch`, `IC-3 fail  the PDF file's SHA-256 d212f789… differs from the recorded digest d4176f78…: this is not the document that was read`, `summary: 28 records; evidence_status {'invalid_reference': 24, 'not_required': 4}; … failed checks {'EV-02': 27}`; exit `0` (the changed file's hash `d212f789…` is what the assistant got with exactly these commands; any hash different from `d4176f78…` proves the point) (invalid references are *reported*, not a crash). **Files:** `$O\b_report3\` has the HTML **and** the annotated PDF; `$O\b_report_changed\` has **only** `evidence_report.html` — **no annotated PDF**: no highlight is drawn on another file. The evidence ids and `evidence_source_version` still show the **original** digest `d4176f78…`: the evidence did not move to the new file.
**PASS if** (1) verified and (2) mismatch with 24 invalid and no annotated PDF. **Also run:** `python $RUN --only T-02 | Select-String "PASS|FAIL|RESULT"` → `[PASS] T-02 … (checks 6/6)`. **Negative case:** this *is* the negative; its positive pair is (1).

### B-6. Invalid references (tampered page, block, box, quote, document)
**Purpose:** each damage is detected by the right check, and the other fields stay valid. Damage is applied to a **copy** of the real output; nothing is written back.
```powershell
foreach ($id in "T-04","T-05","T-06","T-07","T-08","T-09") { python $RUN --only $id | Select-String "^\[|FAILED|actual" }
```
**Expected** (`actual` lines, abbreviated)
| Id | Damage | Expected `actual` |
|---|---|---|
| T-04 | page 9 (document has 1 page) | `invalid_reference  failed=['EV-04']` — "page 9 does not exist in Reading (pages 1..1)" |
| T-05 | block 999 | `failed=['EV-06']` — "block(s) [999] do not exist … (it has 35 blocks)" |
| T-06 | box `[10,10,9999,20]` | `failed=['EV-07', 'EV-08']` — "lies outside the page (595.3 x 841.9 pt)" |
| T-07 | box moved 30 pt left / 40 pt up (inside the page) | `failed=['EV-08']` — "differs from the Reading block box" |
| T-08 | quote changed to `£999.99` | `failed=['EV-09', 'EV-13']` — "the quote … is not in the text of the cited block(s)" |
| T-09 | reference names `doc_000000000000` | `failed=['EV-01']` |

Each prints `[PASS] T-.. (checks 4/4)`. **Manual variant (you edit a file):**
```powershell
(Get-Content "$O\b_interpretation.json" -Raw -Encoding UTF8) -replace '"quote": "PO-2015-140148"', '"quote": "PO-0000-000000"' | Set-Content "$O\b_interp_quote.json" -Encoding UTF8
python $EV --reading-json "$O\b_reading.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interp_quote.json" --summary | Select-String "invalid_reference|FAILED|summary:"
"EXIT CODE: $LASTEXITCODE"
```
Expected: `document_reference` and `po_number` are `invalid_reference` with `FAILED EV-09 the quote 'PO-0000-000000' is not in the text of the cited block(s)` and `FAILED EV-13 …`; `summary: 28 records; evidence_status {'location_verified': 22, 'invalid_reference': 2, 'not_required': 4}; … failed checks {'EV-09': 2, 'EV-13': 2, 'EV-15': 2}`; exit `0`. (EV-15 also fails because you changed Interpretation's copy only: the reference was "not preserved".)
**PASS if** each damage gives exactly the failure listed and **only** the damaged records are invalid. **Visual proof:** B-12 (V-1).

### B-7. Version mismatch
**Purpose:** a reference naming a version that is not the evidence's version is invalid.
```powershell
python $RUN --only T-01 | Select-String "^\[|actual|EV-03"
(Get-Content "$O\b_interpretation.json" -Raw -Encoding UTF8) -replace '"document_version": null', '"document_version": "2"' | Set-Content "$O\b_interp_version2.json" -Encoding UTF8
python $EV --reading-json "$O\b_reading.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interp_version2.json" --summary | Select-Object -Last 2
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** T-01 `[PASS] T-01 … (checks 4/4)` with `failed=['EV-03']` — "the reference names version '2'; the evidence is bound to application version None and digest d4176f78…". Manual variant: `summary: 28 records; evidence_status {'invalid_reference': 24, 'not_required': 4}; … failed checks {'EV-03': 27, 'EV-15': 24}`.
**Also (wrong digest recorded in Reading, checked against the real file):**
```powershell
(Get-Content "$O\b_reading.json" -Raw -Encoding UTF8) -replace '"intake_content_sha256": "[0-9a-f]{64}"', '"intake_content_sha256": "0000000000000000000000000000000000000000000000000000000000000000"' | Set-Content "$O\b_reading_wrongdigest.json" -Encoding UTF8
python $EV --reading-json "$O\b_reading_wrongdigest.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interpretation.json" --source-pdf "$P\demo_B_purchase_order.pdf" --summary | Select-String "file check|IC-3|summary:"
```
Expected: `IC-3 fail …`, `failed checks {'EV-02': 27}`. **PASS if** as shown. **Negative case:** these are the negatives.

### B-8. Missing evidence; ambiguous value with a valid location
```powershell
python $RUN --only T-13 | Select-String "^\[|actual|expected"
python $RUN --only T-14 | Select-String "^\[|actual|expected"
```
**Expected T-13:** the `carrier` reference is removed in both stages (value `United Package` stays extracted) → `evidence_status=missing_evidence precision=none references=[]`, `[PASS] T-13 … (checks 3/3)`: nothing invented (no box, no quote), identity kept. **Expected T-14:** the real `currency` of demo B → `value_status={'extraction_state': 'ambiguous', 'interpretation_status': 'ambiguous'} evidence_status=location_verified interpreted_value=None`: **the two statuses are independent**.
**PASS if** both `[PASS]`. **Negative case:** T-13 *is* the negative of B-2.

### B-9. Item rows and cells: identity preserved, and broken identity detected
```powershell
python $RUN --only T-17 | Select-String "^\[|actual"
python $RUN --only T-18 | Select-String "^\[|actual"
```
**Expected:** T-17 (Interpretation's row renamed `p1_t1_r99`): `item/p1_t1/p1_t1_r99/col_quantity evidence_status=invalid_reference failed=['EV-14', 'EV-15', 'EV-16']: row 'p1_t1_r99' / column 'col_quantity' not found in Extraction`; row `r2` untouched. T-18 (first row's page changed to 2): `failed=['EV-16']: the cell's reference is on page 1 but its row is on page 2`.
**PASS if** both `[PASS]`. (Multi-page behaviour is covered by the automated tests, test matrix section C.)

### B-10. Interpretation preservation
```powershell
python $RUN --only T-15 | Select-String "^\[|actual"
python $RUN --only T-16 | Select-String "^\[|actual"
```
**Expected:** T-15 (one space added to Interpretation's quote): `failed=['EV-15']: Interpretation's reference list differs from Extraction's: the reference was not preserved`. T-16 (Interpretation's raw value changed to `£999.99`): `failed=['EV-13', 'EV-14']`. **PASS if** both `[PASS]`.

### B-11. Unsupported, scanned and rotated pages
```powershell
python $RUN --only T-19 | Select-String "^\[|actual"
python $RUN --only T-20 | Select-String "^\[|actual|annotated"
python $RUN --only T-27 | Select-String "^\[|actual|annotated|given"
```
**Expected:** T-19 (**simulated**: Reading copy says `likely_scanned`; no OCR exists) → `location_partially_verified`, `EV-05` unavailable, OI-14, nothing fails. T-20 (**simulated**: Reading copy says rotation 90) → `location_partially_verified`, `EV-11` unavailable (OI-25), `0 boxes drawn`, `skipped: ["page 1: rotation 90: … (OI-25), nothing drawn"]`. **T-27 is REAL**: it writes a rotated copy of demo B (`…\evidence_demo\T-27_demo_B_rotated90.pdf`, original untouched), runs the whole chain on it → `Reading rotation 90`, 24 records `location_partially_verified` (27 × `EV-11` unavailable), none invalid, **0 boxes drawn**, the limitation reported.
**Files / inspect (MANUAL-ONLY):** `Invoke-Item "ragab_nlp\evaluation\results\evidence_demo\T-27_demo_B_rotated90_annotated.pdf"` — the page has **no** highlight (only the legend page explains the colours). Also `T-21` (a reference spanning two blocks → `EV-12` unavailable, partially verified), `T-10` (a `word`-level precision claim is **not** accepted as proof → `EV-10` unavailable), `T-11`/`T-12` (quote or box missing → partially verified).
**PASS if** each prints `[PASS]` and no highlight is drawn on the rotated page.

### B-12. Visual inspection (what is drawn, what is not)
```powershell
python $RUN --only V-1 | Select-String "^\[|given|actual"
python $RUN --only V-2 | Select-String "^\[|actual"
python $RUN --only V-4 | Select-String "^\[|actual|expected"
```
**Expected:** V-1 — `total_value`'s box moved (invalid, EV-08): **12** boxes drawn versus **13** for the valid document, and no box is labelled `total_value`. V-2 — the box holding the ambiguous currency is labelled `total_value, currency?` (the `?`); a box is dashed only when every value in it is unconfirmed. V-4 — every demo PDF is byte-identical to the digest stored in `demo_expected.json`.
**Files (MANUAL-ONLY):** compare `Invoke-Item "ragab_nlp\evaluation\results\evidence_demo\V-all_valid_annotated.pdf"` with `Invoke-Item "ragab_nlp\evaluation\results\evidence_demo\V-invalid_box_not_drawn_annotated.pdf"`: the totals line has a box in the first and **none** in the second.
**PASS if** as shown. **Remember:** the visual output is a review aid, not authoritative evidence.

### B-13. Safe ML refusal
```powershell
python $RUN --only E-D | Select-String "^\[|actual|expected"
python $EV --pdf "$P\demo_D_safe_refusal.pdf" --summary | Select-String "not_evidenced"
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** `Understanding unresolved (ml_probability_below_threshold; best guess invoice p=0.2501 < threshold 0.26)`; `Evidence not_evidenced …`; `[PASS] E-D … (checks 3/3)`; the CLI exits **1**. No record, empty index, the document still identified by its digest. **PASS if** as shown.

### B-14. Deterministic evidence ids
```powershell
python $EV --pdf "$P\demo_B_purchase_order.pdf" --out "$O\run1.json" --summary | Out-Null
python $EV --pdf "$P\demo_B_purchase_order.pdf" --out "$O\run2.json" --summary | Out-Null
"identical: " + ((Get-FileHash "$O\run1.json").Hash -eq (Get-FileHash "$O\run2.json").Hash)
python $RUN --only T-24 | Select-String "^\[|actual"
```
**Expected:** `identical: True` (two runs produce byte-identical files: no timestamps); T-24 `second run identical: True; ids in this result 28; example ev_f341fb37b3277804`, `same document with another recorded digest shares 0 ids`. **PASS if** `True` and 0 shared ids.

### B-15. Comparison-ready lookup (no comparison is made)
```powershell
python $RUN --only T-25 | Select-String "^\[|actual"
python $RUN --only T-26 | Select-String "^\[|actual|expected"
```
**Expected:** T-25 — `resolve(ev_f341fb37b3277804)` with the right digest → `resolved (header/total_value, pages [1], location_verified)`; with another digest → `version_mismatch` (**no record returned**, never switched); unknown id → `not_found`. T-26 — two ids from two different documents (`doc_8a9981a38ba8`, `doc_d4176f787a17`), each resolves to **its own** document, digest, field and location; **no** comparison, finding, match or approval key exists. **PASS if** both `[PASS]`.

### B-16. Safety of the commands themselves
```powershell
python $EV --summary
"EXIT CODE: $LASTEXITCODE"
python $EV --reading-json "$O\b_extraction.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_extraction.json" --summary
"EXIT CODE: $LASTEXITCODE"
python $EV --reading-json "$O\nofile.json" --extraction-json "$O\b_extraction.json" --interpretation-json "$O\b_interpretation.json" --summary
"EXIT CODE: $LASTEXITCODE"
python $EV --pdf "$P\demo_B_purchase_order.pdf" --models-dir "$O\no_models" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected (all exit 2, no traceback):** `error: give --pdf, or all of --reading-json, --extraction-json and --interpretation-json`; `ERROR: Evidence needs the interpretation result (stage == 'interpretation'); got 'extraction'`; `ERROR: cannot read the Reading file '…nofile.json': FileNotFoundError …`; `ERROR: The primary ML document-type classifier is not available … NOT used instead`. **PASS if** each exits 2 with a one-line error.

---

## PART C — Automated tests and the whole demo

```powershell
python -m pytest ragab_nlp\tests\evidence -q -p no:cacheprovider          # Stage 06: 108 tests
python -m pytest ragab_nlp\tests -q -p no:cacheprovider                    # whole project (takes about 50 seconds)
python $RUN                                                                 # 37 scenarios
python $WALK                                                                # six stages
```
**Expected:** `108 passed`; `792 passed` (the earlier 684 are unchanged, +108 new); `RESULT: 37/37 scenarios PASS (183/183 checks)`; `AUTOMATIC CHECKS: PASS (71/71)`. The demo writes `evidence_demo_report.md` and `.json` to `ragab_nlp\evaluation\results\evidence_demo\`.
**PASS if** all four match. These numbers were produced by the assistant on 2026-11-29.

---

## 5. Your results sheet and checklist (deliberately UNTICKED)

Mark PASS or FAIL yourself.

| Test | What | Result | Date / note |
|---|---|---|---|
| A-0 | one command, six stages, report | | |
| A-1 | Intake (local validation) | | |
| A-2 | Reading | | |
| A-3 | Understanding (ML) | | |
| A-4 | Extraction | | |
| A-5 | Interpretation | | |
| A-6 | Evidence | | |
| B-1 | invoice headers | | |
| B-2 | purchase order headers, item rows | | |
| B-3 | packing slip | | |
| B-4 | ambiguous cells → missing_evidence | | |
| B-5 | source-digest mismatch | | |
| B-6 | invalid references | | |
| B-7 | version mismatch / wrong digest | | |
| B-8 | missing evidence; ambiguous + valid location | | |
| B-9 | row / cell identity | | |
| B-10 | Interpretation preservation | | |
| B-11 | scanned / rotated limitations | | |
| B-12 | visual inspection | | |
| B-13 | safe ML refusal | | |
| B-14 | deterministic ids | | |
| B-15 | comparison-ready lookup | | |
| B-16 | clear errors | | |
| C | automated tests (108 / 792) and demo (37/37) | | |

Final checklist — tick only after you have run and inspected:
- [ ] Stage 1 Intake manually verified
- [ ] Stage 2 Reading manually verified
- [ ] Stage 3 Understanding (ML) manually verified
- [ ] Stage 4 Extraction manually verified
- [ ] Stage 5 Interpretation manually verified
- [ ] Stage 6 Evidence manually verified
- [ ] The same PDF was used throughout; its SHA-256 is identical in stages 1, 2 and 6
- [ ] I looked at the annotated PDFs: highlighted blocks contain the values named in their labels; ambiguous values are marked `?`
- [ ] I understand that `location_verified` means location support only, never truth or approval

Status of manual acceptance: **pending**. The assistant has not ticked anything.

---

## 6. If something goes wrong

| Symptom | Cause / what to do |
|---|---|
| `python` not found | Python not installed or not on the PATH. Stop and tell me. |
| `ERROR: The primary ML document-type classifier is not available …` | The trained model is missing. This is deliberate (no rules fallback). Tell me; do not edit files. |
| `€` / `£` shown as `?` | Re-run the second setup line (`[Console]::OutputEncoding …`). Checks are unaffected. |
| Red `NativeCommandError` text after an `ERROR:` line | PowerShell decoration for a program that printed to its error channel; read the `ERROR:` message and the exit code. |
| `Invoke-Item` opens nothing | Open the file by double-clicking it in File Explorer; the paths are given in full. |
| A test FAILS | Keep the command, the full output and the test id. Do not change code. |
| `EXIT CODE: -1` after a command piped into `Select-Object -First N` | PowerShell closed the pipe early; not a failure. The commands in this guide use `Select-String` / `-Last` so the code is true. |

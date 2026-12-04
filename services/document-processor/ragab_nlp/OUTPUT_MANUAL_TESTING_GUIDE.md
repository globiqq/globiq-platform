# Stage 07 Output — Manual Testing Guide (for beginners)

**Status: Implemented — Pending Manual MVP Acceptance.** Nothing in this guide has been run *by you* yet. Every PowerShell block below (except those marked **MANUAL-ONLY**, which open a window) was run by the assistant on 2026-12-04, all together in one fresh Windows PowerShell session, and the outputs quoted are the ones that came back (one block, F-15, had a wrong expectation in that run; it was corrected and that block was re-run on its own). Your job is to run them yourself and tick PASS or FAIL. Only your results can move Stage 07 to "accepted"; the assistant's own PASS lines are **not** manual verification. Stage 06 is also still pending **your** manual acceptance; running this guide does not change that.

All documents are **SYNTHETIC** (generated; copied from the project dataset). A PASS proves that Stage 07 follows its written rules on those documents. It says **nothing** about accuracy on real documents.

Related: [`OUTPUT_CONTRACT.md`](OUTPUT_CONTRACT.md) (what the result contains) · [`OUTPUT_IMPLEMENTATION.md`](OUTPUT_IMPLEMENTATION.md) · [`OUTPUT_TEST_MATRIX.md`](OUTPUT_TEST_MATRIX.md) · [`OUTPUT_MVP_CLOSURE.md`](OUTPUT_MVP_CLOSURE.md) · [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md)

---

## 0. Before you start

### 0.1 What is Stage 07, in plain words?
By Stage 06 every value found in a PDF has a *raw text*, an *interpreted value* (for example `£720.60 → 720.60`), a note on how sure we are, and a checked *source location* with an *evidence id*. Those facts sit in six different files. **Stage 07 Output gathers them into ONE complete JSON file per document** (`07_output.json`), writes a readable summary *from that JSON* (`07_output_summary.md`), and lists the existing Stage 06 report and annotated PDF. It copies facts; it never changes, merges, corrects or invents a value, and it runs its own consistency checks across the stages.

Important: Output says **what was processed and what each earlier stage said**. It never says a value is **true**, **correct**, **approved** or **matched**. A human still decides that. **"Processed" is not "approved".** Output makes no comparison, no finding and no human review, and it is **not** the Backend contract.

### 0.2 Words you will see
| Word | Meaning |
|---|---|
| **processing outcome** | `processed`, `partial`, `not_processed`, `failed` or `rejected_inputs` — what happened to the *document*, not whether it is right |
| **source binding** | whether the PDF file was re-hashed and matches the recorded fingerprint (`bound_and_rechecked`) or not (`bound_not_rechecked`, `digest_mismatch`, `no_digest`) |
| **native stage statuses** | the six earlier stages' own status words, copied unchanged (`accepted`, `completed`, `understood`, `extracted`, `interpreted`, `evidenced` …) |
| **candidate** | one found value: a header field, one of several conflicting field lines, or one item-table cell |
| **raw value / interpreted value** | the text exactly as printed / the typed value Stage 05 derived. They are never merged |
| **value status vs evidence status** | what the stages say about the *value* (`interpreted`, `ambiguous`, `not_present` …) vs about the *location* (`location_verified`, `missing_evidence` …). Two separate things |
| **evidence id** | `ev_` + 16 characters from Stage 06 — names *which file*, *which field/cell*. Output copies it and never creates one |
| **output_id** | `out_` + 16 characters: a fingerprint of everything Output delivered (not an approval, not a Backend id) |
| **block-level** | a highlight is the **whole text block** that contains the value, never the value itself |
| **`?` in the summary** | the value is ambiguous, invalid or unsupported (or has an ambiguous currency): **not confirmed** |
| **exit code** | `0` fine · `1` it ran but refused / found a problem · `2` it could not run (error message printed) |
| **PASS / FAIL** | PASS = the actual result equals the expected result written here. FAIL = anything else |

### 0.3 The five processing outcomes
| Outcome | Meaning | Candidates |
|---|---|---|
| `processed` | every stage normal, no page excluded. **Not** approval | delivered |
| `partial` | delivered, but a page failed / needs OCR / was not processed (listed) | delivered |
| `not_processed` | safe refusal (document type unresolved or unsupported) | **none** |
| `failed` | Intake rejected the file, a stage failed, a status is unknown, or an Output check failed | **none** |
| `rejected_inputs` | the results are not one document, or the offered PDF is not the one that was read | **withheld** |

### 0.4 Open PowerShell and set up (do this once per window)
Open **Windows PowerShell** (Start menu → type `PowerShell`). Paste, line by line:

```powershell
Set-Location "d:\منهج\year 4\graduation project"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$P    = "ragab_nlp\evaluation\manual_review\demo_pdfs"
$O    = "ragab_nlp\evaluation\results\output_manual"
$OUTS = "ragab_nlp\output\output_stage.py"
$RUN  = "ragab_nlp\evaluation\manual_review\run_output_demo.py"
$WALK = "ragab_nlp\evaluation\manual_review\run_seven_stage_walkthrough.py"
$W    = "ragab_nlp\evaluation\results\seven_stage_walkthrough\demo_B_purchase_order"
New-Item -ItemType Directory -Force $O | Out-Null
python --version
```
* Line 1 goes to the project folder (every command is written to be run from there). Line 2 makes the screen show `£` and accents (if it looks broken, the checks still work; only the display is off).
* Lines 3–8 are shortcuts: `$P` the demo PDFs, `$O` a folder for **your** test outputs, `$OUTS` the Output program, `$RUN` the 29-scenario demo runner, `$WALK` the seven-stage walkthrough, `$W` the folder the walkthrough writes for demo B. **Define them again in every new PowerShell window.**
* The last line should print `Python 3.x`.
* **Harmless messages:** `Consider using the pymupdf_layout package…` (ignore). When a command prints an `ERROR:` line on purpose (the negative tests), PowerShell may also print red `NativeCommandError` text — that is only PowerShell decorating the message; judge by the message and by the exit code line.
* Never use `Select-Object -First N` on a command whose exit code you want to read: it closes the pipe early and the exit code becomes `-1`. The commands below avoid it.

### 0.5 How to record a result
For each test write PASS or FAIL in the results sheet at the end (Part C). If something FAILS, keep the command, the full screen output and the test id.

### 0.6 The PDFs
| File | What it is |
|---|---|
| `demo_B_purchase_order.pdf` | **The main walkthrough PDF**: purchase order, 1 page, 2 item rows, an ambiguous `£` |
| `demo_A1_invoice.pdf`, `demo_A2_invoice.pdf` | Invoices (French / second layout) |
| `demo_C1_packing_slip.pdf` | Packing slip |
| `demo_C2_packing_slip_wrapped.pdf` | Packing slip whose rows 4 and 5 wrap onto two lines (their description and unit cells are **ambiguous**, with no source reference) |
| `demo_D_safe_refusal.pdf` | A document the classifier must **refuse** (type unresolved) |

They are copies of synthetic dataset documents. The originals are never modified (test F-15 proves it).

---

## 1. Quick path (about 5 minutes)

```powershell
# 1. ONE command: the same PDF through all seven stages, with a combined report
python $WALK
"EXIT CODE: $LASTEXITCODE"

# 2. All 29 Stage 07 demo scenarios (positive, damaged and negative cases)
python $RUN
"EXIT CODE: $LASTEXITCODE"

# 3. The Stage 07 automated tests (138 tests)
python -m pytest ragab_nlp\tests\output -q -p no:cacheprovider
```
Expected: step 1 ends with `AUTOMATIC CHECKS: PASS (102/102)` and `EXIT CODE: 0`; step 2 ends with `STAGE 07 OUTPUT DEMO: 29/29 scenarios PASS, 159/159 checks   -> PASS` and `EXIT CODE: 0`; step 3 ends with `138 passed`. Then do Parts A and B — that is what makes it *your* verification.

---

## PART A — The seven-stage walkthrough (same PDF for every stage)

**Goal:** show the whole pipeline PDF → Intake → Reading → Understanding (ML) → Extraction → Interpretation → Evidence → Output at the graduation discussion, and let you verify each stage's actual result yourself. The PDF is always `demo_B_purchase_order.pdf` (SHA-256 `d4176f787a17b3fc…`).

### A-0. ONE command for all seven stages + combined report

**Input fixture:** `demo_B_purchase_order.pdf`
```powershell
python $WALK
"EXIT CODE: $LASTEXITCODE"
```
**Expected terminal result** — seven sections `STAGE 1 … STAGE 7`, each marked `[PASS]` and showing that stage's **actual result**, its checks and its negative scenarios, then:
```
SEVEN-STAGE RESULT for ragab_nlp\evaluation\manual_review\demo_pdfs\demo_B_purchase_order.pdf  (SHA-256 d4176f787a17b3fc...)
  Stage 1 Intake (local PDF validation only)        PASS   checks 6/6   negative scenarios 4/4
  Stage 2 Reading                                   PASS   checks 11/11   negative scenarios 2/2
  Stage 3 Understanding (active ML classifier)      PASS   checks 8/8   negative scenarios 2/2
  Stage 4 Extraction                                PASS   checks 9/9   negative scenarios 1/1
  Stage 5 Interpretation                            PASS   checks 8/8   negative scenarios 2/2
  Stage 6 Evidence                                  PASS   checks 12/12   negative scenarios 6/6
  Stage 7 Output                                    PASS   checks 24/24   negative scenarios 7/7
  AUTOMATIC CHECKS: PASS (102/102)   model tfidf-logreg-378bf20cb5e6, threshold 0.26   Output: processed   out_bb87125074cf954a
  MANUAL VERIFICATION: NOT recorded. ...
  Stage 07 status: Implemented - Pending Manual MVP Acceptance (Stage 06 is also still pending the owner's manual acceptance).
EXIT CODE: 0
```
**Expected files** (folder `ragab_nlp\evaluation\results\seven_stage_walkthrough\demo_B_purchase_order\`)
```
01_intake.json                      02_reading.json                  02_reading_blocks_annotated.pdf
03_understanding.json               03_understanding_visual\report.html + overlay_p1.png
04_extraction.json                  04_extraction_annotated.pdf
05_interpretation.json              05_interpretation_annotated.pdf
06_evidence.json                    06_evidence_visual\evidence_report.html + demo_B_purchase_order_evidence_annotated.pdf
07_output.json                      07_output_summary.md          <- NEW: Stage 07
seven_stage_report.html / .md / .json   (the combined report; its manual checklist is deliberately UNTICKED)
```
**Inspect** — list the files, then open the combined report (**MANUAL-ONLY**, opens your browser):
```powershell
Get-ChildItem $W | Select-Object Name
```
```powershell
# MANUAL-ONLY
Invoke-Item "$W\seven_stage_report.html"
```
**PASS if** the exit code is `0`, all seven stages say PASS, `AUTOMATIC CHECKS: PASS (102/102)`, `Output: processed`, the files above exist, and the report's checklist boxes are **empty**. **FAIL if** any stage says FAIL, the exit code is not `0`, or a file is missing.
**Note:** the `output_id` in the last line and the 28 evidence ids are the same every time you run this (deterministic).

### A-1 … A-7. Each stage alone (to see its own actual result)

The combined run already printed every stage. To look at **one** stage again, or to run its own command line:

| Stage | Show only this stage from the walkthrough | The stage's own command (run from the project folder) |
|---|---|---|
| 1 Intake (local validation) | `python $WALK --stage 1` | *(no command line for a local file; the walkthrough calls Intake's file checks)* |
| 2 Reading | `python $WALK --stage 2` | `python ragab_nlp\reading\reading_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary` |
| 3 Understanding (ML) | `python $WALK --stage 3` | `python ragab_nlp\understanding\pipeline.py --pdf "$P\demo_B_purchase_order.pdf" --summary` |
| 4 Extraction | `python $WALK --stage 4` | `python ragab_nlp\extraction\extraction_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary` |
| 5 Interpretation | `python $WALK --stage 5` | `python ragab_nlp\interpretation\interpretation_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary` |
| 6 Evidence | `python $WALK --stage 6` | `python ragab_nlp\evidence\evidence_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary` |
| **7 Output** | `python $WALK --stage 7` | `python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --summary` (test F-01) |

```powershell
python $WALK --stage 2
"EXIT CODE: $LASTEXITCODE"
python ragab_nlp\reading\reading_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
python ragab_nlp\understanding\pipeline.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
python ragab_nlp\extraction\extraction_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
python ragab_nlp\interpretation\interpretation_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
python ragab_nlp\evidence\evidence_stage.py --pdf "$P\demo_B_purchase_order.pdf" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** each prints that stage's own summary for document `doc_d4176f787a17` with exit code `0`: Reading `status=completed pages=1`; Understanding `purchase_order` with the uncalibrated score `0.605`; Extraction `extracted`; Interpretation `interpreted`; Evidence `evidenced` with `summary: 28 records; evidence_status {'location_verified': 24, 'not_required': 4}`.
**Inspect:** in what the stages print, find `total_value` (raw `£720.60`, interpreted `720.60`) and `currency` (`£`, **ambiguous**). You will find the same facts again in Stage 7 (test F-04).
**PASS if** every command exits `0` and shows the values above. **FAIL if** an exit code is not `0` or a value differs.

### A-8. Two more paths through all seven stages (negative scenarios)

```powershell
# the safe ML refusal path: the document must be refused, safely, at every stage
python $WALK --pdf "$P\demo_D_safe_refusal.pdf"
"EXIT CODE: $LASTEXITCODE"
# a file that is not a PDF: the walkthrough must stop after Stage 1, and Output must report it
Set-Content -Path "$O\fake.pdf" -Value "this is not a pdf"
python $WALK --pdf "$O\fake.pdf"
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** the first shows Understanding `status : unresolved` (best guess `invoice`, score below `0.26`), Extraction `type_unresolved`, Interpretation `not_interpreted`, Evidence `not_evidenced`, Output `outcome : not_processed`, `candidates : 0`, `issue [warning] TYPE_UNRESOLVED`, `Stage 7 Output PASS checks 16/16 negative scenarios 5/5`, `AUTOMATIC CHECKS: PASS (61/61)` and exit code **0** (the refusal *is* the correct behaviour; the checks verify it). The second prints `STAGE 1 … [FAIL]` and `REJECTED by Intake's file checks: ('not_a_pdf', …)` (Stage 1 is marked FAIL because the file is rightly rejected — that is the correct finding for a non-PDF), then Stage 7 `outcome failed: Intake rejected the file (not_a_pdf): nothing was read`, `The walkthrough stops after Intake`, and exit code **1**.
**PASS if** as described. **FAIL if** a refused document shows any candidate, or the fake file is not rejected.

---

## PART B — Stage 07 features, one by one

Every test below gives: **input fixture · command · expected terminal output · expected files · what to inspect · PASS/FAIL · a negative scenario**. Run Part A's A-0 first (some tests read the walkthrough folder `$W`).

### F-01 — One complete canonical JSON + a readable summary per input
**Input fixture:** `demo_B_purchase_order.pdf`
```powershell
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --report-dir "$O\B\06_evidence_visual" --out "$O\B\07_output.json" --summary-out "$O\B\07_output_summary.md" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected terminal output** (a Markdown summary; key lines):
```
**Processing outcome: `processed`** - every stage reached its normal status. This is processing only: not approved, not commercially correct, not human-reviewed
- document id: `doc_d4176f787a17`   pages: 1   source binding: `bound_and_rechecked`
- method ml_tfidf_logreg, model `tfidf-logreg-378bf20cb5e6`; best class `purchase_order` with an UNCALIBRATED score 0.605 against the threshold 0.26
- candidates delivered: 28 (header 18, item cells 10 in 2 row(s))
- by evidence status: {'location_verified': 24, 'not_required': 4}
- candidates needing attention: 8   unmapped labels: 1 ...
| total_value | £720.60 | 720.60 ? | interpreted | location_verified | p1 b[31] | `ev_f341fb37b3277804` |
| currency | £ | - ? | ambiguous | location_verified | p1 b[31] | `ev_1595a81ce4b917d1` |
| OUT-V1 | pass | ... |   (OUT-V1 … OUT-V10: none says fail)
EXIT CODE: 0
```
**Expected files** (in `$O\B\`): `07_output.json`, `07_output_summary.md`, `06_evidence_visual\evidence_report.html`, `06_evidence_visual\demo_B_purchase_order_evidence_annotated.pdf`.
```powershell
Get-ChildItem -Recurse $O\B | Where-Object { -not $_.PSIsContainer } | Select-Object Name, Length
```
**Inspect:** the first line says *processed* and, in the same line, *not approved*. A `?` follows `720.60` and `-` (the ambiguous currency). Every candidate has an `ev_…` id. The check table has ten rows (OUT-V1 … OUT-V10).
**PASS if** exit `0`, outcome `processed`, 28 candidates, counts `24 / 4`, the four files exist. **FAIL if** the outcome is anything else, counts differ, or a file is missing.
**Negative:** F-08 (refusal), F-09 (non-PDF), F-10, F-11.

### F-02 — The JSON has the documented structure and keeps the native stage statuses
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$j.schema | Format-List name, version, provisional
$j.output_status | Format-List processing_outcome, source_binding, human_review
$j.output_status.stage_statuses | Format-List
$j.attention | Format-List candidates, header_candidates, item_cells, item_rows, unmapped_labels
$j.attention.by_evidence_status
($j.PSObject.Properties.Name) -join ", "
```
**Expected:** `name : globiq.document_output`, `version : out-0.1`, `provisional : True`; `processing_outcome : processed`, `source_binding : bound_and_rechecked`, `human_review :` (empty = null); the six statuses `accepted / completed / understood / extracted / interpreted / evidenced`; `candidates : 28`, `header_candidates : 18`, `item_cells : 10`, `item_rows : 2`, `unmapped_labels : 1`; evidence counts `24` and `4`; and the key list `schema, output_id, output_status, document, source_identity, application_supplied, classification, pages, reading_summary, header_fields, item_tables, not_covered, interpretation_context, attention, consistency_checks, errors, artifacts, stage_versions, semantics`.
**Inspect:** there is **no** key called `success`, `approved`, `match`, `findings`, `comparison` or `eligible` anywhere (F-12 searches for them). `human_review` is empty.
**PASS if** all values equal the above. **FAIL if** a key is missing, a status differs, or any forbidden word is a key.

### F-03 — Document identity: the digest, the document id, the evidence ids
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$j.document.document_id
$j.source_identity.source_digest.value
(Get-FileHash "$P\demo_B_purchase_order.pdf" -Algorithm SHA256).Hash.ToLower()
$j.source_identity.evidence_source_version
"application_document_version: [" + $j.source_identity.application_document_version + "]"
$j.output_id
($j.header_fields | Select-Object -First 3 | ForEach-Object { $_.evidence_id + "  " + $_.target.path }) -join "`n"
```
**Expected:** `doc_d4176f787a17`; two identical lines `d4176f787a17b3fc59afcadbdc64569dfd4c802b29407cd58a2a01cb97c0ccd2` (the file's own fingerprint); `sha256:d4176f78…ccd2`; `application_document_version: []` (null — never invented); `out_bb87125074cf954a`; three lines such as `ev_4bd97407da459f5b  header/document_reference`.
**Inspect:** the digest in the JSON equals the one PowerShell computes from the PDF. Open `06_evidence.json` in `$W` and find the same `ev_4bd97407da459f5b` — Output copied it, it did not create it.
**PASS if** the two digests are identical and the id lines match. **FAIL if** the digests differ, the application version is not empty, or the ids differ from Stage 06's.
**Negative:** F-10.

### F-04 — Raw value, interpreted value and an ambiguous value stay separate
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$t = $j.header_fields | Where-Object { $_.target.field_id -eq "total_value" }
"total_value: raw=[$($t.raw_value)] interpreted=[$($t.interpreted.value)] status=$($t.interpreted.status) evidence=$($t.evidence.evidence_status) precision=$($t.evidence.location_precision)"
$t.interpreted.currency | Format-List
$c = $j.header_fields | Where-Object { $_.target.field_id -eq "currency" }
"currency: raw=[$($c.raw_value)] interpreted=[$($c.interpreted.value)] value status=$($c.value_status.interpretation_status) evidence=$($c.evidence.evidence_status)"
($c.uncertainty | ForEach-Object { $_.code + ": " + $_.detail })
($j.attention.needs_attention | ForEach-Object { $_.target_path }) -join ", "
```
**Expected:**
```
total_value: raw=[£720.60] interpreted=[720.60] status=interpreted evidence=location_verified precision=block
status  : ambiguous
code    :
symbol  : £
rule_id : INT-C3
reason  : the bare symbol '£' does not establish a currency (no code or name is printed)
currency: raw=[£] interpreted=[] value status=ambiguous evidence=location_verified
CURRENCY_AMBIGUOUS: the bare symbol '£' does not establish a currency (no code or name is printed)
header/subtotal, header/tax_amount, header/total_value, header/currency, item/p1_t1/…/col_unit_price, …
```
**Inspect:** raw `£720.60` and interpreted `720.60` are **both** kept. The currency has **no code** (`GBP` is never invented from `£`). The currency is *ambiguous* and its location is *verified* — two different facts. The ambiguous currency is on the attention list.
**PASS if** all values match. **FAIL if** the currency shows a code, the raw value is lost, or the ambiguous currency is missing from the attention list.
**Negative:** none needed here; F-11 shows the opposite (a valid value with an *invalid* location).

### F-05 — Missing is not zero; unmapped labels and coverage are listed, not hidden
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$j.header_fields | Where-Object { $_.extraction_state -eq "not_present" } | ForEach-Object { "{0,-18} raw=[{1}] interpreted=[{2}] evidence={3} navigation={4}" -f $_.target.field_id, $_.raw_value, $_.interpreted.value, $_.evidence.evidence_status, $_.navigation.available }
$j.not_covered.unmapped_candidates | ForEach-Object { "unmapped: " + $_.label_quote + " = " + ($_.value_raw -replace "`n", " ") }
$j.not_covered.coverage.not_covered_note
($j.errors | ForEach-Object { $_.severity + " " + $_.code }) -join "; "
```
**Expected:** four lines (`freight_charge`, `total_before_tax`, `total_after_tax`, `incoterms`) each with `raw=[] interpreted=[] evidence=not_required navigation=False`; `unmapped: REQUESTED BY = Anne Dodsworth`; `fields not listed here are not covered for this type: no state is claimed`; `info APPLICATION_VERSION_NOT_SUPPLIED; info UNMAPPED_LABEL`.
**Inspect:** an absent value is empty (null), **never `0` and never `""`**; it has no box and no navigation. "Not covered" is a note, not a field state.
**PASS if** as above. **FAIL if** an absent field shows `0`, has a box, or `REQUESTED BY` disappears.

### F-06 — Table, row, column and cell identity (including an uncatalogued column)
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$j.item_tables[0].rows | ForEach-Object { $r = $_; $_.cells | ForEach-Object { "{0,-10} {1,-16} catalogued={2,-5} raw={3,-24} {4}" -f $r.row_id, $_.target.column_id, $_.target.catalogued, $_.raw_value, $_.evidence_id } }
"rows: " + $j.item_tables[0].rows.Count + "   cells: " + $j.attention.item_cells
```
**Expected:** ten lines, for example `p1_t1_r1   col_item_code     catalogued=True  raw=019 …`, `p1_t1_r1   col_quantity      catalogued=True  raw=44 …`, `p1_t1_r1   col_amount        catalogued=False raw=£319.88 …`; then `rows: 2   cells: 10`.
**Inspect:** `col_amount` has **no catalogue field**, so `catalogued=False` and its only id is the column id; no catalogue id was invented.
**PASS if** 10 cells, 2 rows, and exactly the two `col_amount` cells are `catalogued=False`. **FAIL if** a cell is missing or a catalogue id was invented for `col_amount`.

### F-07 — Missing evidence is kept, with no invented location (demo C2)
**Input fixture:** `demo_C2_packing_slip_wrapped.pdf`
```powershell
python $OUTS --pdf "$P\demo_C2_packing_slip_wrapped.pdf" --out "$O\C2\07_output.json" --summary-out "$O\C2\07_output_summary.md"  | Out-Null
"EXIT CODE: $LASTEXITCODE"
$c2 = Get-Content "$O\C2\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$c2.attention.by_evidence_status
$c2.item_tables[0].rows | ForEach-Object { $_.cells } | Where-Object { $_.evidence.evidence_status -eq "missing_evidence" } | ForEach-Object { "{0,-42} state={1} interpreted=[{2}] navigation={3} references={4} box={5}" -f $_.target.path, $_.extraction_state, $_.interpreted.value, $_.navigation.available, $_.evidence.references.Count, ($_.evidence.PSObject.Properties.Name -contains "bbox") }
```
**Expected:** `EXIT CODE: 0`; evidence counts `location_verified 29`, `missing_evidence 4`, `not_required 5`; four lines (`…/p1_t1_r4/col_description`, `…/p1_t1_r4/col_unit`, `…/p1_t1_r5/col_description`, `…/p1_t1_r5/col_unit`) each `state=ambiguous interpreted=[] navigation=False references=0 box=False`.
**Inspect:** open `$O\C2\07_output_summary.md`: those four rows show `page context p1 (not evidence)` — the page is context, not a location. Outcome is still `processed` (processing is not judgement) but the four are on the attention list.
**PASS if** exactly four `missing_evidence` candidates with no reference and no navigation. **FAIL if** any of them has a box/quote, or one is silently dropped.

### F-08 — Safe refusal: nothing is claimed (demo D) — negative scenario
**Input fixture:** `demo_D_safe_refusal.pdf`
```powershell
python $OUTS --pdf "$P\demo_D_safe_refusal.pdf" --out "$O\D\07_output.json" --summary-out "$O\D\07_output_summary.md" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected terminal output (key lines):** `**Processing outcome: `not_processed`** - extraction status 'type_unresolved': document type unresolved. Safe refusal: no candidate is delivered`; `document type: `null`   status: `unresolved``; `best class `invoice` with an UNCALIBRATED score 0.2501 against the threshold 0.26`; `candidates delivered: 0`; `[warning] TYPE_UNRESOLVED`; table `extraction | type_unresolved`, `evidence | not_evidenced`; `EXIT CODE: 1`.
**Inspect:** the best guess (`invoice`, 0.2501) is shown **as a guess**, below the threshold; `document_type` is null; there is no candidate, no unmapped label, no rules fallback (the method is still `ml_tfidf_logreg`).
**PASS if** `not_processed`, 0 candidates, exit `1`. **FAIL if** any candidate appears, or `document_type` is `invoice`.

### F-09 — A file that is not a PDF — negative scenario
```powershell
python $OUTS --pdf "$O\fake.pdf" --out "$O\fake_07_output.json" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** `**Processing outcome: `failed`** - Intake rejected the file (not_a_pdf): nothing was read`; `[error] INTAKE_REJECTED (intake): not_a_pdf: no '%PDF-' header in the first 1024 bytes`; stage table shows `intake rejected` and `reading … not run`; `candidates delivered: 0`; `EXIT CODE: 1`. (Create the file first with the `Set-Content` line in A-8.)
**PASS if** `failed`, `INTAKE_REJECTED`, exit `1`. **FAIL if** anything is read or exit is not `1`.

### F-10 — Document version mismatch — negative scenario (MANDATORY)
The stage results of demo B, but the **PDF offered for re-hashing is a different file**.
```powershell
python $OUTS --reading-json "$W\02_reading.json" --understanding-json "$W\03_understanding.json" --extraction-json "$W\04_extraction.json" --interpretation-json "$W\05_interpretation.json" --evidence-json "$W\06_evidence.json" --intake-json "$W\01_intake.json" --source-pdf "$P\demo_A1_invoice.pdf" --out "$O\mismatch.json" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected (key lines):** `**Processing outcome: `rejected_inputs`** - the offered PDF file is not the document that was read (SHA-256 differs): candidates are withheld, evidence is never migrated to another file`; `source binding: `digest_mismatch``; `candidates delivered: 0`; `none delivered` (twice); `[error] SOURCE_DIGEST_MISMATCH (output): recorded d4176f78…; offered file 8a9981a3…`; `| OUT-V6 | fail |`; `EXIT CODE: 1`.
Now the same stage files with the **right** PDF:
```powershell
python $OUTS --reading-json "$W\02_reading.json" --understanding-json "$W\03_understanding.json" --extraction-json "$W\04_extraction.json" --interpretation-json "$W\05_interpretation.json" --evidence-json "$W\06_evidence.json" --intake-json "$W\01_intake.json" --source-pdf "$P\demo_B_purchase_order.pdf" --out "$O\right.json" --summary
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** `processed`, `bound_and_rechecked`, `candidates delivered: 28`, `EXIT CODE: 0`.
**Inspect:** both digests are shown in the mismatch file; the document's own digest stays `d4176f78…` (the evidence was **not** moved to the other file); no candidate is delivered.
**PASS if** the wrong PDF gives `rejected_inputs` with 0 candidates and exit `1`, and the right PDF gives `processed` and exit `0`. **FAIL if** the wrong PDF is accepted.

### F-11 — Invalid evidence reference — negative scenario (MANDATORY)
Damage the quote of `total_value` in **copies** of the Extraction and Interpretation files (the originals stay untouched), let Stage 06 re-validate, then run Output.
```powershell
New-Item -ItemType Directory -Force "$O\tamper" | Out-Null
foreach ($f in "04_extraction.json","05_interpretation.json") {
  (Get-Content "$W\$f" -Raw -Encoding UTF8) -replace '"quote": "[^"]*720\.60"','"quote": "999.99 (tampered)"' | Set-Content "$O\tamper\$f" -Encoding UTF8
}
(Select-String -Path "$O\tamper\05_interpretation.json" -Pattern "tampered").Count
python ragab_nlp\evidence\evidence_stage.py --reading-json "$W\02_reading.json" --extraction-json "$O\tamper\04_extraction.json" --interpretation-json "$O\tamper\05_interpretation.json" --out "$O\tamper\06_evidence.json" --summary
"EVIDENCE EXIT CODE: $LASTEXITCODE"
python $OUTS --reading-json "$W\02_reading.json" --understanding-json "$W\03_understanding.json" --extraction-json "$O\tamper\04_extraction.json" --interpretation-json "$O\tamper\05_interpretation.json" --evidence-json "$O\tamper\06_evidence.json" --out "$O\tamper\07_output.json" --summary
"OUTPUT EXIT CODE: $LASTEXITCODE"
$j = Get-Content "$O\tamper\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$x = $j.header_fields | Where-Object { $_.target.field_id -eq "total_value" }
$x.raw_value; $x.evidence.evidence_status; $x.navigation.available; $x.navigation.reason
($x.uncertainty | ForEach-Object { $_.code + ": " + $_.detail })
"original unchanged: " + ((Select-String -Path "$W\05_interpretation.json" -Pattern "tampered").Count -eq 0)
```
**Expected:** `4` (four damaged lines); Stage 06 prints `FAILED EV-09 the quote '999.99 (tampered)' is not in the text of the cited block(s)` and `FAILED EV-13 …` for **total_value and currency** (they share one reference) and `summary: 28 records; evidence_status {'location_verified': 22, 'invalid_reference': 2, 'not_required': 4}` and `EVIDENCE EXIT CODE: 0`; Output prints `by evidence status: {'invalid_reference': 2, 'location_verified': 22, 'not_required': 4}`, the two rows show `p1 b[31] (INVALID: not located)`, the check table has no `fail`, `OUTPUT EXIT CODE: 0`; then `£720.60`, `invalid_reference`, `False`, `invalid reference: no location is offered`, `EVIDENCE_INVALID_REFERENCE: failed checks: EV-09, EV-13`, and `original unchanged: True`.
**Inspect:** the *value* `£720.60` is kept, but its location is **invalid**, so no navigation is offered and it is flagged. The other 26 candidates are untouched. The document is still `processed` (one bad location does not fail it).
**PASS if** exactly the damaged candidates are `invalid_reference` with `navigation False`, and the originals are unchanged. **FAIL if** the damaged candidate is still `location_verified` or offers navigation.

### F-12 — No approval/comparison vocabulary; an Output edited after production is detected — negative scenarios
```powershell
"--- check the untouched file"
python $OUTS --check "$O\B\07_output.json"
"EXIT CODE: $LASTEXITCODE"
"--- vocabulary scan of the real file (expect 0 matches)"
(Select-String -Path "$O\B\07_output.json" -Pattern '"(approved|approval|match|matched|finding|findings|comparison|eligible|success|verdict)"' | Measure-Object).Count
"--- edit one value in a COPY, then check it"
(Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8) -replace '"raw_value": "PO-2015-140148"','"raw_value": "PO-2015-999999"' | Set-Content "$O\B\07_output_edited.json" -Encoding UTF8
python $OUTS --check "$O\B\07_output_edited.json"
"EXIT CODE: $LASTEXITCODE"
"--- inject an 'approved' key into another COPY, then check it"
(Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8) -replace '"human_review": null','"human_review": null, "approved": true' | Set-Content "$O\B\07_output_approved.json" -Encoding UTF8
python $OUTS --check "$O\B\07_output_approved.json"
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** untouched file: `CHK-1 … CHK-5 pass`, `CHECK RESULT: PASS (5 passed, 0 failed, 0 unavailable)`, exit `0`; scan count `0`; edited copy: `CHK-3 fail  output_id out_bb87125074cf954a differs from the content identity out_887af2112edc7b19: the document was changed after it was produced`, `CHECK RESULT: FAIL (4 passed, 1 failed, 0 unavailable)`, exit `1`; injected copy: `CHK-2 fail  forbidden keys: ['$.output_status.approved']` (and `CHK-3 fail`), `CHECK RESULT: FAIL`, exit `1`.
**PASS if** the untouched file passes and **both** damaged copies fail with exit `1`. **FAIL if** a damaged copy passes.

### F-13 — Application-supplied labels are echoed, never generated, and change no identity
```powershell
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --attempt-id "att-0001" --document-version-id "ver-0001" --processor-profile-revision "profile-r1" --out "$O\B\labels.json" | Out-Null
"EXIT CODE: $LASTEXITCODE"
$a = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$b = Get-Content "$O\B\labels.json" -Raw -Encoding UTF8 | ConvertFrom-Json
"default labels : " + (($a.application_supplied.PSObject.Properties | ForEach-Object { $_.Name + "=[" + $_.Value + "]" }) -join ", ")
"passed labels  : " + (($b.application_supplied.PSObject.Properties | ForEach-Object { $_.Name + "=[" + $_.Value + "]" }) -join ", ")
"output_id same : " + ($a.output_id -eq $b.output_id)
"digest same    : " + ($a.source_identity.source_digest.value -eq $b.source_identity.source_digest.value)
"first evidence id same: " + ($a.header_fields[0].evidence_id -eq $b.header_fields[0].evidence_id)
"application_document_version: [" + $b.source_identity.application_document_version + "]"
```
**Expected:** `default labels : attempt_id=[], document_version_id=[], processor_profile_revision=[]`; `passed labels : attempt_id=[att-0001], document_version_id=[ver-0001], processor_profile_revision=[profile-r1]`; `True` for output_id, digest and evidence id; `application_document_version: []`.
**Negative:** a malformed label is refused (see F-18).
**PASS if** defaults are empty, the passed values are echoed exactly, and nothing else changed. **FAIL if** a label appears without being passed, or an id/digest changes.

### F-14 — Determinism
```powershell
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --out "$O\B\run1.json" | Out-Null
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --out "$O\B\run2.json" | Out-Null
(Get-FileHash "$O\B\run1.json").Hash
(Get-FileHash "$O\B\run2.json").Hash
(Get-Content "$O\B\run1.json" -Raw) -match "processed_at|generated_at|timestamp"
python $OUTS --pdf "$P\demo_A1_invoice.pdf" --out "$O\A1_07_output.json" | Out-Null
(Get-Content "$O\A1_07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json).output_id
```
**Expected:** two **identical** hash lines (`1994E602C687…055E`); `False` (no timestamp key); a **different** `output_id` for demo A1 (`out_…` not equal to `out_bb87125074cf954a`).
**PASS if** the two hashes are equal, no timestamp, and a different PDF gives a different `output_id`. **FAIL otherwise.**

### F-15 — Read-only guarantee: nothing earlier is touched
```powershell
$files = Get-ChildItem "$W\0[1-6]_*.json"
$before = $files | ForEach-Object { (Get-FileHash $_.FullName).Hash }
$pb = (Get-FileHash "$P\demo_B_purchase_order.pdf").Hash
python $OUTS --reading-json "$W\02_reading.json" --understanding-json "$W\03_understanding.json" --extraction-json "$W\04_extraction.json" --interpretation-json "$W\05_interpretation.json" --evidence-json "$W\06_evidence.json" --intake-json "$W\01_intake.json" --source-pdf "$P\demo_B_purchase_order.pdf" --out "$O\B\from_json.json" | Out-Null
"EXIT CODE: $LASTEXITCODE"
$after = $files | ForEach-Object { (Get-FileHash $_.FullName).Hash }
"six stage files unchanged: " + (-not (Compare-Object $before $after))
"pdf unchanged            : " + ($pb -eq (Get-FileHash "$P\demo_B_purchase_order.pdf").Hash)
"same output as the PDF run: " + ((Get-Content "$O\B\from_json.json" -Raw -Encoding UTF8 | ConvertFrom-Json).output_id -eq (Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json).output_id)
```
**Expected:** `EXIT CODE: 0`, then `True`, `True`, `True` (the same output whether you start from the PDF or from the six stage files, **provided the PDF is also offered for re-hashing** with `--source-pdf`; without it the document is honestly marked `bound_not_rechecked` and its `output_id` differs, because a different fact is delivered).
**PASS if** all three are `True`. **FAIL if** a hash changed.

### F-16 — Links to the existing Stage 06 report and annotated PDF (no new renderer)
```powershell
$a = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
foreach ($x in $a.artifacts) { $f = Join-Path "$O\B" $x.file; $x.kind + " | file=" + $x.file + " | exists " + (Test-Path $f) + " | sha equals file: " + ($x.sha256 -eq (Get-FileHash $f).Hash.ToLower()) }
```
```powershell
# MANUAL-ONLY (opens your browser / PDF viewer)
Invoke-Item "$O\B\06_evidence_visual\evidence_report.html"
Invoke-Item "$O\B\06_evidence_visual\demo_B_purchase_order_evidence_annotated.pdf"
```
**Expected:** `evidence_report_html | file=06_evidence_visual/evidence_report.html | exists True | sha equals file: True` and the same for `evidence_annotated_pdf`.
**Inspect (manual):** the annotated PDF shows **green** boxes on the blocks holding the values (the whole block, not the value) and **dashed** boxes on the ambiguous currency; nothing is drawn for the absent fields. Output only **lists** these files; it drew nothing itself (the only files Output itself writes are `07_output.json` and `07_output_summary.md`).
**PASS if** both files exist with matching SHA-256 and the boxes sit on the values named. **FAIL if** a file is missing, a hash differs or a box is on the wrong text.

### F-17 — The summary is exactly a view of the JSON
```powershell
$j = Get-Content "$O\B\07_output.json" -Raw -Encoding UTF8 | ConvertFrom-Json
$sum = Get-Content "$O\B\07_output_summary.md" -Raw -Encoding UTF8
"JSON    : candidates $($j.attention.candidates) (header $($j.attention.header_candidates), item cells $($j.attention.item_cells))"
(Select-String -Path "$O\B\07_output_summary.md" -Pattern "candidates delivered").Line
$all = @($j.header_fields) + @($j.item_tables | ForEach-Object { $_.rows } | ForEach-Object { $_.cells })
"candidates in JSON: $($all.Count); evidence ids found in the summary: " + @($all | Where-Object { $sum.Contains($_.evidence_id) }).Count
"output_id in summary: " + $sum.Contains($j.output_id)
"question marks on value rows: " + (Select-String -Path "$O\B\07_output_summary.md" -Pattern "\| [^|]* \? \|").Count
```
**Expected:** `JSON    : candidates 28 (header 18, item cells 10)`; `- candidates delivered: 28 (header 18, item cells 10 in 2 row(s))`; `candidates in JSON: 28; evidence ids found in the summary: 28`; `output_id in summary: True`; `question marks on value rows: 8` (the ambiguous currency and the seven values written with an ambiguous `£`).
**PASS if** the numbers agree and all 28 ids are in the summary. **FAIL if** a number differs or an id is missing.

### F-18 — Command-line errors — negative scenarios
```powershell
"=== missing ML model: must be an ERROR (exit 2), never a rules fallback"
New-Item -ItemType Directory -Force "$O\no_models" | Out-Null
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --models-dir "$O\no_models"
"EXIT CODE: $LASTEXITCODE"
"=== an Extraction file given as the Reading result"
python $OUTS --reading-json "$W\04_extraction.json" --understanding-json "$W\03_understanding.json" --extraction-json "$W\04_extraction.json" --interpretation-json "$W\05_interpretation.json" --evidence-json "$W\06_evidence.json"
"EXIT CODE: $LASTEXITCODE"
"=== a malformed label (129 characters)"
python $OUTS --pdf "$P\demo_B_purchase_order.pdf" --attempt-id ("x" * 129)
"EXIT CODE: $LASTEXITCODE"
"=== a PDF that does not exist"
python $OUTS --pdf "$P\nope.pdf"
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** `ERROR: The primary ML document-type classifier is not available: missing file(s) decision_policy.json …` and `EXIT CODE: 2`; `ERROR: Output needs the reading result (stage == 'reading'); got 'extraction'` and `EXIT CODE: 2`; `ERROR: application-supplied 'attempt_id' must be a non-empty single-line text of at most 128 characters (or null)` and `EXIT CODE: 2`; `ERROR: cannot read '…nope.pdf': FileNotFoundError …` and `EXIT CODE: 2`.
**PASS if** all four exit `2` with a clear message and no output JSON. **FAIL if** any exits `0` or `1`, or a rules fallback runs.

### F-19 — The 29 demo scenarios, and single scenarios (rotated page, scanned page, two documents mixed …)
```powershell
python $RUN --list
python $RUN --only OUT-T10
"EXIT CODE: $LASTEXITCODE"
python $RUN --only OUT-T12
"EXIT CODE: $LASTEXITCODE"
python $RUN --only OUT-T13
"EXIT CODE: $LASTEXITCODE"
python $RUN --only OUT-T14
"EXIT CODE: $LASTEXITCODE"
python $RUN
"EXIT CODE: $LASTEXITCODE"
```
**Expected:** `--list` prints 29 ids (`OUT-T01 … OUT-T29`); each `--only` run prints its checks as `PASS` and ends `1/1 scenarios PASS`, exit `0`; the full run ends `STAGE 07 OUTPUT DEMO: 29/29 scenarios PASS, 159/159 checks   -> PASS`, exit `0`, and writes `ragab_nlp\evaluation\results\output_demo\output_demo_report.md` (+ `.json`) and, per document, `07_output.json` / `07_output_summary.md`.
**Inspect:** read the `given:` line of each scenario and compare with its checks. **OUT-T13 is a SIMULATION** (a page edited in memory to look scanned; no OCR engine output exists). **PASS if** every scenario passes and exit `0`. **FAIL if** any line says `FAIL`.

### F-20 — The automated tests
```powershell
python -m pytest ragab_nlp\tests\output -q -p no:cacheprovider
python -m pytest ragab_nlp\tests -q -p no:cacheprovider
```
**Expected:** the first ends `138 passed`; the second (about 1½–2 minutes) ends `930 passed`.
**PASS if** both report zero failures. **FAIL if** any test fails (keep the output).

---

## PART C — Results sheet (deliberately UNTICKED — yours to fill in)

| Test | What it checks | PASS | FAIL | Notes |
|---|---|---|---|---|
| Quick path (1–3) | one command, 29 scenarios, 138 tests | ☐ | ☐ | |
| A-0 | seven-stage walkthrough, demo B (102/102) | ☐ | ☐ | |
| A-1…A-7 | each stage alone shows its own actual result | ☐ | ☐ | |
| A-8 | refusal path and non-PDF path | ☐ | ☐ | |
| F-01 | complete JSON + summary + files | ☐ | ☐ | |
| F-02 | structure, native statuses, no forbidden keys | ☐ | ☐ | |
| F-03 | identity: digest, document id, evidence ids | ☐ | ☐ | |
| F-04 | raw / interpreted / ambiguous kept apart | ☐ | ☐ | |
| F-05 | missing ≠ zero; unmapped and coverage | ☐ | ☐ | |
| F-06 | table/row/column identity; uncatalogued column | ☐ | ☐ | |
| F-07 | missing evidence, no invented location | ☐ | ☐ | |
| F-08 | safe refusal (negative) | ☐ | ☐ | |
| F-09 | non-PDF (negative) | ☐ | ☐ | |
| F-10 | **version mismatch** (negative) | ☐ | ☐ | |
| F-11 | **invalid evidence reference** (negative) | ☐ | ☐ | |
| F-12 | vocabulary and edited-after-production detection (negative) | ☐ | ☐ | |
| F-13 | application labels | ☐ | ☐ | |
| F-14 | determinism | ☐ | ☐ | |
| F-15 | read-only guarantee | ☐ | ☐ | |
| F-16 | links to Stage 06 artifacts; boxes look right (manual) | ☐ | ☐ | |
| F-17 | summary equals JSON | ☐ | ☐ | |
| F-18 | command-line errors (negative) | ☐ | ☐ | |
| F-19 | 29 demo scenarios | ☐ | ☐ | |
| F-20 | automated tests (138 / 930) | ☐ | ☐ | |

Signed / dated by the project owner (not by the assistant): ______________________

---

## PART D — What a PASS means, and what it does not

* A PASS means: on these synthetic documents Stage 07 copies the earlier stages' facts without change, keeps the separate things separate, refuses safely, withholds what cannot be trusted, and reports its own checks honestly.
* It does **not** mean: that any value is correct, approved or matched; that real documents will behave the same; that the result fits the Backend (it deliberately does not — see [`OUTPUT_BACKEND_INTEGRATION_GAPS.md`](OUTPUT_BACKEND_INTEGRATION_GAPS.md)); or that Stage 06 is accepted (that is your separate decision).
* Known limits to keep in mind while testing: highlights are **block-level**; ambiguous wrapped cells have **no source reference**; scanned pages were only **simulated**; a rotated page is never drawn; `application_document_version` is **null**; the classifier score is **uncalibrated**; 28–38 candidates per document is not a quality measure.

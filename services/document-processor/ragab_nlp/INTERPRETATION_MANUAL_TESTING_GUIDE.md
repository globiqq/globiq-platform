# Stage 05 Interpretation — Manual Testing Guide (for beginners)

**Status: Implemented — Pending Manual MVP Acceptance.** Nothing in this guide has been run *by you* yet. The commands below were all run by the assistant on 2026-11-28 and the outputs shown are the ones that came back; your job is to run them again yourself and tick PASS or FAIL. Only your results can move the stage to "accepted".

All documents used here are **SYNTHETIC** (generated, copied from the project dataset). A PASS proves the stage follows its written rules on those documents. It says **nothing** about accuracy on real documents.

Related files: [`INTERPRETATION_TEST_MATRIX.md`](INTERPRETATION_TEST_MATRIX.md) (one row per test), [`INTERPRETATION_IMPLEMENTATION.md`](INTERPRETATION_IMPLEMENTATION.md) (how it works), [`INTERPRETATION_MVP_CLOSURE.md`](INTERPRETATION_MVP_CLOSURE.md) (status and limits).

---

## 0. Before you start

### 0.1 What is Stage 05, in plain words?
The pipeline has seven stages. Stage 04 *Extraction* finds a value on the page and copies it exactly as printed, for example `2 498,12 €`. That is still **text**; a computer cannot add it up. Stage 05 *Interpretation* reads that text and says what it means: `2498.12`. It **never changes** the original text, it **never guesses** when the text can be read two ways, and it always says which rule it used.

### 0.2 Words you will see
| Word | Meaning |
|---|---|
| **raw value** | The text exactly as Extraction copied it (`2 498,12 €`). Never modified. |
| **interpreted value** | The meaning Stage 05 gives it (`2498.12`). Numbers are written as text with a decimal point (so no rounding errors). `null`/`None` when it cannot say. |
| **interpretation_status** | The outcome: see the table below. |
| **rule id** | Which written rule decided (for example `INT-A1` = "number with an unambiguous structure"). The rules are in `config/interpretation_rules.json`. |
| **rule version** | The version of the rule set (`interp-0.1.0`). |
| **source reference / evidence** | Where on the page the raw value came from (page, block, box, the quote). Copied unchanged from Extraction. |
| **ambiguous** | The text can be read in two or more ways and nothing in the document decides. Both readings are listed; **none is chosen**. |
| **Extraction state** | Stage 04's own verdict (`extracted`, `ambiguous`, `not_present`, `not_applicable`, `not_processed_failed`). Stage 05 keeps it and adds its own status next to it. |
| **ML model / classifier** | The trained program (TF-IDF + Logistic Regression, id `tfidf-logreg-378bf20cb5e6`, threshold 0.26) that decides the document type at Stage 03. It is used unchanged. |
| **PASS / FAIL** | PASS = the actual result equals the expected result written in this guide. FAIL = anything else. |
| **exit code** | A number a program leaves behind. `0` = fine; `1` = it ran but refused or found something; `2` = it could not run (error message printed). |

### 0.3 The statuses
| `interpretation_status` | Meaning |
|---|---|
| `interpreted` | A value was derived by a written rule. |
| `ambiguous` | Two or more readings; none chosen. Alternatives are listed. |
| `not_present` | Extraction found nothing (or a printed dash). Never turned into 0. |
| `not_applicable` | Extraction said the field does not apply to this type. |
| `unsupported` | The value is there but no approved rule covers it (for example `12 lbs`). Raw value kept. |
| `invalid` | The text is understood but impossible (31 April; tax rate 250 %). |
| `passed_through` | Names, references, descriptions, payment terms: deliberately left unchanged. *(Extra status beyond the owner's minimum list: proposal.)* |
| `not_processed` | Extraction could not process the page; **not** reported as "not present". *(Extra status: proposal.)* |

### 0.4 Open PowerShell and set up (do this once per window)
Open **Windows PowerShell** (Start menu → type `PowerShell`). Then paste, line by line:

```powershell
Set-Location "d:\منهج\year 4\graduation project"
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
python --version
```
- Line 1 goes to the project folder (every command below is written to be run from there).
- Line 2 makes the screen show `€`, `£` and accented letters correctly. If `€` still looks broken, the *check* still works; only the display is off.
- Line 3 should print a Python version number (any `Python 3.x`). If it says the command is not found, Python is not installed or not on the PATH; stop and tell me.

**Harmless message:** you may see `Consider using the pymupdf_layout package…` when a PDF is read. Ignore it.

### 0.5 How to record a result
For each test write PASS or FAIL in the table at the end (section 7). If something FAILS, copy the command, the full screen output and the test id; that is all that is needed.

---

## 1. Quick path (about 10 minutes)

If you only have time for three commands, run these:

```powershell
# 1. All 47 scenarios (41 isolated + 6 end-to-end with the active ML model)
python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py
"EXIT CODE: $LASTEXITCODE"

# 2. The Stage 05 automated tests (179 tests)
python -m pytest ragab_nlp\tests\interpretation -q -p no:cacheprovider

# 3. The whole project's automated tests
python -m pytest ragab_nlp\tests -q -p no:cacheprovider
```
**Expected:** (1) last lines `RESULT: 47/47 scenarios PASS (529 checks)` and `EXIT CODE: 0`; (2) `179 passed`; (3) `684 passed` (the earlier 505 tests plus the 179 new ones). The numbers must match; if the ML part complains about a missing model you will see `ERROR: The primary ML document-type classifier is not available` and exit code 2 (see test N-1).

The demo prints, for every scenario, the **raw value, the interpreted value, the status, the rule id and (end-to-end) the source reference**, followed by `checks n/n -> PASS`. The checks compare against expected outcomes written in the script; they are not hard-coded to succeed (changing a rule makes them FAIL).

Report written by the full run: `ragab_nlp\evaluation\results\interpretation_demo\interpretation_demo_report.md` (and `.json`).

---

## 2. Part A — Isolated feature tests (no PDF, no ML)

Each test below feeds a small **hand-made Extraction record** (invented values) to Stage 05 and checks the answer. One command per test. Add `--list` to see every scenario id:

```powershell
python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --list
```
To run **one** scenario: `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only <ID>`. A scenario PASSES when its last lines read `checks n/n -> PASS` and `RESULT: 1/1 scenarios PASS`, with exit code 0 (`$LASTEXITCODE`).

Output location: these runs print to the screen only. (The full run without `--only` also writes the report mentioned above.)

---

### F1. Amounts (totals, subtotal, tax amount, freight, declared value, item unit price and amount)
- **What it does:** turns `2 498,12 €` into `2498.12`. Rule INT-A1 reads the number from its own shape: if both `,` and `.` appear, the last one is the decimal mark; one mark with 1, 2 or 4+ digits after it is a decimal mark; repeated marks or groups of three digits separated by spaces are thousands groups.
- **Why it matters:** later stages must compare and add amounts; text cannot be compared. And a wrong decimal mark (1.234 read as 1234) is a thousand-fold error, so doubtful cases must be flagged, not guessed.
- **Sample inputs → expected:**

| Test | Raw value | Expected status / value / rule |
|---|---|---|
| I-A1 | `2 498,12 €` | interpreted / `2498.12` / INT-A1 (currency stays *ambiguous*, see F5) |
| I-A2 | `£720.60` | interpreted / `720.60` / INT-A1 |
| I-A3 | `$2,356.95` | interpreted / `2356.95` / INT-A1 |
| I-A4 | `1.857,80` | interpreted / `1857.80` / INT-A1 |

- **Command (example):** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A1`
- **Expected output (I-A1):**
  ```
  [I-A1] Amounts: French amount with spaces and a decimal comma
      H:total_value   raw '2 498,12 €'   -> 2498.12   status interpreted   rule INT-A1  | currency ambiguous €
      checks 9/9 -> PASS
  ```
- **Negative / ambiguous tests:**
  - **I-A5** `1,234 €` alone → **ambiguous** (INT-A2), alternatives `1.234` and `1234`, interpreted value empty. *PASS only if no number was chosen.*
  - **I-A6** the same `1,234 €` next to an unambiguous `56,52 €` (comma decimals) → interpreted `1.234` by INT-A2 (the document's own evidence resolved it), and `56.52` by INT-A1.
  - **I-A7** `12 34 €` → **unsupported** (INT-A4): spaces that are not groups of three.
  - **I-A8** `-5,00 €` → **unsupported** (INT-A4): signed numbers have no approved rule.
- **PASS/FAIL:** PASS = for every test above the line shows exactly the status, value and rule in the table, `checks … -> PASS`, exit code 0. FAIL = any other status or value, in particular if I-A5 shows a number.
- **Limits:** one number per cell; no negative numbers, ranges or amounts in words; thousands separators like `'` or `_` are not recognised.

### F2. Quantities and package count
- **What it does:** reads a whole number (INT-Q1) in quantity columns (quantity, ordered, shipped, backordered, received, rejected, accepted) and in `package_count`. Different quantity columns stay **separate** (ordered 38 and shipped 36 are never merged). The unit column is passed through unchanged.
- **Why it matters:** a packing slip with "ordered" and "shipped" must not lose the difference.
- **Sample (I-Q1):** `package_count 28`, `ordered 38`, `shipped 36`, unit `24 - 500 ml bottles`.
- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-Q1`
- **Expected output:**
  ```
  H:package_count  raw '28'  -> 28  status interpreted  rule INT-Q1
  C:col_ordered    raw '38'  -> 38  status interpreted  rule INT-Q1
  C:col_shipped    raw '36'  -> 36  status interpreted  rule INT-Q1
  C:col_unit  raw '24 - 500 ml bottles' -> 24 - 500 ml bottles  status passed_through  rule INT-X1
  ```
- **Negative test I-Q2:** a quantity `24 pcs` (unit glued to the number) → **unsupported** (INT-A4). Quantity cell with a dash → not_present (see F8, I-N1).
- **PASS/FAIL:** PASS = values and statuses exactly as above. FAIL = ordered and shipped merged, or the unit cell interpreted.
- **Limits:** no unit conversion; decimals in a quantity are read by the number rules but not validated as "whole".

### F3. Tax rate
- **What it does:** reads `8,2 %` as `8.2` with unit `%` (INT-P1). A rate outside 0–100 is **invalid** (INT-P2).
- **Why it matters:** a rate of 250 % is almost certainly a mis-read; it must be flagged, not passed on.
- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-P1` → `raw '8,2 %' -> 8.2 status interpreted rule INT-P1`
- **Negative test I-P2:** `250 %` → `status invalid  rule INT-P2`, value empty.
- **PASS/FAIL:** PASS = as stated. FAIL = 250 % shown as interpreted.
- **Limits:** the rate is not checked against the tax amount (deferred, DEF-2).

### F4. Dates
- **What it does:** turns dates into `YYYY-MM-DD`.
  - Year-first (`2023-08-07`) and dates with a month name in English or French (`5 Mar 2025`, `1 janvier 2025`) → interpreted (INT-D1).
  - `13/02/2025` → only day/month is a real date → interpreted (INT-D1).
  - `02/12/2025` → could be 2 December or 12 February → **ambiguous** (INT-D3), both readings listed, none chosen. The language or country is **never** used to guess.
  - Rule N7 (INT-D2): if another numeric date in the **same document with the same separator** only works in one order (for example `02/23/2025` must be month/day), the other date is read the same way.
- **Why it matters:** swapping day and month silently changes a delivery date or a payment deadline.
- **Tests and expected:**

| Test | Raw | Expected |
|---|---|---|
| I-D1 | `2023-08-07` | interpreted `2023-08-07` INT-D1 |
| I-D2 | `5 Mar 2025` | interpreted `2025-03-05` INT-D1 |
| I-D3 | `1 janvier 2025` | interpreted `2025-01-01` INT-D1 |
| I-D4 | `13/02/2025` | interpreted `2025-02-13` INT-D1 |
| I-D5 | `02/12/2025` | **ambiguous** INT-D3, alternatives `2025-12-02` and `2025-02-12` |
| I-D6 | `02/12/2025` + sibling `02/23/2025` | `2025-02-12` INT-D2 and `2025-02-23` INT-D1 |
| I-D7 | `31/04/2025` | **invalid** INT-D4 |
| I-D8 | `02/12/25` | **unsupported** (2-digit year) |

- **Command (example, the key negative test):** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D5`
- **Expected output (I-D5):**
  ```
  H:dates_by_role.date  raw '02/12/2025' -> None  status ambiguous  rule INT-D3  | alternatives ['2025-12-02', '2025-02-12']
  checks 7/7 -> PASS
  ```
- **PASS/FAIL:** PASS = each row as in the table. FAIL = I-D5 shows a date, or I-D7 shows a date.
- **Limits:** no times, ranges, periods or 2-digit years; month names only English and French.

### F5. Currency
- **What it does:** a currency code is given **only** when it is printed: an ISO code (`56,52 EUR` → `EUR`, rule INT-C1) or a written name that means one currency (`56.52 euros` → `EUR`, INT-C2). A bare symbol (`€`, `$`, `£`) is **ambiguous** (INT-C3), because `$` can be US, Canadian, Australian… dollars. `dollars` alone is also ambiguous. A document-level code (`EUR` printed in a Currency field) is recorded but **not** applied to amounts that only show `€` (INT-C4).
- **Why it matters:** attaching the wrong currency to an amount is a serious error; leaving it open is safe.
- **Tests and expected:**

| Test | Raw | Expected |
|---|---|---|
| I-C1 | `56,52 EUR` | amount `56.52`, currency interpreted `EUR` (INT-C1) |
| I-C2 | `56.52 euros` | amount `56.52`, currency `EUR` (INT-C2) |
| I-C3 | `€` (currency field) | **ambiguous** INT-C3, code empty |
| I-C4 | `12.00 dollars` | amount `12.00`, currency **ambiguous**, code empty |
| I-C5 | currency field `EUR` and amount `56,52 €` | currency `EUR` interpreted; the amount's own currency stays **ambiguous** (code empty) |

- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C5`
- **PASS/FAIL:** PASS = no `EUR` code ever appears on an amount that printed only `€`. FAIL = any code inferred from a symbol.
- **Limits:** the supported ISO codes and names are listed in `config/interpretation_rules.json` (`currency`). Propagating a document code to amounts is deferred (DEF-5).

### F6. Total weight (kg)
- **What it does:** only the field **Total Weight** is converted. `12,14 kg` → `12.14` kg (INT-W1). An explicit `metric ton` / `metric tonne` → ×1000 kg (INT-W2). A bare `t`, `ton` or `tons` is ambiguous (short, long or metric ton: INT-W3). No unit → ambiguous, **kg is never assumed** (INT-W4). Other units (lbs…) → unsupported (INT-W5). Net, gross and item weights → unsupported (INT-W6), because they are not Total Weight.
- **Why it matters:** a pound read as a kilogram is a 2.2× error.
- **Tests and expected:**

| Test | Raw | Expected |
|---|---|---|
| I-W1 | `12,14 kg` | interpreted `12.14`, unit kg, rule INT-W1 |
| I-W2 | `2.5 metric ton` | interpreted `2500.0` kg, INT-W2, factor to kg 1000 |
| I-W3 | `2.5 tons` | **ambiguous** INT-W3 |
| I-W4 | `12` | **ambiguous** INT-W4 |
| I-W5 | `12 lbs` | **unsupported** INT-W5 |
| I-W6 | net `5 kg` and total `11 kg` | net **unsupported** INT-W6; total `11` interpreted INT-W1 |

- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W3`
- **PASS/FAIL:** PASS = as the table. FAIL = I-W4 shows kg, or I-W6's net weight is converted.
- **Limits:** the unit table is not extended (OI-07); the raw value and raw unit are always kept next to the result.

### F7. Pass-through of names, references and descriptions
- **What it does:** supplier and buyer names, invoice/PO numbers, descriptions, item codes, payment terms are copied unchanged with status `passed_through` (INT-X1). Line breaks inside a value are kept.
- **Why it matters:** the owner decided that unsupported transformations must not happen. A name is never "cleaned".
- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-X1`
- **Expected:** five lines, all `status passed_through  rule INT-X1`, interpreted value identical to the raw value (including `BK-` newline `R89B-44`).
- **PASS/FAIL:** PASS = values identical to raw. FAIL = any change (case, spaces, line breaks).
- **Limits:** no normalisation of names, addresses, Incoterms or payment terms.

### F8. Extraction states carried over (never promoted, never invented)
- **What it does (INT-S1):** `not_present` stays `not_present`; `not_applicable` stays; `not_processed_failed` becomes `not_processed` (never "not present"); an **ambiguous** extraction stays ambiguous with Extraction's alternatives; an unexpected state → `unsupported`. A printed dash in a cell (I-N1) is "not present", **never 0**.
- **Tests and expected:** I-S1 not_present; I-S2 not_applicable; I-S3 not_processed; I-S4 ambiguous with alternatives `['12,00 €', '120,0 €']`; I-S5 unsupported (state `strange`); I-N1 dash → not_present.
- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S4`
- **PASS/FAIL:** PASS = each status as listed. FAIL = I-S3 shown as `not_present`, I-S4 shows a value, or I-N1 shows `0`.
- **Limits:** none beyond the rules; the states are exactly those of Extraction 0.1.

### F9. Several lines for one field (for example two tax lines)
- **What it does:** each line is interpreted on its own; they are **never summed**. The group's status is the most severe of its lines.
- **Command:** `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-M1`
- **Expected:** `H:tax_amount#0  raw '1,70 €' -> 1.70` and `H:tax_amount#1 raw '16,97 €' -> 16.97`, both interpreted INT-A1.
- **PASS/FAIL:** PASS = two separate values, no total. FAIL = a sum (18.67) anywhere.
- **Limits:** the sum is not checked against anything (deferred, DEF-2).

### F10. Safe refusal for documents of unresolved or unsupported type
- **What it does:** if Extraction says `type_unresolved`, `unsupported_type` or `not_processed`, Stage 05 interprets **nothing**: status `not_interpreted`, empty fields, a reason.
- **Commands:** `…run_interpretation_demo.py --only I-R1` and `--only I-R2`
- **Expected:** `interpretation status not_interpreted: extraction status 'type_unresolved': Extraction claimed no field, so none is interpreted` (and the same with `unsupported_type`).
- **PASS/FAIL:** PASS = `not_interpreted` and no field. FAIL = any interpreted field.
- **Limits:** none. (The end-to-end version is test E-D below.)

### F11. Source reference, rule id, rule version, and "nothing is changed behind your back"
- **What it does:** every record carries `raw_value`, `extraction_state`, `interpretation_status`, `interpreted_value`, `rule_id`, `rule_version`, and the `evidence` copied from Extraction. The input is never modified; running twice gives identical output.
- **How you test it:** every demo scenario has two automatic checks, `input not modified` and `deterministic (second run identical)`. The end-to-end scenarios also check `raw value and source reference identical to Extraction`. Manual proofs: tests X-1, X-2, X-3 in section 5.
- **PASS/FAIL:** see X-1 to X-3.
- **Limits:** Extraction 0.1 gives **no source reference to ambiguous item cells** (for example E-C2); Stage 05 cannot invent one. Evidence lists may contain duplicate entries; they are copied unchanged.

---

## 3. Part B — Run the stage on sample Extraction files (command line)

Six small sample files are in `ragab_nlp\evaluation\manual_review\interpretation_samples\`. They are hand-made **Extraction results** (invented values). The command line tool reads one, interprets it and prints a summary. `--out` also saves the full result as JSON.

Template:
```powershell
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json ragab_nlp\evaluation\manual_review\interpretation_samples\<FILE>.json --summary --out ragab_nlp\evaluation\results\interpretation_demo\<FILE>.out.json
"EXIT CODE: $LASTEXITCODE"
```
The saved file is a **list** with one result (use `[0]` when reading it from PowerShell). Output location for all C-tests: `ragab_nlp\evaluation\results\interpretation_demo\<FILE>.out.json`.

| Test | `<FILE>` | Expected on screen (key lines) | Exit code |
|---|---|---|---|
| **C-1** (amounts, currency, date, dash) | `S1_invoice_amounts_ok` | header: `total_value ... -> 2498.12 [INT-A1]`, `total_before_tax -> 2260.74`, `freight_charge -> 56.52`, `tax_amount -> 180.86`, `tax_rate '8 %' -> 8 [INT-P1]`, `currency 'EUR' -> EUR [INT-C1]`, `invoice_number passed_through`, `dates_by_role.date '2024-08-09' -> 2024-08-09 [INT-D1]`; item row `{'quantity': '3', 'unit_price': '8.27', 'discount': '<not_present>'}`; summary `header {'interpreted': 7, 'passed_through': 1}; item cells {'interpreted': 2, 'not_present': 1}` | 0 |
| **C-2** (ambiguous & invalid, the negative file) | `S2_ambiguous_amount_and_date` | `total_value '1,234 €' ambiguous -> None [INT-A2]` with `alternatives ['1.234', '1234']`; `dates_by_role.date '02/12/2025' ambiguous [INT-D3]` with `['2025-12-02', '2025-02-12']`; `currency '€' ambiguous [INT-C3]`; `tax_rate '250 %' invalid [INT-P2]`; summary `header {'ambiguous': 3, 'invalid': 1}` | 0 |
| **C-3** (resolved by the same document) | `S3_resolved_by_document_context` | `context: decimal mark from unambiguous amounts ','; numeric date order {'/': 'mdy'}`; `total_value '1,234 €' -> 1.234 [INT-A2]`; `date '02/12/2025' -> 2025-02-12 [INT-D2]`; `order_date '02/23/2025' -> 2025-02-23 [INT-D1]` | 0 |
| **C-4** (packing slip weights, quantities) | `S4_packing_slip_weights` | `type=packing_slip`; `total_weight '2.5 metric ton' -> 2500.0 [INT-W2]`; `package_count -> 28 [INT-Q1]`; `net_weight '5 kg' unsupported [INT-W6]`; row `{'ordered': '38', 'shipped': '36'}` | 0 |
| **C-5** (states and pass-through) | `S5_states_and_passthrough` | `incoterms not_present`, `freight_charge not_applicable`, `total_value not_processed`, `supplier_name` and `payment_terms passed_through`; summary `{'not_present': 1, 'not_applicable': 1, 'not_processed': 1, 'passed_through': 2}` | 0 |
| **C-6** (safe refusal) | `S6_type_unresolved` | `not_interpreted (extraction status 'type_unresolved': Extraction claimed no field, so none is interpreted)` | **1** |

**PASS/FAIL (C-1 … C-6):** PASS = the key lines and the exit code match. FAIL = a different status/value, a number on an ambiguous line, or exit code differs.

Exit code meaning for this tool: **0** = the document was interpreted (individual fields may still be ambiguous or unsupported: that is a correct answer), **1** = the document was refused (`not_interpreted`), **2** = it could not run (error message).

### C-7. Try your own value (optional, very instructive)
This copies sample S1, replaces one amount with a value of your choice, and runs it. Copy the whole block.
```powershell
$src = "ragab_nlp\evaluation\manual_review\interpretation_samples\S1_invoice_amounts_ok.json"
$dst = "ragab_nlp\evaluation\results\interpretation_demo\my_own_test.json"
(Get-Content $src -Raw -Encoding UTF8).Replace('2 498,12 €', '1.234,5 EUR') | Set-Content $dst -Encoding UTF8
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json $dst --summary | Select-Object -First 4
```
**Expected:** `total_value '1.234,5 EUR' -> 1234.5 [INT-A1] currency: interpreted EUR`. Change `1.234,5 EUR` to `12 34 €` and the line becomes `unsupported [INT-A4]` with `why: spaces inside the number are not a valid thousands grouping`. Try `1,234 €`, `02/12/2025` (in the date field), `12 lbs` and see which rule answers. PASS = every answer follows the F1–F6 tables above.

---

## 4. Part C — End-to-end with the active ML model (PDF → … → Interpretation)

**What happens:** a real (synthetic) PDF goes through **Intake** (the file is checked and given an id) → **Reading** (text and positions are read) → **Understanding** (the **active ML classifier** decides the type: `tfidf-logreg-378bf20cb5e6`, threshold 0.26; below the threshold the type stays *unresolved*) → **Extraction** (raw values) → **Interpretation**. The ML model is **not changed or retrained** by Stage 05; if it were missing the run would stop with an error and *no* rules fallback.

PDFs are in `ragab_nlp\evaluation\manual_review\demo_pdfs\` (copies of dataset documents; their SHA-256 hashes are checked by the runner).

### 4.1 One command for all six (recommended)
```powershell
python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --part e2e
"EXIT CODE: $LASTEXITCODE"
```
Expected last line: `RESULT: 6/6 scenarios PASS (219 checks)` and exit code 0. (Individual: `--only E-A1`, `E-A2`, `E-B`, `E-C1`, `E-C2`, `E-D`.) The first line of each scenario shows the whole chain, for example for E-B:
`file demo_B_purchase_order.pdf; Intake accepted; Reading completed; ML detected -> purchase_order (top-1 purchase_order p=0.605, threshold 0.26, model tfidf-logreg-378bf20cb5e6); Extraction extracted; Interpretation interpreted`

### 4.2 What each scenario must show

| Test | PDF | Type (ML) | Key expected lines (raw → interpreted, status, rule) |
|---|---|---|---|
| **E-A1** | `demo_A1_invoice.pdf` | invoice | `2 498,12 €` → `2498.12` INT-A1; `2 260,74 €` → `2260.74`; `56,52 €` → `56.52`; `180,86 €` → `180.86`; tax rate `8 %` → `8` INT-P1; currency `€` **ambiguous** INT-C3; dates `09.08.2024` and `02.08.2024` **ambiguous** INT-D3 (alternatives `2024-08-09`/`2024-09-08` and `2024-08-02`/`2024-02-08`); `po_number` not_present; invoice number and supplier passed_through; unit prices `2 247,88 €` → `2247.88` and `8,27 €` → `8.27`; quantity `1`; discount `–` → **not_present** (not 0) |
| **E-A2** | `demo_A2_invoice.pdf` | invoice | `1 168,55 €` → `1168.55`; currency ambiguous; date `12.03.2025` ambiguous (`2025-03-12`/`2025-12-03`); item amount `1 030,85 €` → `1030.85` |
| **E-B** | `demo_B_purchase_order.pdf` | purchase_order | `£720.60` → `720.60`; subtotal `665.68`; tax `54.92`; rate `8.2%` → `8.2`; currency `£` **ambiguous**; date `05/09/2015` → **`2015-05-09` by INT-D2** (because the delivery date `05/28/2015` only works month/day); delivery date → `2015-05-28` INT-D1; PO number passed_through; quantity `44`; amount `£345.80` → `345.80` |
| **E-C1** | `demo_C1_packing_slip.pdf` | packing_slip | `12,14 kg` → `12.14` kg INT-W1; package count `1`; net and gross weight not_present; date `05.12.2024` **ambiguous** (`2024-12-05`/`2024-05-12`); ordered/shipped quantities interpreted separately |
| **E-C2** | `demo_C2_packing_slip_wrapped.pdf` | packing_slip | package count `28`; date `26.07.2014` → `2014-07-26` (only one valid order); **no total weight → not_present**; the cells Extraction left ambiguous (description and unit of rows 4 and 5) stay **ambiguous** with Extraction's alternatives and **no source reference**; ordered `38`, shipped `43` interpreted; `Queso Cabrales` passed_through |
| **E-D** | `demo_D_safe_refusal.pdf` | **unresolved** (top-1 invoice p=0.2501 < 0.26) | Extraction `type_unresolved` → Interpretation **`not_interpreted`**, no field interpreted |

**PASS/FAIL:** PASS = the scenario ends `-> PASS`. FAIL = any `FAILED:` line, or (for E-D) any interpreted field. For the manual reader: confirm by eye that, for E-A1, **no date is shown as a date** and **no currency code is shown**; for E-B, that the first date got its reading from the second.

### 4.3 The real command line, one PDF at a time (this is what the application would run)
```powershell
$pdf = "ragab_nlp\evaluation\manual_review\demo_pdfs\demo_B_purchase_order.pdf"
python ragab_nlp\interpretation\interpretation_stage.py --pdf $pdf --summary --out ragab_nlp\evaluation\results\interpretation_demo\demo_B_interpretation.json
"EXIT CODE: $LASTEXITCODE"
```
**Test P-1 … P-6**: do the same for `demo_A1_invoice.pdf`, `demo_A2_invoice.pdf`, `demo_B_purchase_order.pdf`, `demo_C1_packing_slip.pdf`, `demo_C2_packing_slip_wrapped.pdf`, `demo_D_safe_refusal.pdf`. Expected: the first line shows the document type and `interpreted (ok)` (D: `not_interpreted (extraction status 'type_unresolved' …)`), the lines match the E-table above, exit code `0` (D: `1`). For B you should see `context: decimal mark from unambiguous amounts '.'; numeric date order {'/': 'mdy'}`, `total_value '£720.60' -> 720.60 [INT-A1] p1 b[31]`, `dates_by_role.date '05/09/2015' -> 2015-05-09 [INT-D2] p1 b[14]` and the summary `header {'passed_through': 7, 'interpreted': 6, 'ambiguous': 1, 'not_present': 4}; item cells {'passed_through': 4, 'interpreted': 6}`. (`p1 b[31]` = page 1, block 31: the source reference.) Output location: `ragab_nlp\evaluation\results\interpretation_demo\<name>.json`.

---

## 5. Part D — Proofs of the "never" rules

### X-1. Downstream compatibility: every record has the fields Stage 06 needs
Run after P-3 (it uses the file `demo_B_interpretation.json`):
```powershell
$d = "ragab_nlp\evaluation\results\interpretation_demo"
$r = (Get-Content "$d\demo_B_interpretation.json" -Raw -Encoding UTF8 | ConvertFrom-Json)[0]
$recs = @(); foreach ($p in $r.header_fields.PSObject.Properties) { $recs += $p.Value }
foreach ($ch in $r.items) { foreach ($row in $ch.rows) { foreach ($c in $row.cells) { $recs += $c } } }
$bad = @($recs | Where-Object { -not $_.interpretation_status -or -not $_.rule_id -or -not $_.rule_version -or $_.PSObject.Properties.Name -notcontains "raw_value" })
"records: $($recs.Count)   records missing a required key: $($bad.Count)"
```
**Expected:** `records: 28   records missing a required key: 0`. **PASS** = 0 missing. (Also the top-level keys `stage`, `version`, `rules_version`, `status`, `document_identity`, `context`, `header_fields`, `items`, `summary` exist: `$r | Get-Member -MemberType NoteProperty`.)

### X-2. The source reference and raw value are exactly Extraction's
```powershell
$pdf = "ragab_nlp\evaluation\manual_review\demo_pdfs\demo_B_purchase_order.pdf"
python ragab_nlp\extraction\extraction_stage.py --pdf $pdf --out "$d\demo_B_extraction.json" | Out-Null
$e = Get-Content "$d\demo_B_extraction.json" -Raw -Encoding UTF8 | ConvertFrom-Json
if ($e -is [array]) { $e = $e[0] }
$same = 0; $diff = 0
foreach ($p in $r.header_fields.PSObject.Properties) {
  $x = $e.header_fields.($p.Name)
  if (($x.raw_value -eq $p.Value.raw_value) -and (($x.evidence | ConvertTo-Json -Depth 6 -Compress) -eq ($p.Value.evidence | ConvertTo-Json -Depth 6 -Compress))) { $same++ } else { $diff++; "DIFF: $($p.Name)" }
}
"header fields with identical raw value and source reference: $same ; different: $diff"
```
**Expected:** `header fields with identical raw value and source reference: 18 ; different: 0`. **PASS** = 0 different. (Extraction 0.1 is the unmodified stage 04; this command only *reads* it.)

### X-3. Determinism: same input, byte-identical output
```powershell
python ragab_nlp\interpretation\interpretation_stage.py --pdf $pdf --out "$d\demo_B_interpretation_2.json" | Out-Null
$h1 = (Get-FileHash "$d\demo_B_interpretation.json").Hash; $h2 = (Get-FileHash "$d\demo_B_interpretation_2.json").Hash
"identical: $($h1 -eq $h2)"
```
**Expected:** `identical: True`. **PASS** = True (no timestamp, no randomness).

### X-4 / X-5. The input is not modified, and Extraction is not changed by Interpretation
Both are checked inside every scenario (`input not modified`, `Extraction output not modified by Interpretation`) and in the automated tests. **PASS** = those lines show PASS in the demo output.

---

## 6. Part E — Safe failure tests (the stage must refuse, not guess)

Read the exit code right after each command with `"EXIT=$LASTEXITCODE"`.

**N-1 — missing ML model: no silent fallback** (expected exit **2**)
```powershell
New-Item -ItemType Directory -Force ragab_nlp\evaluation\results\interpretation_demo\empty_models | Out-Null
python ragab_nlp\interpretation\interpretation_stage.py --pdf ragab_nlp\evaluation\manual_review\demo_pdfs\demo_B_purchase_order.pdf --models-dir ragab_nlp\evaluation\results\interpretation_demo\empty_models --summary
"EXIT=$LASTEXITCODE"
```
Expected text: `ERROR: The primary ML document-type classifier is not available: missing file(s) decision_policy.json … The rule-based classifier is NOT used instead. Train the model first…` and **no** interpretation output.

**N-2 — file does not exist** (expected exit **2**)
```powershell
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json nofile.json --summary
"EXIT=$LASTEXITCODE"
```
Expected: `ERROR: cannot interpret 'nofile.json': FileNotFoundError …` (a one-line message, no Python traceback).

**N-3 — wrong kind of JSON (a Reading-type file, not Extraction)** (expected exit **2**)
```powershell
'{"stage": "reading"}' | Set-Content ragab_nlp\evaluation\results\interpretation_demo\wrong_stage.json
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json ragab_nlp\evaluation\results\interpretation_demo\wrong_stage.json --summary
"EXIT=$LASTEXITCODE"
```
Expected: `ERROR: … Interpretation needs the result of Stage 04 Extraction (stage == 'extraction'); it does not read PDFs or Reading results`.

**N-4 — a file that is not a PDF** (expected exit **1**)
```powershell
'hello' | Set-Content ragab_nlp\evaluation\results\interpretation_demo\fake.pdf
python ragab_nlp\interpretation\interpretation_stage.py --pdf ragab_nlp\evaluation\results\interpretation_demo\fake.pdf --summary
"EXIT=$LASTEXITCODE"
```
Expected: `not_interpreted (extraction status 'not_processed': Extraction claimed no field, so none is interpreted)`, no field interpreted.

**N-5 — two inputs at once** (expected exit **2**)
```powershell
python ragab_nlp\interpretation\interpretation_stage.py --extraction-json a.json --pdf b.pdf
"EXIT=$LASTEXITCODE"
```
Expected last line: `error: argument --pdf: not allowed with argument --extraction-json`.

**N-6 — unresolved type** (expected exit **1**): the tests E-D, P-6 and C-6 above.

**PASS** = message and exit code as stated for the test. If PowerShell prints red `NativeCommandError` text around an error message, that is only PowerShell wrapping the program's error text; it is not a failure of the test. Afterwards you may delete the helper files: `Remove-Item -Recurse -Force ragab_nlp\evaluation\results\interpretation_demo\empty_models, ragab_nlp\evaluation\results\interpretation_demo\wrong_stage.json, ragab_nlp\evaluation\results\interpretation_demo\fake.pdf`.

(Not manually testable without breaking something: the ML model files must not be renamed or edited. N-1 tests the same behaviour safely by pointing at an empty folder.)

### Automated tests (A-tests; also run them yourself)
| Test | Command | Expected |
|---|---|---|
| A-1 Stage 05 tests | `python -m pytest ragab_nlp\tests\interpretation -q -p no:cacheprovider` | `179 passed` |
| A-2 Earlier stages unchanged | `python -m pytest ragab_nlp\tests\extraction ragab_nlp\tests\understanding -q -p no:cacheprovider` | all passed (no failures) |
| A-3 Everything | `python -m pytest ragab_nlp\tests -q -p no:cacheprovider` | `684 passed` |
| A-4 ML configuration preserved | first line of any end-to-end run | `model tfidf-logreg-378bf20cb5e6`, `threshold 0.26` |

---

## 7. Your results sheet
Copy this table and mark each row PASS / FAIL (and write FAIL details below it).

| Group | Tests | Result |
|---|---|---|
| Quick path | 1, 2, 3 | |
| Amounts | I-A1 … I-A8 | |
| Empty cell, currency | I-N1, I-C1 … I-C5 | |
| Dates | I-D1 … I-D8 | |
| Quantities, tax rate | I-Q1, I-Q2, I-P1, I-P2 | |
| Weights | I-W1 … I-W6 | |
| Pass-through, states, several lines, refusals | I-X1, I-S1 … I-S5, I-M1, I-R1, I-R2 | |
| CLI sample files | C-1 … C-7 | |
| End-to-end runner | E-A1, E-A2, E-B, E-C1, E-C2, E-D | |
| End-to-end CLI | P-1 … P-6 | |
| Never-rules | X-1 … X-5 | |
| Safe failures | N-1 … N-6 | |
| Automated | A-1 … A-4 | |

**Please also tell me:** (1) anything that was confusing in this guide; (2) any value you think should have been read differently (the stage only follows the rules in `config/interpretation_rules.json`; a different reading is a rule change that needs your decision).

## 8. Known limitations (do not report these as bugs)
- All documents are synthetic; no real-document accuracy exists or is claimed.
- Currency is never inferred from a symbol; amounts therefore have `currency.code` empty unless a code or name is printed.
- Quantity × unit price and subtotal + tax + freight checks are **not implemented** (owner decision Q5: deferred).
- Units other than kg and an explicitly worded metric tonne are unsupported; net/gross/item weights are not converted.
- Signed numbers, ranges, 2-digit years and several numbers in one cell are unsupported.
- Ambiguous item cells from Extraction carry no source reference (an Extraction 0.1 limit).
- Text-layer PDFs only (no OCR path was tested for this stage).
- Manual MVP acceptance is **pending** until you have run these tests.

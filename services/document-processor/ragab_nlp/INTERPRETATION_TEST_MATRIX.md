# Stage 05 Interpretation — Manual Test Coverage Matrix

**Status: Implemented — Pending Manual MVP Acceptance.** The *Command* column was run by the assistant on 2026-11-28 (results in section 6); the column *User result* is **empty on purpose**: it is for you to fill in after you run the test yourself. Nothing here is marked "accepted".

All inputs are **SYNTHETIC**. A PASS shows that the stage follows its written rules on those inputs; it is not an accuracy measurement. How to run everything, with explanations: [`INTERPRETATION_MANUAL_TESTING_GUIDE.md`](INTERPRETATION_MANUAL_TESTING_GUIDE.md).

Run all commands from the project root: `Set-Location "d:\منهج\year 4\graduation project"` (and `[Console]::OutputEncoding = [System.Text.Encoding]::UTF8` for `€`/`£`).

Shorthand used in the table: **RUN** = `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py`, **CLI** = `python ragab_nlp\interpretation\interpretation_stage.py`, **SAMPLES** = `ragab_nlp\evaluation\manual_review\interpretation_samples`, **OUT** = `ragab_nlp\evaluation\results\interpretation_demo`, **PDFS** = `ragab_nlp\evaluation\manual_review\demo_pdfs`.

## 1. Features and statuses covered

| Feature | Rules | Tests |
|---|---|---|
| F1 Amounts (total, subtotal, tax, freight, declared value, unit price, line amount) | INT-A1…A4 | I-A1…I-A8, C-1, C-2, C-3, C-7, E-* |
| F2 Quantities and package count | INT-Q1 | I-Q1, I-Q2, C-4, E-A1, E-B, E-C1, E-C2 |
| F3 Tax rate | INT-P1, INT-P2 | I-P1, I-P2, C-1, C-2, E-A1, E-B |
| F4 Dates | INT-D1…D4 | I-D1…I-D8, C-1, C-2, C-3, E-A1, E-A2, E-B, E-C1, E-C2 |
| F5 Currency | INT-C1…C4 | I-C1…I-C5, C-1, C-2, E-A1, E-B |
| F6 Total weight → kg | INT-W1…W6 | I-W1…I-W6, C-4, E-C1, E-C2 |
| F7 Pass-through | INT-X1 | I-X1, I-Q1, C-1, C-5, E-* |
| F8 Extraction states carried over | INT-S1 | I-N1, I-S1…I-S5, C-5, E-A1, E-C1, E-C2 |
| F9 Several lines of one field | — | I-M1 |
| F10 Safe refusal (type unresolved / unsupported / not processed) | — | I-R1, I-R2, C-6, E-D, P-6, N-4, N-6 |
| F11 Source references, rule id/version, no mutation, determinism | — | every I-/E- scenario (automatic checks), X-1…X-5 |
| F12 End-to-end with the active ML model | — | E-A1…E-D, P-1…P-6, A-4 |
| F13 Failure handling | — | N-1…N-5 |

| Interpretation status | Shown by |
|---|---|
| `interpreted` | I-A1…, I-D1…, I-W1, E-* |
| `ambiguous` | I-A5, I-D5, I-C3, I-C4, I-W3, I-W4, I-S4, E-A1, E-C2 |
| `not_present` | I-N1, I-S1, E-A1, E-C1, E-C2 |
| `not_applicable` | I-S2, C-5 |
| `unsupported` | I-A7, I-A8, I-D8, I-Q2, I-W5, I-W6, I-S5 |
| `invalid` | I-D7, I-P2, C-2 |
| `passed_through` | I-X1, I-Q1, E-* |
| `not_processed` | I-S3, C-5 |
| document-level `not_interpreted` | I-R1, I-R2, C-6, E-D, N-4 |

| Document type | Shown by |
|---|---|
| invoice | E-A1, E-A2, C-1, C-2, C-3, C-5 |
| purchase_order | E-B |
| packing_slip | E-C1, E-C2, C-4 |
| credit_note, shipping_order, goods_received_note | **Not in the manual demo** (no demo PDF); covered by the automated tests (`test_interp_integration_ml.py`: credit note train 12, goods received note test 0, shipping order validation 0, on the stored dataset readings, with the active ML model). Listed under *Known gaps* in section 5. |
| unresolved / unsupported type | E-D, I-R1, I-R2, C-6 |

## 2. Matrix A — isolated scenarios and end-to-end scenarios (generated from the runner's own expected values)

The *Expected result* column is generated from the same table the runner checks, so it cannot disagree with it. `status` is `interpretation_status`; `(INT-xx)` is the rule id. Interpreted numbers are text with a decimal point.

| Test ID | Feature | Input | Expected result | Command | PASS/FAIL criteria |
|---|---|---|---|---|---|
| I-A1 | Amounts | French amount with spaces and a decimal comma. Input raw value(s): `2 498,12 €` | total_value → **interpreted** = `2498.12` (INT-A1) [currency.status=ambiguous, currency.symbol=€, currency.code=none] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A2 | Amounts | English amount with a decimal point and a pound sign. Input raw value(s): `£720.60` | total_value → **interpreted** = `720.60` (INT-A1) [currency.code=none] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A3 | Amounts | Both marks: comma = thousands, point = decimals. Input raw value(s): `$2,356.95` | total_value → **interpreted** = `2356.95` (INT-A1) [currency.code=none] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A3` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A4 | Amounts | Both marks, the other way round. Input raw value(s): `1.857,80` | total_value → **interpreted** = `1857.80` (INT-A1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A4` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A5 | Amounts (ambiguous) | '1,234' alone: 1.234 or 1234? No other amount settles it. Input raw value(s): `1,234 €` | total_value → **ambiguous** (INT-A2) [alternatives=['1.234', '1234']] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A5` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A6 | Amounts (resolved by the document) | The same '1,234' next to an unambiguous '56,52 €' (comma decimals). Input raw value(s): `1,234 €`; `56,52 €` | total_value → **interpreted** = `1.234` (INT-A2); freight_charge → **interpreted** = `56.52` (INT-A1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A6` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A7 | Amounts (refused) | Spaces that are not a thousands grouping. Input raw value(s): `12 34 €` | total_value → **unsupported** (INT-A4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A7` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-A8 | Amounts (refused) | A signed number has no approved rule. Input raw value(s): `-5,00 €` | total_value → **unsupported** (INT-A4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-A8` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-N1 | Empty cell | A printed dash is an empty cell, NEVER zero. Input raw value(s): `–` | col_discount → **not_present** (INT-S1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-N1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-C1 | Currency | Explicit ISO code printed with the amount. Input raw value(s): `56,52 EUR` | total_value → **interpreted** = `56.52` (INT-A1) [currency.status=interpreted, currency.code=EUR, currency.rule_id=INT-C1] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-C2 | Currency | Written currency name identifying one currency. Input raw value(s): `56.52 euros` | total_value → **interpreted** = `56.52` (INT-A1) [currency.code=EUR, currency.rule_id=INT-C2] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-C3 | Currency (ambiguous) | A bare symbol never establishes a currency. Input raw value(s): `€` | currency → **ambiguous** (INT-C3) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C3` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-C4 | Currency (ambiguous) | 'dollars' names several currencies. Input raw value(s): `12.00 dollars` | total_value → **interpreted** = `12.00` (INT-A1) [currency.status=ambiguous, currency.code=none] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C4` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-C5 | Currency (no propagation) | A document-level 'EUR' is NOT applied to a bare-symbol amount. Input raw value(s): `EUR`; `56,52 €` | currency → **interpreted** = `EUR` (INT-C1); total_value → **interpreted** = `56.52` (INT-A1) [currency.code=none, currency.status=ambiguous] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-C5` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D1 | Dates | Year-first date. Input raw value(s): `2023-08-07` | dates_by_role.date → **interpreted** = `2023-08-07` (INT-D1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D2 | Dates | Explicit month name (English). Input raw value(s): `5 Mar 2025` | dates_by_role.date → **interpreted** = `2025-03-05` (INT-D1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D3 | Dates | Explicit month name (French). Input raw value(s): `1 janvier 2025` | dates_by_role.date → **interpreted** = `2025-01-01` (INT-D1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D3` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D4 | Dates | Numeric date where only one order is a valid date. Input raw value(s): `13/02/2025` | dates_by_role.date → **interpreted** = `2025-02-13` (INT-D1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D4` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D5 | Dates (ambiguous) | 02/12/2025: day/month or month/day? Both kept, none chosen. Input raw value(s): `02/12/2025` | dates_by_role.date → **ambiguous** (INT-D3) [alternatives=['2025-12-02', '2025-02-12']] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D5` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D6 | Dates (resolved by the document) | The same date next to 02/23/2025, which allows only month/day (rule N7). Input raw value(s): `02/12/2025`; `02/23/2025` | dates_by_role.date → **interpreted** = `2025-02-12` (INT-D2); dates_by_role.order_date → **interpreted** = `2025-02-23` (INT-D1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D6` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D7 | Dates (invalid) | 31 April does not exist under any reading. Input raw value(s): `31/04/2025` | dates_by_role.date → **invalid** (INT-D4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D7` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-D8 | Dates (refused) | A 2-digit year has no approved rule. Input raw value(s): `02/12/25` | dates_by_role.date → **unsupported** (INT-A4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-D8` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-Q1 | Quantities | Separate quantity columns stay separate; the unit is not interpreted. Input raw value(s): `28`; `38`; `36`; `24 - 500 ml bottles` | package_count → **interpreted** = `28` (INT-Q1); col_ordered → **interpreted** = `38` (INT-Q1); col_shipped → **interpreted** = `36` (INT-Q1); col_unit → **passed_through** = `24 - 500 ml bottles` (INT-X1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-Q1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-Q2 | Quantities (refused) | A unit glued to a quantity is not interpreted. Input raw value(s): `24 pcs` | col_quantity → **unsupported** (INT-A4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-Q2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-P1 | Tax rates | A percentage. Input raw value(s): `8,2 %` | tax_rate → **interpreted** = `8.2` (INT-P1) [unit=%] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-P1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-P2 | Tax rates (invalid) | More than 100 %. Input raw value(s): `250 %` | tax_rate → **invalid** (INT-P2) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-P2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W1 | Total weight | kg is kept, raw value and unit preserved. Input raw value(s): `12,14 kg` | total_weight → **interpreted** = `12.14` (INT-W1) [unit=kg, raw_unit=kg, factor_to_kg=1] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W2 | Total weight | A metric tonne is converted only with explicit wording. Input raw value(s): `2.5 metric ton` | total_weight → **interpreted** = `2500.0` (INT-W2) [factor_to_kg=1000] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W3 | Total weight (ambiguous) | A bare 'tons' may be short, long or metric: no conversion. Input raw value(s): `2.5 tons` | total_weight → **ambiguous** (INT-W3) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W3` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W4 | Total weight (ambiguous) | No unit: kg is never assumed. Input raw value(s): `12` | total_weight → **ambiguous** (INT-W4) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W4` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W5 | Total weight (refused) | A unit outside the approved table (pounds). Input raw value(s): `12 lbs` | total_weight → **unsupported** (INT-W5) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W5` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-W6 | Total weight (refused) | Net weight is not Total Weight: no conversion rule. Input raw value(s): `5 kg`; `11 kg` | net_weight → **unsupported** (INT-W6); total_weight → **interpreted** = `11` (INT-W1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-W6` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-X1 | Pass-through | Names, references, payment terms and item codes stay exactly as extracted. Input raw value(s): `Union Sports SAS`; `PO-55120`; `Net 30`; `BK-\nR89B-44`; `Road-250 Black, 44` | supplier_name → **passed_through** = `Union Sports SAS` (INT-X1); po_number → **passed_through** = `PO-55120` (INT-X1); payment_terms → **passed_through** = `Net 30` (INT-X1); col_item_code → **passed_through** = `BK-\nR89B-44` (INT-X1); col_description → **passed_through** = `Road-250 Black, 44` (INT-X1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-X1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-S1 | Extraction states | not_present stays not_present. Input raw value(s): `None` | incoterms → **not_present** (INT-S1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-S2 | Extraction states | not_applicable is carried over, never invented. Input raw value(s): `None` | freight_charge → **not_applicable** (INT-S1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S2` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-S3 | Extraction states | A page Extraction could not process is not_processed, NEVER not_present. Input raw value(s): `None` | total_value → **not_processed** (INT-S1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S3` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-S4 | Extraction states (ambiguous) | An ambiguous extraction is never promoted; alternatives kept. Input raw value(s): `None` | total_value → **ambiguous** (INT-S1) [alternatives=['12,00 €', '120,0 €']] | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S4` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-S5 | Extraction states (refused) | An unexpected extraction state interprets nothing. Input raw value(s): `10,00 €` | total_value → **unsupported** (INT-S1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-S5` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-M1 | Several lines of one field | Two tax lines are interpreted separately (never summed). Input raw value(s): `1,70 €`; `16,97 €` | tax_amount#0 → **interpreted** = `1.70` (INT-A1); tax_amount#1 → **interpreted** = `16.97` (INT-A1) | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-M1` | Scenario prints `-> PASS` and `RESULT: 1/1 scenarios PASS`; exit code 0 |
| I-R1 | Safe refusal | type_unresolved Extraction: no field is interpreted | status = `not_interpreted`; header_fields = `{}`; items = `[]` | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-R1` | `-> PASS`, `1/1 scenarios PASS`, exit code 0 |
| I-R2 | Safe refusal | unsupported_type Extraction: no field is interpreted | status = `not_interpreted`; header_fields = `{}`; items = `[]` | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only I-R2` | `-> PASS`, `1/1 scenarios PASS`, exit code 0 |
| E-A1 | End-to-end (active ML) | `demo_A1_invoice.pdf` (Invoice (French layout): amounts, tax rate, items; both dates ambiguous) | total_value → interpreted `2498.12`; total_before_tax → interpreted `2260.74`; freight_charge → interpreted `56.52`; tax_amount → interpreted `180.86`; tax_rate → interpreted `8`; currency → ambiguous; dates_by_role.date → ambiguous; dates_by_role.order_date → ambiguous; … | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-A1` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |
| E-A2 | End-to-end (active ML) | `demo_A2_invoice.pdf` (Invoice (second layout)) | total_value → interpreted `1168.55`; currency → ambiguous; dates_by_role.date → ambiguous; col_amount#0 → interpreted `1030.85` | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-A2` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |
| E-B | End-to-end (active ML) | `demo_B_purchase_order.pdf` (Purchase order: pound amounts; a date resolved by its sibling) | total_value → interpreted `720.60`; subtotal → interpreted `665.68`; tax_amount → interpreted `54.92`; tax_rate → interpreted `8.2`; currency → ambiguous; dates_by_role.date → interpreted `2015-05-09`; dates_by_role.delivery_or_pickup_date → interpreted `2015-05-28`; po_number → passed_through `PO-2015-140148`; … | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-B` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |
| E-C1 | End-to-end (active ML) | `demo_C1_packing_slip.pdf` (Packing slip: total weight in kg, counts, separate quantity columns) | total_weight → interpreted `12.14`; package_count → interpreted `1`; net_weight → not_present; gross_weight → not_present; dates_by_role.date → ambiguous; col_ordered#0 → interpreted `1`; col_shipped#3 → interpreted `1` | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-C1` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |
| E-C2 | End-to-end (active ML) | `demo_C2_packing_slip_wrapped.pdf` (Packing slip with wrapped text: ambiguous cells stay ambiguous) | package_count → interpreted `28`; dates_by_role.date → interpreted `2014-07-26`; total_weight → not_present; col_description#3 → ambiguous; col_unit#3 → ambiguous; col_description#4 → ambiguous; col_ordered#3 → interpreted `38`; col_shipped#4 → interpreted `43`; … | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-C2` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |
| E-D | End-to-end (active ML) | `demo_D_safe_refusal.pdf` (Safe refusal: ML unresolved -> Extraction type_unresolved -> Interpretation not_interpreted) | ML unresolved → Extraction type_unresolved → Interpretation not_interpreted; no field interpreted | `python ragab_nlp\evaluation\manual_review\run_interpretation_demo.py --only E-D` | `-> PASS`, `1/1 scenarios PASS`, exit code 0; ML model id `tfidf-logreg-378bf20cb5e6` and threshold 0.26 shown on the first line |

## 3. Matrix B — command-line tests (sample files, PDFs), proofs and failures

CLI template for C-tests: `CLI --extraction-json SAMPLES\<file>.json --summary --out OUT\<file>.out.json`, then `"EXIT=$LASTEXITCODE"`.

| Test ID | Feature | Input | Expected result | Command | PASS/FAIL criteria |
|---|---|---|---|---|---|
| C-1 | Amounts, rate, currency code, year-first date, dash | `S1_invoice_amounts_ok.json` | total 2498.12, before tax 2260.74, freight 56.52, tax 180.86 (all INT-A1, currency ambiguous `€`); rate `8 %`→8 (INT-P1); currency field `EUR`→EUR (INT-C1); invoice number passed_through; date `2024-08-09`→`2024-08-09` (INT-D1); item quantity 3, unit price 8.27, discount `<not_present>`; summary `header {'interpreted': 7, 'passed_through': 1}; item cells {'interpreted': 2, 'not_present': 1}` | `CLI --extraction-json SAMPLES\S1_invoice_amounts_ok.json --summary --out OUT\S1_invoice_amounts_ok.out.json` | every listed value and the summary as stated; exit 0 |
| C-2 | Ambiguous and invalid (negative file) | `S2_ambiguous_amount_and_date.json` | `1,234 €` ambiguous INT-A2 with alternatives `['1.234', '1234']`; `02/12/2025` ambiguous INT-D3 with `['2025-12-02', '2025-02-12']`; `€` ambiguous INT-C3; `250 %` invalid INT-P2; summary `header {'ambiguous': 3, 'invalid': 1}` | `CLI --extraction-json SAMPLES\S2_ambiguous_amount_and_date.json --summary` | no number or date on an ambiguous line; exit 0 |
| C-3 | Resolution by same-document evidence (N7) | `S3_resolved_by_document_context.json` | `context: decimal mark … ','; numeric date order {'/': 'mdy'}`; `1,234 €`→1.234 (INT-A2); `56,52 €`→56.52; `02/12/2025`→`2025-02-12` (INT-D2); `02/23/2025`→`2025-02-23` (INT-D1) | `CLI --extraction-json SAMPLES\S3_resolved_by_document_context.json --summary` | values and rule ids as stated; exit 0 |
| C-4 | Packing slip: weight, counts, separate quantities | `S4_packing_slip_weights.json` | `type=packing_slip`; `2.5 metric ton`→2500.0 (INT-W2); package count 28 (INT-Q1); net weight `5 kg` unsupported (INT-W6); row `{'ordered': '38', 'shipped': '36'}` | `CLI --extraction-json SAMPLES\S4_packing_slip_weights.json --summary` | as stated; exit 0 |
| C-5 | Extraction states and pass-through | `S5_states_and_passthrough.json` | incoterms not_present; freight_charge not_applicable; total_value not_processed; supplier_name and payment_terms passed_through; summary `{'not_present': 1, 'not_applicable': 1, 'not_processed': 1, 'passed_through': 2}` | `CLI --extraction-json SAMPLES\S5_states_and_passthrough.json --summary` | as stated; exit 0 |
| C-6 | Safe refusal | `S6_type_unresolved.json` | `not_interpreted (extraction status 'type_unresolved': …)`, no field | `CLI --extraction-json SAMPLES\S6_type_unresolved.json --summary` | message as stated; exit **1** |
| C-7 | Own value (optional) | S1 with `2 498,12 €` replaced by `1.234,5 EUR`, then by `12 34 €` | `1234.5` INT-A1 currency EUR interpreted; then `unsupported` INT-A4 | the block in the guide, section 3 (C-7) | answers follow the F1–F6 rules |
| P-1 | End-to-end CLI, invoice | `PDFS\demo_A1_invoice.pdf` | type invoice; as E-A1 | `CLI --pdf PDFS\demo_A1_invoice.pdf --summary --out OUT\demo_A1.json` | first line `interpreted (ok)  type=invoice`; exit 0 |
| P-2 | End-to-end CLI, invoice 2 | `PDFS\demo_A2_invoice.pdf` | as E-A2 | `CLI --pdf PDFS\demo_A2_invoice.pdf --summary --out OUT\demo_A2.json` | as E-A2; exit 0 |
| P-3 | End-to-end CLI, purchase order | `PDFS\demo_B_purchase_order.pdf` | type purchase_order; `context: decimal mark … '.'; numeric date order {'/': 'mdy'}`; `£720.60`→720.60 `p1 b[31]`; `05/09/2015`→`2015-05-09` INT-D2 `p1 b[14]`; summary `header {'passed_through': 7, 'interpreted': 6, 'ambiguous': 1, 'not_present': 4}; item cells {'passed_through': 4, 'interpreted': 6}` | `CLI --pdf PDFS\demo_B_purchase_order.pdf --summary --out OUT\demo_B_interpretation.json` | as stated; exit 0 |
| P-4 | End-to-end CLI, packing slip | `PDFS\demo_C1_packing_slip.pdf` | `12,14 kg`→12.14 INT-W1; package count 1; date ambiguous | `CLI --pdf PDFS\demo_C1_packing_slip.pdf --summary --out OUT\demo_C1.json` | as E-C1; exit 0 |
| P-5 | End-to-end CLI, wrapped packing slip | `PDFS\demo_C2_packing_slip_wrapped.pdf` | ambiguous description/unit cells stay ambiguous; `26.07.2014`→`2014-07-26` | `CLI --pdf PDFS\demo_C2_packing_slip_wrapped.pdf --summary --out OUT\demo_C2.json` | as E-C2; exit 0 |
| P-6 | End-to-end CLI, safe refusal | `PDFS\demo_D_safe_refusal.pdf` | `not_interpreted (extraction status 'type_unresolved' …)` | `CLI --pdf PDFS\demo_D_safe_refusal.pdf --summary` | message as stated; exit **1** |
| X-1 | Downstream compatibility (keys) | `OUT\demo_B_interpretation.json` (from P-3) | `records: 28   records missing a required key: 0` | guide section 5, X-1 | 0 missing |
| X-2 | Source reference and raw value preserved | P-3 result vs `extraction_stage.py --pdf … --out` | `header fields with identical raw value and source reference: 18 ; different: 0` | guide section 5, X-2 | 0 different |
| X-3 | Determinism | P-3 run twice | `identical: True` (same SHA-256 hash) | guide section 5, X-3 | True |
| X-4 | Input not modified | any I-/E- scenario | check line `input not modified` shows PASS (inside `checks n/n`) | any `RUN --only <id>` | no `FAILED:` line |
| X-5 | Extraction unchanged by Interpretation | any E- scenario | check `Extraction output not modified by Interpretation` PASS | `RUN --only E-B` | no `FAILED:` line |
| N-1 | Missing ML model → error, no fallback | empty models folder | `ERROR: The primary ML document-type classifier is not available … The rule-based classifier is NOT used instead` | guide section 6, N-1 | exit **2**, no result printed |
| N-2 | Missing input file | `nofile.json` | `ERROR: cannot interpret 'nofile.json': FileNotFoundError …`, no traceback | guide section 6, N-2 | exit **2** |
| N-3 | Wrong JSON kind | `{"stage": "reading"}` | `ERROR: … needs the result of Stage 04 Extraction (stage == 'extraction')` | guide section 6, N-3 | exit **2** |
| N-4 | Not a PDF | a text file named `fake.pdf` | `not_interpreted (extraction status 'not_processed' …)` | guide section 6, N-4 | exit **1**, no field |
| N-5 | Two inputs at once | `--extraction-json a.json --pdf b.pdf` | `error: argument --pdf: not allowed with argument --extraction-json` | guide section 6, N-5 | exit **2** |
| N-6 | Unresolved type | E-D, P-6, C-6 | `not_interpreted` | see those tests | exit **1** |
| A-1 | Stage 05 automated tests | `ragab_nlp\tests\interpretation` | `179 passed` | `python -m pytest ragab_nlp\tests\interpretation -q -p no:cacheprovider` | 0 failed |
| A-2 | Earlier stages unchanged | `tests\extraction`, `tests\understanding` | all passed | `python -m pytest ragab_nlp\tests\extraction ragab_nlp\tests\understanding -q -p no:cacheprovider` | 0 failed |
| A-3 | Whole project | `ragab_nlp\tests` | `684 passed` | `python -m pytest ragab_nlp\tests -q -p no:cacheprovider` | 0 failed |
| A-4 | ML configuration preserved | any E-/P- run | `model tfidf-logreg-378bf20cb5e6`, `threshold 0.26` on the chain line | `RUN --only E-B` | both values appear |
| Q-1 | Whole demo | all 47 scenarios | `RESULT: 47/47 scenarios PASS (529 checks)` and exit 0; report in `OUT\interpretation_demo_report.md` | `RUN` | 47/47 |

## 4. Numeric and date edge cases (all inside Matrix A)

| Edge case | Test |
|---|---|
| decimal comma with space thousands | I-A1 |
| decimal point with currency symbol | I-A2, I-A3 |
| both separators, either order | I-A3, I-A4 |
| one separator, three digits (`1,234`): ambiguous alone | I-A5 |
| same, resolved by another amount of the document | I-A6, C-3 |
| spaces that are not thousands groups | I-A7 |
| sign | I-A8 |
| dash as empty cell, not zero | I-N1 |
| percentage within and outside 0–100 | I-P1, I-P2 |
| date: year-first, month names (EN, FR), only-one-valid order | I-D1…I-D4 |
| date: ambiguous, resolved by the document, impossible, 2-digit year | I-D5, I-D6, I-D7, I-D8 |
| weight: kg, metric tonne, bare tons, no unit, pounds, net weight | I-W1…I-W6 |
| currency: ISO code, written name, bare symbol, "dollars", no propagation | I-C1…I-C5 |
| several tax lines | I-M1 |

## 5. Coverage summary

| Item | Count / state |
|---|---|
| Features implemented | 13 (F1–F13, section 1), 23 rules (INT-A1…A4, Q1, P1, P2, D1…D4, C1…C4, W1…W6, X1, S1), 8 statuses |
| Tested automatically | 179 Stage 05 tests (109 readers; 32 stage contract on hand-built records; 38 end-to-end with the active ML model on stored dataset readings, including the CLI); plus the 505 earlier tests unchanged: **684 passed** on 2026-11-28 |
| Demo scenarios run by the assistant | 47 (41 isolated, 6 end-to-end), 529 checks, 47/47 PASS (2026-11-28) |
| Manual tests defined for you | 41 + 6 (runner scenarios) + C-1…C-7 + P-1…P-6 + X-1…X-5 + N-1…N-6 + A-1…A-4 + Q-1 |
| **Tested manually by the user** | **0 — none yet** |
| **Awaiting the user's verification** | **all of the above** |
| Document types shown in the manual demo | invoice, purchase_order, packing_slip, unresolved. credit_note, shipping_order and goods_received_note: automated only |
| Known gaps | (1) credit note, shipping order and GRN have no demo PDF in the manual material; (2) quantity × unit price and subtotal/tax/freight consistency checks deferred by the owner (Q5); (3) no real documents; (4) no OCR page path tested; (5) weight units beyond kg and an explicit metric tonne, signed numbers, ranges, 2-digit years unsupported; (6) ambiguous item cells carry no source reference (Extraction 0.1 limit); (7) currency is never inferred from a symbol, so most amounts have no currency code |

## 6. Results run by the assistant on 2026-11-28 (not manual acceptance)

| Command | Result |
|---|---|
| `python -m pytest ragab_nlp\tests -q -p no:cacheprovider` | 684 passed |
| `python -m pytest ragab_nlp\tests\interpretation -q -p no:cacheprovider` | 179 passed |
| `RUN` (all) | 47/47 scenarios PASS (529 checks), exit 0 |
| every PowerShell block of the manual guide, run in one fresh session | all gave the expected output (C-1…C-6 and P-1…P-6 run individually as well) |

## 7. Your results

Mark each group PASS or FAIL in the results sheet at the end of the manual guide (section 7). Status of manual acceptance: **pending**.

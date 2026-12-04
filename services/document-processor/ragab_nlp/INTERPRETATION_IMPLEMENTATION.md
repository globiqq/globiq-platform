# Stage 05 Interpretation 0.1 — Implementation

**Status: Implemented — Pending Manual MVP Acceptance** (2026-11-28). Rules version `interp-0.1.0`. All evidence is from synthetic documents; no real-document accuracy is claimed.

Companion documents: [`INTERPRETATION_MANUAL_TESTING_GUIDE.md`](INTERPRETATION_MANUAL_TESTING_GUIDE.md), [`INTERPRETATION_TEST_MATRIX.md`](INTERPRETATION_TEST_MATRIX.md), [`INTERPRETATION_MVP_CLOSURE.md`](INTERPRETATION_MVP_CLOSURE.md).

## 1. Purpose and boundaries

Stage 05 reads the **Stage 04 Extraction result** (`"stage": "extraction"`) and adds a typed, rule-based interpretation next to every raw value. It never reads the PDF, Reading or Understanding output directly, and it does not change them.

| It does | It does not |
|---|---|
| Interpret typed amounts, quantities, tax rates, dates, currency (only when printed), total weight in kg (owner decision Q1) | Change names, references, descriptions, payment terms or any unsupported field (they are `passed_through`) |
| Keep every Extraction state; add a separate `interpretation_status` (Q6) | Turn an ambiguous value into a confirmed one, or `not_present` into 0 |
| Keep raw value, source reference, rule id and rule version on every record | Infer a currency code from `€`, `$`, `£` (Q4) |
| Refuse documents whose type is unresolved/unsupported | Check quantity × unit price or subtotal + tax + freight (deferred, Q5) |
| Stay deterministic and idempotent; never mutate its input | Implement Stage 06 Evidence, Stage 07 Output, comparison, L/C compliance or approval |

The active ML classifier (`tfidf-logreg-378bf20cb5e6`, TF-IDF + Logistic Regression, C=1, threshold 0.26), Reading, OCR, Understanding and Extraction are **unchanged**. The only existing file I touched outside the new Stage 05 files is documentation (README, manifest); see section 9.

## 2. Architecture

```
PDF → Intake → Reading → Understanding (ML type) → Extraction ──► Interpretation (Stage 05) ──► (Stage 06 Evidence, not built)
                                                        │               ▲
                                              Extraction JSON  ─────────┘   reads ONLY this
```

```
ragab_nlp/
├─ config/interpretation_rules.json      rules, scope, currency/weight/month tables, owner decisions Q1–Q6, deferred list
├─ interpretation/
│  ├─ interpretation_stage.py            interpret(extraction, rules), run_chain(...), CLI
│  ├─ number_reader.py                   separator policy, document decimal-mark context
│  ├─ date_reader.py                     dates, document date-order context, month names
│  ├─ currency_reader.py                 ISO codes, written names, bare symbols
│  └─ weight_reader.py                   total weight to kg
├─ tests/interpretation/                 179 tests
├─ evaluation/manual_review/run_interpretation_demo.py     47-scenario demo runner with real PASS/FAIL
└─ evaluation/manual_review/interpretation_samples/        six hand-made Extraction inputs (synthetic)
```

Flow inside `interpret()`:
1. Validate the input is an Extraction result (otherwise `ValueError`; the CLI turns it into a one-line error, exit 2).
2. If the Extraction status is `type_unresolved`, `unsupported_type` or `not_processed` → document status `not_interpreted`, no field.
3. Build the **document context** from every *unambiguous* amount and date of the same document: the decimal mark (`,` / `.` / none / `conflict`) and the numeric date order per separator. Ambiguous values never feed the context.
4. For each header field, each instance of a multi-line field, and each item cell: classify it by scope (amount, count, percent, currency, date, total weight, unsupported weight, pass-through), apply the **state rule (INT-S1)** first, then the **value rule**.
5. Return the result: deep copies only; the input is untouched.

CLI (`interpretation_stage.py`): one of `--pdf`, `--reading-json`, `--extraction-json`; `--summary`, `--out`, `--type-method`, `--models-dir`, `--declared-type`. Exit codes: **0** interpreted (fields may still be ambiguous), **1** document refused (`not_interpreted`), **2** error (missing ML model with no rules fallback; unreadable file; JSON that is not an Extraction result; invalid arguments). JSON files with a UTF-8 byte-order mark are accepted.

## 3. Statuses

| `interpretation_status` | Meaning |
|---|---|
| `interpreted` | A rule derived a value |
| `ambiguous` | Several readings; alternatives listed; no value |
| `not_present` | Extraction found nothing / printed dash (never 0) |
| `not_applicable` | Extraction marked the field not applicable |
| `unsupported` | No approved rule covers the value; raw kept |
| `invalid` | Understood but impossible (31 April; rate > 100 %) |
| `passed_through` | Left unchanged by design *(proposal beyond the owner's list)* |
| `not_processed` | Extraction could not process the page; never reported as not present *(proposal beyond the owner's list)* |

Document level: `interpreted` or `not_interpreted`. Extraction states (`extracted`, `ambiguous`, `not_present`, `not_applicable`, `not_processed_failed`) are kept untouched in `extraction_state`.

## 4. Rules (`config/interpretation_rules.json`, 23 rules)

| Id | Rule |
|---|---|
| INT-A1 | Amount read from its own structure: both `,` and `.` → the last is the decimal mark (the other must be a valid thousands mark); one mark followed by 1, 2 or 4+ digits → decimal; repeated marks or space groups of three → thousands |
| INT-A2 | One mark followed by exactly three digits (`1,234`) is structurally ambiguous; resolved only by the unambiguous amounts of the same document (all agreeing); otherwise ambiguous with both alternatives |
| INT-A3 | A printed dash is an empty cell, never zero. *Applied through INT-S1:* Extraction already reports a dash cell as `not_present`; a dash handed over as a value would be `unsupported` (INT-A4), never 0 |
| INT-A4 | Signed numbers, several numbers in one value, unrecognised layout, spaces that are not groups of three → unsupported |
| INT-Q1 | Quantity or count read as a number with the same separator policy; the unit of measure is not interpreted |
| INT-P1 / P2 | Percentage `8,2 %` → 8.2; outside 0–100 → invalid |
| INT-D1 | Year-first dates and explicit month names (English, French) are interpreted when valid; a numeric date where only one order is valid is interpreted |
| INT-D2 | A numeric date valid in both orders is resolved only by another numeric date with the **same separator** in the same document that allows exactly one order (owner rule N7) |
| INT-D3 | Otherwise ambiguous; both candidate dates kept; language/locale never used |
| INT-D4 | Not a valid date under any reading → invalid |
| INT-C1 / C2 | ISO code printed with the value, or a written name that identifies exactly one currency |
| INT-C3 | Bare symbol (`€ $ £ ¥`) never establishes a currency; ambiguous |
| INT-C4 | A document-level currency code is recorded in the context but **not** applied to bare-symbol amounts |
| INT-W1 / W2 | Total weight: kg → kg (factor 1); explicit `metric ton`/`tonne` → ×1000 |
| INT-W3 / W4 | Bare `t`/`ton`/`tons` → ambiguous; missing unit → ambiguous, kg never assumed |
| INT-W5 / W6 | Other units → unsupported; net, gross and item weights are not Total Weight → unsupported |
| INT-X1 | Everything outside the scope is passed through exactly |
| INT-S1 | Extraction states carry over (`not_processed_failed` → `not_processed`; ambiguous stays ambiguous with Extraction's alternatives; unexpected state → unsupported) |

**Scope** (what is interpreted), from the config: amounts `total_value, subtotal, total_before_tax, total_after_tax, tax_amount, freight_charge, declared_value`; count `package_count`; percent `tax_rate`; currency `currency`; dates `dates_by_role.*` and `receipt_date`; total weight `total_weight`; unsupported weights `net_weight, gross_weight`; item amount columns `col_unit_price, col_amount, col_discount, col_declared_value`; item quantity columns `col_quantity, col_ordered, col_shipped, col_backordered, col_received, col_rejected, col_accepted`; item weight `col_weight` (unsupported). Everything else passes through.

A field with several lines (for example two tax lines) is interpreted line by line (`instances`); the group status is the most severe (invalid > unsupported > ambiguous > not_processed). Lines are never summed.

## 5. Output contract

Top level: `stage` (`interpretation`), `version`, `rules_version`, `status`, `reason`, `document_id`, `source`, `extraction{status, reason, version}`, `document_identity`, `context{decimal_mark_from_unambiguous_amounts, amounts_used_for_that_evidence, numeric_date_order_by_separator, document_currency_code, document_currency_code_note}`, `header_fields`, `items[{table_ids, column_ids, rows[{row_id, page_number, table_id, alignment, cells}]}]`, `summary`, `notes`, `deferred_enhancements`. No timestamps: identical input gives byte-identical output.

Every record (header field, instance or item cell): `field_id`, `level`, `raw_value`, `extraction_state`, `interpretation_status`, `interpreted_value` (numbers as decimal **strings**, dates ISO `YYYY-MM-DD`), `interpreted_type`, `unit`, `reason`, `alternatives`, `assumptions`, `rule_id`, `rule_version`, `evidence` (copied from Extraction). Amounts add `currency{status, code, symbol, rule_id, reason}`; weights add `raw_unit`, `factor_to_kg`, `raw_number`; item cells add `row_id`, `column_label`, `original_field_name`; multi-line fields add `label_quote` per instance.

## 6. Compatibility with the six document types

The rules are keyed on field ids and item column ids, not on document types, so invoice, purchase_order, packing_slip, credit_note, shipping_order and goods_received_note use the same code. Demonstrated manually on invoice, purchase_order and packing_slip (demo PDFs), and automatically (active ML model, stored dataset readings) also on credit_note (train 12), goods_received_note (test 0, month-name dates) and shipping_order (validation 0, total weight 11.53 kg). Unresolved and unsupported types are refused.

## 7. Verified facts used as expected values (synthetic documents, real runs)

Invoice A1: `2 498,12 €` → 2498.12, unit prices 2247.88 / 8.27, both dates ambiguous. Purchase order 1361: total 720.60, subtotal 665.68, tax 54.92, rate 8.2, `05/09/2015` → 2015-05-09 (INT-D2, because `05/28/2015` allows only month/day). Packing slip 0: total weight 12.14 kg. Packing slip 4407: four ambiguous cells (description and unit of two rows) stay ambiguous. Credit note 12: total 744.95, rate 9.6. GRN 0: dates 2025-04-28 and 2025-04-16. Shipping order validation 0: total weight 11.53 kg.

## 8. Tests

| File | Tests | What |
|---|---|---|
| `tests/interpretation/test_interp_readers.py` | 109 | numbers, dates, currency, weight in isolation (positive, negative, edge) |
| `tests/interpretation/test_interp_stage_contract.py` | 32 | hand-built Extraction records: all 8 statuses, no mutation, idempotence, no promotion of ambiguity, dash ≠ zero, no currency propagation, context resolution, multi-line fields, refusals, input validation, deferred checks absent, config consistency |
| `tests/interpretation/test_interp_integration_ml.py` | 38 | Extraction → Interpretation with the **active ML model** on stored dataset readings (invoice, PO, packing slip, credit note, GRN, shipping order, unresolved), explicit expected values, CLI behaviour, Extraction output unchanged |

Results on 2026-11-28: `tests/interpretation` **179 passed**; whole project **684 passed** (the earlier 505 unchanged + 179). No test was modified to make it pass. Demo runner: 47/47 scenarios (529 checks) PASS.

Bugs found and fixed during development (each now covered by a test): numbers such as `.5` or `5,` were read as 5 (a separator touching the number); ambiguous Extraction cells lost their `None` ("may be empty") alternative; a test assumed an `evidence` key that Extraction does not give to ambiguous cells; the CLI crashed with a traceback on a missing/wrong JSON file and rejected a BOM-prefixed file.

## 9. Files created or modified

**Created:** `config/interpretation_rules.json`; `interpretation/{interpretation_stage,number_reader,date_reader,currency_reader,weight_reader}.py`; `tests/interpretation/{test_interp_readers,test_interp_stage_contract,test_interp_integration_ml}.py`; `evaluation/manual_review/run_interpretation_demo.py`; `evaluation/manual_review/interpretation_samples/S1…S6*.json`; `evaluation/results/interpretation_demo/` (demo report, written by the runner); the four `INTERPRETATION_*.md` documents.

**Modified (documentation only):** `README.md` (Stage 05 statements, folder tree, section 11.6, limitations); `config/manifest.json` (file list, implementation status, owner decisions Q1–Q6, history entry, OI-28, OI-29). The `config_version` stays `0.4.1`: the new config file is purely additive (precedent: the 2026-11-24 amendment); the owner may decide that the version policy requires a bump (OI-28).

**Not touched:** the ML model, its threshold, Intake, Reading, OCR, Understanding, Extraction, `documentation/`, datasets, sample PDFs, `prepearing_for_the_project/Trying_company_data.py`.

## 10. Deferred enhancements (not implemented)

DEF-1 quantity × unit price = line amount; DEF-2 subtotal + tax + freight = total (both owner-deferred, Q5). Recorded as limits (my proposals, not owner decisions): DEF-3 more weight units and net/gross conversion; DEF-4 signed numbers, parenthesised negatives, ranges, periods; DEF-5 propagating a document-level currency code; DEF-6 currency from a bare symbol under an explicit owner exception.

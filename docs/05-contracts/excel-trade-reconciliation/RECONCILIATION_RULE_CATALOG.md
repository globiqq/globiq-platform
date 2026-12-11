# Reconciliation rule catalogue (xl-rules/0.1)

Source of truth: `excel_reconciliation/rules.py` (the result embeds the catalogue). Direction: **every signed difference is B − A**.

## Status vocabulary

| Status | Meaning |
|---|---|
| `MATCH` | equal (exact decimal; or differs by ≤ 0.000001 where a side is a stored binary float, noted `FLOAT_PRECISION_ONLY`; or both empty). Kept for audit only — never a finding, never highlighted. |
| `MISMATCH` | both readable, comparable and different |
| `MISSING` | an item or a value is present on one side only |
| `AMBIGUOUS` | more than one reading (duplicate rows, `1,020`, unresolved event kinds) |
| `NOT_COMPARABLE` | unreadable (error cell, formula without stored result, invalid) or declared units/currencies differ |
| `REQUIRES_REVIEW` | an observation that needs a person (returns, calculation checks, totals spanning returns) |

## Matching

| Rule | Behaviour |
|---|---|
| `XR-MATCH-ITEM-CODE` | exact match on the normalized code (trim, collapse spaces, upper-case; leading zeros and punctuation kept); row order irrelevant |
| `XR-ITEM-MISSING` | code on data rows of one workbook only → `MISSING` |
| `XR-ITEM-DUPLICATE` | code on several rows of one workbook → `AMBIGUOUS`, item not compared |
| `XR-ITEM-NO-IDENTIFIER` | row with figures but no / unreadable code → `MISSING` / `NOT_COMPARABLE` |

Rows above the header are ignored; totals rows (column `SUM` formulas or a "Total" label) and text-only notes are excluded and listed in the result.

## Field comparisons (matched items, only when the role is mapped in both workbooks)

`XR-QTY-PO`, `XR-PRICE-UNIT-COST`, `XR-PRICE-RETAIL`, `XR-AMT-PO`, `XR-QTY-RECEIVED` (mapped column, or the sum of the row's RECEIPT event cells; `AMBIGUOUS` if an UNRESOLVED dated cell is filled), `XR-AMT-RECEIVED`, `XR-QTY-OUTSTANDING`, `XR-AMT-OUTSTANDING`, `XR-QTY-RECORDED-TOTAL`. Units: `XR-UNIT-CONFLICT`; currencies: `XR-CURRENCY-CONFLICT`; float note: `XR-NUM-FLOAT-PRECISION`. Fields mapped on one side only are reported in `coverage` and never compared.

## Returns and events

`XR-RETURN-RECORDED` (one finding per item with returns; quantity and reason quoted; never netted), `XR-RETURN-UNPARSED` (return cell kept as raw text), `XR-RETURN-QTY-CONSISTENCY` (the same return written as a number and as `qty (reason)` for the same date: agree / differ), `XR-EVENT-UNRESOLVED`.

## Calculation checks

`XR-CALC-FORMULA` (recognised same-row formula recomputed exactly from stored values vs its stored result), `XR-CALC-PRODUCT` (typed amount vs quantity × unit cost — an assumption, labelled), `XR-CALC-TOTAL-SPANS-RETURNS` (a total/balance formula including return columns).

## Explanations (typed)

| Type | Meaning | Produced by |
|---|---|---|
| `OBSERVED_DIFFERENCE` | what the workbooks actually record | every finding |
| `RECORDED_REASON` | a reason written in the source, quoted (e.g. "wrong barcode") — not a verified cause | `XR-RETURN-RECORDED` |
| `POSSIBLE_EXPLANATION` | a deterministic coincidence supported by evidence — not proof | `XE-RETURN-QTY-EQUALS-DIFF`, `XE-SCHEDULE-QTY-EQUALS-DIFF`, `XE-RETURN-AMOUNT-EQUALS-DIFF`, `XE-PRICE-DRIVES-AMOUNT`, `XE-QTY-DRIVES-AMOUNT`, `XE-RECEIVED-DRIVES-OUTSTANDING`, `XE-STALE-STORED-RESULT`, `XE-KEY-VARIANT` |
| `UNKNOWN_REASON` | no recorded reason and no deterministic explanation | otherwise |

## Categories (navigator)

Quantity mismatch, Financial difference, Missing item, Duplicate item, Outstanding difference, Returns / exceptions, Calculation check, Missing or ambiguous data. A non-`MISMATCH` comparison problem is always filed under "Missing or ambiguous data".

# Column mapping policy (xl-mapping 0.1)

The engine **proposes**; the user **confirms**. A reconciliation is refused (`MAPPING_NOT_CONFIRMED`) unless each workbook's mapping is explicitly confirmed in the request.

## Roles

| Role | Compared across workbooks | Notes |
|---|---|---|
| `ITEM_CODE` | match key | exactly one per workbook (`ITEM_CODE_REQUIRED`) |
| `DESCRIPTION`, `SECONDARY_IDENTIFIER`, `PRODUCT_CATEGORY` | no | shown as context and supporting evidence |
| `PO_QUANTITY` | yes | quantity |
| `UNIT_COST`, `UNIT_RETAIL_PRICE` | yes | unit price (currency policy applies) |
| `PO_AMOUNT`, `RECEIVED_AMOUNT`, `OUTSTANDING_AMOUNT` | yes | monetary amount |
| `RECEIVED_QUANTITY` | yes (or derived from RECEIPT events) | quantity |
| `OUTSTANDING_QUANTITY` | yes | quantity |
| `RECORDED_TOTAL_QUANTITY` | only if mapped in both | a total whose meaning is unresolved |
| `MONETARY_AMOUNT_UNRESOLVED` | no | amount whose basis is unknown |
| `DATED_QUANTITY` + event kind `RECEIPT` / `SCHEDULE` / `RETURN` / `UNRESOLVED` | via derived received quantity, returns, timeline | each dated column is classified individually |
| `RETURN_EXPRESSION` | returns | cells like `48 (wrong barcode)` |
| `RETURN_REASON`, `CURRENCY`, `UNIT_OF_MEASURE` | context | per-row text columns |
| `IGNORE`, `UNRESOLVED` | no | unknown semantics stay unresolved |

Single-use roles may be mapped once (`DUPLICATE_ROLE`). Document-level declarations: currency (three letters or unresolved), unit of measure (short code or unresolved), date order for text dates (`DMY`, `MDY` or unresolved).

## How proposals are made

1. **Header row**: among the first 10 rows, the row with the most recognised header cells (synonyms count 2, dates 1).
2. **Sheet**: the visible sheet with the most proposed columns (+10 if it has an item code). A tie is left to the user (`TIE_USER_MUST_CHOOSE`).
3. **Column rules**, in order: `XM-HDR-DATE` (a date cell header → `DATED_QUANTITY`, kind `UNRESOLVED`), `XM-HDR-RETURN` (date text + "return" → `RETURN_EXPRESSION` when most cells read as `qty (reason)`, else `DATED_QUANTITY` kind `RETURN`), `XM-HDR-DATED` (date text → `DATED_QUANTITY`, kind `UNRESOLVED`), `XM-HDR-SYN` (exact catalogued synonym after lower-casing and removing punctuation), then the formula pass `XM-FORMULA-PRODUCT` (`qty × unit cost` → the matching amount), `XM-FORMULA-SUM` (`SUM` over a row range → `RECORDED_TOTAL_QUANTITY`, flagged when the range includes return columns), `XM-FORMULA-BALANCE` (`PO qty − received/total` → `OUTSTANDING_QUANTITY`).
4. Everything else stays `UNRESOLVED`. Fuzzy matching of header text is deliberately not used (misspelt discovery headers are left for the user).

Receipt versus schedule is **never** decided from a date. A dated column stays `UNRESOLVED` until the user sets its kind; unresolved dated quantities make the derived received quantity `AMBIGUOUS` rather than guessing.

## What the effective mapping records

For each mapped column: letter, header cell and text, role, event kind and event date (with its status), the original proposal, and the decision (`USER_CONFIRMED_PROPOSAL` or `USER_SET`). The effective mapping is part of `reconciliation.json`.

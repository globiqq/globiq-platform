# Document identity policy

Every identity statement is either evidence-backed and confirmed by the user, a label the user typed, or unresolved. Nothing is inferred from the file name, and no company name is ever invented.

## Recorded for each workbook

| Item | Source | Status values |
|---|---|---|
| Original file name | the upload's label (last path segment, sanitised) | display only; `filename_used: false` everywhere |
| Content SHA-256 | computed from the bytes on receipt | bound to every cell reference |
| Proposed document type | header signature (`XI-HEADER-SIGNATURE`): `PO_OUTSTANDING_SCHEDULE` or `PO_RECEIPT_STATUS`, with the header cells that support it | `PROPOSED` / `UNRESOLVED` (discovery labels, not accounting definitions) |
| Represented company | a labelled cell in the first 12 rows matching `Supplier:`, `Vendor:`, `Buyer:`, `Customer:`, `Company:` (`XI-LABELLED-CELL`) | `PROPOSED_FROM_SOURCE_LABEL` → `USER_CONFIRMED_FROM_SOURCE` when the user ticks it; otherwise `USER_PROVIDED_LABEL_UNVERIFIED` (typed) or `UNRESOLVED` |
| Issuer (who prepared the file) | a labelled cell `Prepared by:`, `Issued by:`, `Issuer:` | `PROPOSED_FROM_SOURCE_LABEL_UNCONFIRMED`, `USER_PROVIDED_LABEL_UNVERIFIED`, `UNRESOLVED` |
| Company role | user selection | `BUYER`, `SUPPLIER`, `UNRESOLVED` |

The issuer and the represented company are kept apart: a supplier may prepare a statement about a buyer's order, and the figures may represent either side.

## Rules

1. The file name never feeds the engine (test: `test_names_never_feed_the_engine`; renaming a workbook to `ACME Supplier LLC invoice.xlsx` leaves its identity unresolved).
2. A source candidate is shown with its sheet and cell; confirming it records that cell as evidence.
3. A typed organization label is allowed for local synthetic experiments and is always labelled unverified.
4. The company role is never derived from the layout.
5. Labels are cleaned (control characters and angle brackets removed, at most 80 characters).

In the synthetic golden path, Document A has no labelled cell (identity typed: "Synthetic Buyer Co. (test label)", unverified) and Document B has `Supplier: SYNTHETIC SUPPLIER TRADING CO (TEST DATA)` in `A1` (confirmed from source).

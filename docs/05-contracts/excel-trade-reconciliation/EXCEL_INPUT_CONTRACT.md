# Excel input contract (xl-intake 0.1)

## Accepted

An unencrypted, macro-free Office Open XML workbook (`.xlsx`), at most **5 MB**, with at most 20 worksheets, 5,000 rows and 120 columns per worksheet and 250,000 non-empty cells. Synthetic or test data only (the tester attests this for every run).

## Checks, in order (nothing is parsed as XML before step 7 passes)

| # | Check | Refusal code |
|---|---|---|
| 1 | Not empty; ≤ 5 MB | `EMPTY_FILE`, `FILE_TOO_LARGE` |
| 2 | Not an OLE/CFB container (legacy `.xls` or password-protected OOXML) | `LEGACY_OR_ENCRYPTED_WORKBOOK` |
| 3 | A readable ZIP package | `NOT_XLSX`, `CORRUPT_PACKAGE` |
| 4 | ≤ 400 parts; no absolute / `..` / drive part names; no encrypted parts; part ≤ 40 MB expanded; ratio ≤ 150 for parts > 1 MB; ≤ 80 MB total | `PACKAGE_TOO_COMPLEX`, `UNSAFE_MEMBER_NAME`, `ZIP_BOMB_SUSPECTED` |
| 5 | `[Content_Types].xml` and `xl/workbook.xml` present | `NOT_XLSX` |
| 6 | No `vbaProject.bin`, no ActiveX, no macro-enabled content type | `MACROS_PRESENT` |
| 7 | No `<!DOCTYPE` or `<!ENTITY` in any XML/rels/VML part (blocks XXE and entity expansion) | `XML_DTD_REFUSED` |
| 8 | openpyxl loads it twice (formulas; stored values) | `CORRUPT_WORKBOOK` |
| 9 | Worksheet and cell bounds | `NO_WORKSHEETS`, `WORKBOOK_TOO_COMPLEX` |

Ignored with a warning, never followed or opened: external links (`EXTERNAL_LINKS_IGNORED`), data connections (`DATA_CONNECTIONS_IGNORED`), embedded objects (`EMBEDDED_OBJECTS_IGNORED`).

Refusal messages never contain cell content or a path. The file name is a display label only.

## What is read

For every non-empty cell: coordinate, formula text (if any), stored value (for a formula: the cached result saved by the spreadsheet application, or "no cached value"), kind (`number`, `text`, `date`, `bool`, `error`, `empty`) and number format. Merged ranges are recorded. **Formulas and macros are never executed, recalculated or refreshed.**

## Workbook layouts seen in discovery (structure only)

* "PO outstanding details": header row 1; item id, name, product group, item code, PO quantity, unit cost, `Amount = qty × cost`; six date-cell headers; text headers `dd/mm/yyyy return` holding numbers; `TOTAL = SUM(first date … last return column)`; a balance `= PO qty − TOTAL`; an amount `= TOTAL × cost`; two more `dd/mm/yyyy return` columns holding text such as `48 (wrong barcode)`; a totals row and a merged note below the data; a second, near-identical worksheet with shifted columns.
* "Pending received": one worksheet per PO (sheet name like a PO number), a totals row **above** the header (header on row 2), item code, description, EAN, unit retail price, unit cost, PO quantity, cost, received qty, cost, outstanding qty, cost.
* Number formats carried a locale tag (`[$-10409]`), not a currency. No company name appeared in either workbook.

These are observations, not approved definitions. The synthetic fixtures reproduce these structures with invented values.

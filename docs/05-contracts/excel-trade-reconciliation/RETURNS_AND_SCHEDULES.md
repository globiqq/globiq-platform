# Returns and schedules

## Dated columns

A column whose header is a date (a true date cell, or text such as `05/03/2026 return`) is a sequence of **dated quantity events**. Each column is classified individually by the user as `RECEIPT`, `SCHEDULE`, `RETURN` or left `UNRESOLVED`. The engine never decides receipt versus schedule from the date (a future-looking date may still be a receipt recorded with a typo, and a past date may be a plan).

* Derived received quantity (when no received column is mapped) = sum of the row's filled `RECEIPT` cells, with the cells listed; empty receipt cells count as "no receipt on that date" (stated as an assumption).
* If any `UNRESOLVED` dated cell of the row is filled, the received quantity is `AMBIGUOUS` and both candidate values are shown (with vs without those cells). It is never compared as a mismatch.
* `SCHEDULE` events are not received. When an outstanding/received difference equals the item's scheduled total, `XE-SCHEDULE-QTY-EQUALS-DIFF` adds a possible explanation (e.g. a balance formula that subtracts scheduled quantities).

## Event dates

Date cells are unambiguous. Text dates: ISO `yyyy-mm-dd` is accepted; `d/m/yyyy` is `UNIQUE_INTERPRETATION` when only one of day-first/month-first is a valid date (e.g. `14/04/2026`), otherwise `AMBIGUOUS` with both candidates (e.g. `05/03/2026` → 2026-03-05 or 2026-05-03) until the user declares the workbook's date order or sets the date.

## Returns

* A return cell is a number (in a `RETURN` dated column) or an expression `quantity (reason)` (`RETURN_EXPRESSION`). The quantity and the reason text are kept exactly; the reason gets a category from its words only (`BARCODE_ISSUE_RECORDED`, `PACKAGING_DIFFERENCE_RECORDED`, `DAMAGE_RECORDED`, `EXPIRY_RECORDED`, `OTHER_RECORDED_REASON`).
* "wrong barcode" and "different package" are **recorded reasons**, not verified root causes.
* Returns are **never netted** against received, outstanding or monetary figures, and no return is assumed to have been deducted from received quantity.
* The same return written twice (number column and expression column, same date) is counted once when the quantities agree; when they differ, no total is formed and the conflict is a finding.
* A return-related quantity difference that equals a recorded return yields a `POSSIBLE_EXPLANATION` — "consistent with the return being counted in one workbook's figure and not the other's; not proven". It never claims the return caused the difference.
* Unreadable return cells (`see note`) are kept as raw text and flagged.

## Returns timeline (UI)

Every return event with item, workbook, date (ambiguity shown), quantity, the original reason text, the reason category, the exact `sheet!cell` and a link to its finding.

# Known limitations

**Scope and authority**
* Local, synthetic-data MVP. Not production, not authorized for real customer documents, not an accounting or settlement tool. No result is stored in the Backend.
* Approve, reject, close and settle are deliberately unavailable (no approved Backend service). "Acknowledge" is a per-browser-tab visual marker (session storage), not a record.

**Business rules not established** (left unresolved on purpose; see the Founder questions in the final report)
* What a "TOTAL" / balance column means when its formula includes return columns; whether returns reduce received or outstanding; whether scheduled quantities belong in a balance.
* Which dated columns are receipts versus schedules (the user decides per column).
* Currency of either workbook (never read from formats); unit of measure.
* Which workbook is authoritative for an item when they disagree.

**Engine**
* Matching is exact on the normalized item code. No fuzzy matching; spacing/punctuation variants are only suggested.
* One worksheet per workbook per run. A workbook with one sheet per PO needs one run per PO sheet.
* Header row is detected automatically within the first 10 rows and cannot be overridden in the UI (a sheet whose header row is not recognised cannot be mapped).
* Header synonyms are an explicit catalogue; misspelt headers (seen in discovery) stay unresolved for the user to map.
* Formula re-checks cover only same-row `X*Y`, `X-Y`, `X+Y`, `SUM(row range)`, `=X`. Other formulas are reported as not verifiable; nothing is recalculated.
* Description texts are not compared (wording differs legitimately between systems).
* Row-level dates (a date column per row) are not interpreted as events in 0.1.
* Possible explanations are arithmetic coincidences (e.g. a difference equal to a recorded return); they can be coincidental.
* Limits: 5 MB, 20 sheets, 5,000 rows, 120 columns, 250,000 cells; evidence windows up to 40 rows × 40 columns.

**UI**
* Large runs: the navigator lists all findings without virtualisation (fine for hundreds, not tens of thousands).
* The run view omits the full comparison list and non-return events (served by their own route and in the JSON export).
* Visual verification was done in headless Chrome only.

**Pre-existing, not caused by this work**
* 11 web tests (`tests/local`, `tests/review`) fail on `origin/main` since PR #89 (`useTheme must be used inside <ThemeProvider>`).
* `App.jsx` on `origin/main` lacks the `documents/review` and `documents/local-agent` routes (removed in `55ca2a5`); this branch restores them.
* ragab_nlp Stage 08 snapshot test failure (Founder-deferred).
* `vite.config.js` sets `server.host: true` (dev server on all interfaces); the guide uses `--host 127.0.0.1`.

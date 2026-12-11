# Evidence schema (xl-reconciliation-result/0.1)

## Result (`reconciliation.json`)

Deterministic: no clock and no run id; `content_digest` = SHA-256 of the canonical JSON of everything else. Top-level keys: `schema`, `engine` (`llm_used: false`), `authority` (`LOCAL_TEST_RUN_NON_AUTHORITATIVE`, no approval, no settlement), `direction` (`B_MINUS_A`), `documents.a|b`, `summary`, `financial_summary`, `coverage`, `findings`, `comparisons` (every compared field including matches), `matched_items`, `events_timeline`, `formula_checks`, `rules`, `limitations`, `evidence_self_check`, `content_digest`.

## Cell reference

```json
{"doc": "a", "sheet": "PO Outstanding", "cell": "E12", "row": 12, "col": 5, "column": "E",
 "raw": "48", "kind": "number", "formula": null, "header": "PO Quantity", "role": "PO_QUANTITY"}
```
`raw` is the stored value's display text (floats in shortest round-trip form, dates ISO); an empty cell is `""` with kind `empty`. The workbook is identified by `documents[doc].sha256`.

## Finding

```json
{"finding_id": "XF-0024", "category": "QUANTITY_MISMATCH", "status": "MISMATCH", "rule_id": "XR-QTY-PO", "field": "PO_QUANTITY", "label": "PO quantity",
 "item": {"key": "SYN-10010010", "description": {"a": "...", "b": "..."}, "rows": {"a": [12], "b": [3]}},
 "measure": {"kind": "QUANTITY", "unit": null, "unit_status": "UNRESOLVED"},
 "values": {"a": {"state": "VALUE", "raw": "48", "normalized": "48", "notes": [], "cells": [<ref>]}, "b": {...}},
 "difference": {"value": "12", "signed": "+12", "direction": "B_MINUS_A", "expression": "B - A = 60 - 48 = +12"},
 "explanations": [{"type": "OBSERVED_DIFFERENCE", "text": "..."}, {"type": "UNKNOWN_REASON", "text": "..."}],
 "calculation": {"rule": "...", "formula": "...", "inputs": [...], "steps": [...], "result": "12", "assumptions": [...], "unsupported": [...]},
 "evidence": {"primary": [<refs of the cells that differ>], "supporting": [<item code, description ...>]},
 "financial_conclusion": null, "related": [], "review_required": true}
```
`primary` cells are the only ones highlighted as discrepancies. `supporting` and explanation `cells` are shown on demand, outlined. Matching cells appear only in `comparisons`.

## Integrity

1. **Independent self-check** at reconciliation time: both workbooks are re-parsed from their bytes; digest, sheet, coordinate, stored value and formula are compared for every reference (golden run: 616 / 616 verified).
2. **Run binding**: on completion the SHA-256 of `a/source.xlsx`, `b/source.xlsx`, `grid_a.json`, `grid_b.json` and `reconciliation.json` are stored in `run.json`.
3. **Every read** (evidence, grid, run view, JSON export) re-hashes those files. Any mismatch → evidence `UNAVAILABLE` with `SOURCE_DIGEST_MISMATCH` / `GRID_DIGEST_MISMATCH` / `RESULT_DIGEST_MISMATCH`, the result is not shown and nothing is highlighted.
4. Each reference returned by the evidence route carries `verified` and a `reason` (`VALUE_CHANGED`, `OUTSIDE_SHEET`, `BAD_COORDINATE`, `SHEET_NOT_IN_SNAPSHOT`); only verified references are highlighted.

## Evidence route

`GET /api/local/xl/runs/<xrun>/evidence/<XF-nnnn>` →
```json
{"finding_id": "XF-0024", "integrity": {"ok": true, "problems": []},
 "documents": {"a": {"status": "VERIFIED|PARTIAL|UNAVAILABLE|NO_LOCATION", "display_name": "...", "sha256": "...",
                     "refs": [{"group": "primary|supporting|explanation", "cell": "E12", "row": 12, "col": 5, "sheet": "...", "raw": "48", "verified": true, "reason": null}],
                     "window": {"sheet": "...", "header_row": 1, "rows": [1, 10, 11, 12, 13, 14], "cols": [{"index": 1, "letter": "A"}], "max_row": 315, "max_col": 22,
                                "cells": {"E12": {"v": "48", "t": "number", "f": null}}},
                     "focus_rows": [12]}, "b": {...}}}
```
Windows are bounded (header row + up to 40 rows, up to 40 columns plus referenced columns). Other routes: see `local_agent/server.py`.

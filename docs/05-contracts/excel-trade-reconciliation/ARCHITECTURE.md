# Architecture

## Position in the Document Agent

```
                 Web app (apps/web, Vite, React)                       Local Document Agent (python -m local_agent serve, 127.0.0.1:8765)
 /dashboard/documents/local-agent        ── PDF ──►  /api/local/*      ─► orchestrator.py ─► worker.py (7 NLP stages) ─► Stage 08 ─► Stage 09 advisory   (unchanged)
 /dashboard/documents/local-agent/excel  ── XLSX ─►  /api/local/xl/*   ─► excel_flow.py   ─► excel_worker.py ─► excel_reconciliation/ (new)
 /dashboard/documents/local-agent/excel/:runId  (mapping step, then the evidence viewer)
```

The spreadsheet path is **separate** from the seven PDF stages: no workbook is forced through the PDF classifier or extractor, and no PDF module is imported by the Excel engine. The two paths share the local server, its security guards (loopback bind, Host/Origin checks, body caps, headers) and the temporary workspace root.

## Engine (`services/document-processor/excel_reconciliation/`)

| Module | Responsibility |
|---|---|
| `intake.py` | Package checks before any XML parser runs (size, OLE/encrypted, ZIP integrity, member names, ratios, macros/ActiveX, DTD/ENTITY), then two read-only openpyxl loads: formulas and stored (cached) values. Nothing is recalculated. |
| `normalize.py` | Item keys, exact decimals (floats via their shortest round-trip text), text numbers, header dates (ambiguity kept), return expressions `48 (wrong barcode)`, empty / error / no-cache states. |
| `formulas.py` | Recognises a closed set of same-row formula shapes (`X*Y`, `X-Y`, `X+Y`, `SUM(row range)`, `=X`). Used for proposals and exact re-checks. **Never executes a formula.** |
| `mapping.py` | Header-row detection, sheet scoring, column-role proposals (header synonyms, header dates, "return" headers, the column's own formulas), validation of the user-confirmed mapping. |
| `identity.py` | Document-type proposal from the header signature; company identity only from a labelled cell; effective identity after user confirmation. |
| `reconcile.py` | Matching by normalized item code, typed field comparisons with exact decimals, returns, calculation checks, typed explanations, summary, financial summary, deterministic ordering and content digest. |
| `evidence.py` | Grid snapshot, bounded windows, reference checks (against the snapshot and against an independent re-parse of the bytes). |
| `pipeline.py` | `inspect_workbook()` and `run_reconciliation()`; runs the independent evidence self-check. |
| `report.py` | `reconciliation.json`, `report.md`, `findings.csv` (formula-injection-safe). |
| `xlsx_writer.py`, `synthetic.py` | Deterministic SpreadsheetML writer and the synthetic workbook generator (fixtures, hostile packages for tests). |
| `__main__.py` | CLI: `generate-synthetic`, `inspect`, `reconcile`, `demo`. |

Dependencies: Python standard library + `openpyxl` (and `defusedxml` if installed, which openpyxl then uses). No network, no model library (enforced by `EngineBoundaryTests`).

## Local server integration (`local_agent/`)

* `excel_flow.py`: `XlStore` (own folders `xl_uploads/`, `xl_runs/`, ids `xup_<hex>`, `xrun_<hex>`, bounded count, 2-hour TTL, purged at start-up) and `XlOrchestrator` (create + inspect, reconcile with the confirmed mapping, run view, comparisons, evidence, grid, exports). Run state schema: `local-agent-xl-run/1`, separate from the PDF `local-agent-run/1`.
* `excel_worker.py`: one subprocess per inspection or reconciliation (`python -I`, argument list, no shell, 90 s timeout, at most two at a time). Writes only inside the run folder it is given.
* `server.py`: new `/api/local/xl/*` routes and a `capabilities` field in `/health`. The PDF routes and their behaviour are unchanged.

## Web app (`apps/web/`)

* `services/excelAgentApi.js`: never-throwing client with response-shape validation, id validation before any request, no paths sent.
* `pages/dashboard/documents/excel/`: `ExcelAgent.jsx` (choose workbooks), `ExcelRun.jsx` (mapping step, evidence viewer), `MappingReview.jsx`, `ExcelParts.jsx` (presentational parts), `xlModel.js` / `mappingModel.js` (pure logic), `WorkflowSwitch.jsx`, `excel.css`.
* `App.jsx`: routes `documents/local-agent/excel` and `documents/local-agent/excel/:runId`; also **restores** `documents/review` and `documents/local-agent`, which were dropped from `App.jsx` by commit `55ca2a5` (PR #89) although their pages still exist.
* `local/LocalAgent.jsx`: one added element, the PDF/Excel workflow selector. No other PDF UI change; the PDF evidence viewer is untouched.

## Data flow of one run

1. Upload (bytes + label) → `xl_uploads/xup_….xlsx` (consumed when the run is created).
2. Create run → `xl_runs/xrun_…/a/source.xlsx`, `b/source.xlsx`, SHA-256 recorded → worker `inspect` → `inspection.json` (proposals).
3. User confirms → `mapping_request.json` → worker `reconcile` → `reconciliation.json`, `report.md`, `findings.csv`, `grid_a.json`, `grid_b.json`; the digests of sources, grids and result are recorded in `run.json`.
4. Every evidence/grid/result read re-hashes those files; any change makes the evidence unavailable.
5. Delete (UI or API), TTL or server restart removes the folder.

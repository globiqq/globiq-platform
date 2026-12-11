# Local workflow guide — Windows PowerShell

Verified on this machine on 2026-12-10: Windows 11, Python 3.14.6 (Anaconda at `D:\anaconda`), Node 24.14.1, npm, Google Chrome. Commands are copy-paste ready for **Windows PowerShell 5.1**.

## A. Minimum servers for the local PDF + Excel Document Agent demo

Two processes, nothing else: the **Local Document Agent** (Python, `127.0.0.1:8765`) and the **web app dev server** (Vite, `127.0.0.1:5173`). The Backend (Django) and PostgreSQL are **not** used by either workflow.

### 1. Requirements (once)

| Software | Needed for | Check |
|---|---|---|
| Python 3.11+ with `openpyxl` | Excel path | `D:\anaconda\python.exe -c "import openpyxl; print(openpyxl.__version__)"` |
| PyMuPDF, requests, scikit-learn, scipy, numpy, joblib, jsonschema | PDF path (existing seven stages) | `D:\anaconda\python.exe -c "import fitz, sklearn, jsonschema"` |
| Node 18+ and npm | web app | `node --version` |

`D:\anaconda\python.exe` already has all of them. If another interpreter is used: `python -m pip install openpyxl PyMuPDF requests scikit-learn scipy numpy joblib jsonschema`.

### 2. Get the code

```powershell
Set-Location "D:\منهج\year 4\graduation project\globiq-platform"
git fetch origin
git switch feat/document-agent-excel-reconciliation       # or open the worktree D:\gq_excel_wt, which has this branch checked out
```
If your `main` checkout has uncommitted changes, either keep using `D:\gq_excel_wt` or stash them first; `git switch` refuses to overwrite them.

### 3. Terminal 1 — Local Document Agent

```powershell
$repo = "D:\gq_excel_wt"                                   # or the repository root you switched above
New-Item -ItemType Directory -Force "D:\gq_tmp_xl" | Out-Null
$env:TEMP = "D:\gq_tmp_xl"; $env:TMP = "D:\gq_tmp_xl"      # C: is nearly full on this machine
$env:GLOBIQ_LOCAL_AGENT_DIR = "D:\gq_tmp_xl\agent_ws"      # private temporary workspace; wiped at start-up
Set-Location "$repo\services\document-processor"
D:\anaconda\python.exe -m local_agent serve --port 8765
```
Health check (any terminal):
```powershell
Invoke-RestMethod http://127.0.0.1:8765/api/local/health | ConvertTo-Json -Depth 4
```
Expect `status: ok`, `backend_connected: false`, `capabilities: [pdf_document_comparison, excel_trade_reconciliation]`.

### 4. Terminal 2 — web app

```powershell
$repo = "D:\gq_excel_wt"
Set-Location "$repo\apps\web"
npm ci                                                     # first time only (uses package-lock.json)
npx vite --host 127.0.0.1 --port 5173 --strictPort
```
`--host 127.0.0.1` keeps the dev server on loopback (the repository's `vite.config.js` otherwise sets `host: true`, which also listens on LAN interfaces). The agent only accepts browser origins `http://localhost:5173`, `http://127.0.0.1:5173` and the preview ports 4173.

Health check: `Invoke-WebRequest http://127.0.0.1:5173/ -UseBasicParsing | Select-Object StatusCode`

### 5. Run the Excel workflow

1. Open **http://localhost:5173/dashboard/documents/local-agent/excel** (or go to `…/local-agent` and choose **Excel Trade Reconciliation**).
2. Choose two workbooks: keep the bundled synthetic samples (A = `SYN-A_po_outstanding_details.xlsx`, B = `SYN-B_pending_received.xlsx`) or switch to **Upload a test .xlsx** and pick the files from `services\document-processor\excel_reconciliation\fixtures\synthetic\`. Tick the synthetic-data confirmation. Press **Inspect workbooks**.
3. Confirm the mapping: for B choose worksheet `SYN-PO-2526-0001`; for A set dated columns H–K to *receipt* and L–M to *schedule*; optionally type a label for A, confirm B's labelled company cell, declare currency `XTS` for both (the ISO code reserved for testing) — or, with the bundled samples, press *Fill in the bundled tester confirmations*. Tick **both** confirmations. Press **Reconcile the two workbooks**.
4. Inspect: summary tiles and financial totals, the findings navigator (categories, search, status), a finding's A / B / B − A values, typed explanations and calculation breakdown, both source grids with the mismatch cells highlighted (supporting cells on demand), **Returns timeline**, **Matching values**, exports (JSON, Markdown, CSV). **Delete this run and its files** when done.

CLI alternative (no browser):
```powershell
Set-Location "$repo\services\document-processor"
D:\anaconda\python.exe -m excel_reconciliation demo --out-dir "D:\gq_tmp_xl\demo"
D:\anaconda\python.exe -m excel_reconciliation inspect --file excel_reconciliation\fixtures\synthetic\SYN-B_pending_received.xlsx
```

### 6. Run the PDF workflow (unchanged)

Open **http://localhost:5173/dashboard/documents/local-agent**, choose a prepared scenario (e.g. one whose pair is invoice + packing slip), tick the declaration, **Run the workflow**; the result opens in the Review Workspace (`/dashboard/documents/review?local=run_…`). A PDF run takes about 10–20 seconds per document. CLI: `D:\anaconda\python.exe -m local_agent run --first-sample inv_base --second-sample ps_short9 --declare-synthetic`.

### 7. Stop

Press **Ctrl+C** in both terminals. If a process was started in the background and is still listening:
```powershell
Get-NetTCPConnection -State Listen -LocalPort 8765,5173 -ErrorAction SilentlyContinue | ForEach-Object { Get-Process -Id $_.OwningProcess }
Get-NetTCPConnection -State Listen -LocalPort 8765,5173 -ErrorAction SilentlyContinue | ForEach-Object { Stop-Process -Id $_.OwningProcess -Confirm:$false }
```
The agent's workspace is deleted on the next start; to remove it now: `Remove-Item -Recurse -Force "D:\gq_tmp_xl\agent_ws"`.

### 8. Tests

```powershell
Set-Location "$repo\services\document-processor"
D:\anaconda\python.exe -m unittest discover -s excel_reconciliation/tests -t .                       # engine, 57 tests, ~12 s
D:\anaconda\python.exe -m unittest discover -s local_agent/tests -p "test_excel_flow.py"             # server, 11 tests, ~15 s
D:\anaconda\python.exe -m unittest discover -s local_agent/tests -p "test_security_and_boundaries.py"  # PDF + boundary, 33 tests
D:\anaconda\python.exe -m unittest discover -s local_agent/tests -p "test_workflow_e2e.py"            # PDF end-to-end, ~3 min
$env:PYTHONIOENCODING = "utf-8"; D:\anaconda\python.exe local_agent\tests\browser_excel_e2e.py --out "D:\gq_tmp_xl\browser"   # needs both servers running + Chrome
Set-Location "$repo\apps\web"
node --test tests/excel/excelAgentApi.test.mjs tests/excel/excelComponents.test.mjs tests/excel/xlModel.test.mjs
npx vite build
```
Regenerate the UI fixtures after an engine change: `D:\anaconda\python.exe local_agent\tests\make_xl_ui_fixtures.py`.

## B. Additional services of the wider Globiq platform (not needed for the demo)

| Service | State in this repository | How to check it locally |
|---|---|---|
| Backend (Django 5.2 + DRF, `apps/api`) | Default settings use Django's **dummy** database engine; no API server is wired to the web app (`AUTH_API_URL`, `REVIEW_API_URL` are `null` in `apps/web/src/config`). | `Set-Location "$repo\apps\api"; $env:GLOBIQ_SECRET_KEY = "local-check-only"; D:\gq_venv\Scripts\python.exe manage.py check` — passed on this machine (0 issues). A fresh venv: `python -m venv D:\gq_venv; D:\gq_venv\Scripts\python.exe -m pip install --require-hashes -r requirements.lock`. |
| PostgreSQL | Used only by the integration suites under `tests/integration/postgres/` (CI). A local PostgreSQL 17 exists at `D:\gq_pgenv`, but its launcher is in a held-back draft outside the repository. **Do not touch** the separate PostgreSQL service already listening on port 5432 on this machine. | Not run for this task. |

Nothing in section B was started or tested as part of this work, apart from `manage.py check`.

## Troubleshooting (Windows)

| Symptom | Cause and fix |
|---|---|
| `python` opens the Store or lacks packages | Use the full path `D:\anaconda\python.exe`. |
| Paths with Arabic characters break a tool | Use the worktree `D:\gq_excel_wt` (ASCII path) or quote every path. |
| `No space left` / temp errors | Set `$env:TEMP` / `$env:TMP` to a folder on D: as in step 3. |
| Web page says "The local agent is not running" | Start terminal 1; check the health command; check that nothing else holds port 8765. |
| `ORIGIN_REFUSED` / `HOST_REFUSED` | Open the app at `localhost:5173` or `127.0.0.1:5173` (not a LAN address); call the agent at `127.0.0.1:8765`. |
| Port already in use | Find and stop the owner with the commands in step 7, or start Vite with another allowed port (`--port 4173` with `vite preview`). |
| `UnicodeEncodeError` in a Python test's console output | `$env:PYTHONIOENCODING = "utf-8"` (console code page). |
| Fonts 403 / "outside of Vite serving allow list" | `node_modules` is a junction to another folder; install it in place with `npm ci`, delete `node_modules\.vite`, restart Vite with `--force`. |
| A workbook is refused | Read the code in the run page (e.g. `MACROS_PRESENT`, `LEGACY_OR_ENCRYPTED_WORKBOOK`); save as a plain `.xlsx` without macros or password. |

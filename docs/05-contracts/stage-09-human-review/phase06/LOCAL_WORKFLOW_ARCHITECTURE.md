# Stage 09 Phase 06 - Local Document Agent: architecture, orchestration, security and local execution

**Status: candidate, LOCAL, SYNTHETIC test tool. Not production, not a Backend component, not an approval, not authorization to process real customer documents.** Nothing in this document records a Founder verification, a risk acceptance or a ledger event.

## 1. What this is

Track A of Phases 06 and 07: a bounded local workflow that lets one person, on their own computer, pick or upload **two synthetic PDFs**, run them through the **existing** NLP Stages 01-07, run the **existing** Stage 08 comparison, adapt the result with the **existing** Stage 09 advisory contract, and read everything in the Review Workspace, together with a reproducible report.

It is orchestration only. No NLP stage, threshold, rule or comparison logic was written or changed for it (`services/document-processor/ragab_nlp/` is untouched; a test checks that the agent's code contains no classifier threshold).

## 2. Components and where they live

| Concern | Location | Notes |
|---|---|---|
| NLP Stages 01-07 | `services/document-processor/ragab_nlp/` | unchanged; the worker calls each stage function as it is |
| Stage 08 comparison | `services/document-processor/ragab_nlp/comparison/` | unchanged; run through its own command line |
| Stage 09 advisory contract | `packages/contracts/stage09_advisory/` | unchanged; `adapt()` is called on the comparison result |
| **Local orchestration (new)** | `services/document-processor/local_agent/` | worker, orchestrator, run store, samples, report, local HTTP server |
| **Review Workspace integration (new)** | `apps/web/src/pages/dashboard/documents/local/` and `.../review/ReviewWorkspace.jsx` | a separate, clearly labelled section |
| Backend authoritative APIs | `apps/api/` | **not touched**, not imported, not called |
| Tests | `local_agent/tests/`, `apps/web/tests/local/` | |
| Generated evidence | `docs/05-contracts/stage-09-human-review/phase07/evidence/` | produced by the acceptance runner |

```
Browser (Review Workspace, Vite on :5173)
   |  JSON + raw PDF bytes, loopback only
   v
Local agent HTTP server (127.0.0.1:8765, standard library)   <- the only thing the browser talks to
   |  creates a private run folder, one worker at a time
   +--> worker.py  (subprocess, python -I, timeout)  x2, one per document
   |       Intake -> Reading -> Understanding(ML) -> Extraction -> Interpretation -> Evidence -> Output
   |       writes 01_intake.json .. 07_output.json, the Stage 06 HTML report and annotated PDF copy, worker_status.json
   +--> run_comparison.py (subprocess, timeout)   Stage 08 on the two 07_output.json files + the relationship declaration
   +--> run_comparison.py --check                 the engine validates its own result before it is used
   +--> stage09_advisory.adapt()                  advice document, or explicit errors and no document
   +--> report.json + report.md                   pure function of the files above
```

## 3. Processing and comparison orchestration

1. **Create** (`POST /api/local/runs`): the request is validated (sources are sample ids or staged upload ids, an optional configured pair id, relationship, attestation, strict units). Nothing is processed yet; a refused request leaves no folder.
2. **Process each document independently** in its own worker subprocess. The worker runs the stages one by one so a failure is attributed to the stage that raised it. It records every stage's **native status word unchanged** (`accepted`, `completed`, `understood`, `extracted`, `interpreted`, `evidenced`, `processed`, ...). Stage 01 uses the existing Intake checks (`validate_pdf_bytes`); a local page cap (30) is applied on top and never changes Intake.
3. A document whose Intake rejected it, or whose classifier refused (score below the unchanged threshold), still gets an honest Stage 07 Output (`failed` / `not_processed`) and the comparison is **refused** with `DOCUMENT_NOT_PROCESSED`. A document whose worker crashed, timed out or left no status has **no Output at all**; the comparison is `not_run` and the run outcome is `DOCUMENT_PROCESSING_FAILED`. A result is never manufactured.
4. **Relationship.** The engine never links documents by their contents. The tester either declares (checkbox) that the two files are synthetic test documents forming one test transaction, or leaves the relationship unresolved. A declaration becomes the existing *fixture-manifest* form (`synthetic: true`, bound to the two SHA-256 digests, deterministic case id), so the comparison is labelled `synthetic_fixture_assumed` - "ASSUMED - NOT verified" - and `independently_verified` is always false. There is no way to declare a verified relationship (the request is refused). Without a declaration the engine refuses with `RELATIONSHIP_UNRESOLVED`.
5. **Compare** with the existing engine (`--pair` optional, `--strict-units` optional). Unsupported combinations are refused by the engine (`PAIR_NOT_CONFIGURED`, `PAIR_TYPES_MISMATCH`). A real difference is reported as a difference; nothing is forced to MATCH.
6. **Validate** the comparison result with the engine's own `--check`; a malformed, missing or inconsistent result is an error (`COMPARISON_ERROR`): the file is deleted, no advisory is built, nothing is served.
7. **Adapt** with `stage09_advisory.adapt()`; invalid input gives errors and no advisory.
8. **Report**: `report.json` and `report.md`. The `deterministic` block holds no clock, run id or file location; its SHA-256 (`content_digest`) is identical for the same two PDFs and the same declaration (tested).

Run states: `queued`, `running`, `completed`, `failed`. Run outcomes: `COMPARED`, `COMPARISON_REFUSED`, `COMPARISON_ERROR`, `DOCUMENT_PROCESSING_FAILED`, `INTERNAL_ERROR`. One run executes at a time; at most 4 may wait.

## 4. File handling and security

| Protection | How |
|---|---|
| Only synthetic/test documents | The bundled samples come from fixture manifests that declare `synthetic: true`. An upload requires the tester's explicit attestation to be declared; the UI says so. Real company documents are **not** enabled; processing them needs a separately approved data-handling policy. |
| Size and type | Raw PDF body only, `Content-Type` `application/pdf` (or octet-stream), at most 10 MB, `Content-Length` required, empty refused. Structure checks are the existing Intake rules (`%PDF-` header, opens, not encrypted, first page loads); a 30-page local cap. |
| No arbitrary file reads | The web interface sends sample **ids** or upload **ids** (`up_<16 hex>`), never a path. Sample ids are looked up in a catalogue read from manifests; the manifest path must stay inside the fixture PDF folder; the file's SHA-256 must equal the manifest digest or it is refused (`SAMPLE_DIGEST_MISMATCH`). |
| No arbitrary file writes / path traversal | Every folder and file name is generated by the agent (random hex, fixed names). A client file name is reduced to a display label (last segment, safe characters, 80 characters) and is never used as a path. Served files come from a **fixed allowlist of keys** mapped to fixed relative paths; run ids must match `run_<16 hex>`. |
| No shell injection | `subprocess.run` is always an argument list with `shell=False` and a timeout; a pair id must match `[a-z0-9_]{1,64}`. A test scans the code for `shell=True`, `eval`, `exec`, `os.system`. |
| Resource limits | Worker timeout 240 s, comparison timeout 90 s, 10 MB uploads, 30 pages, one run at a time, 4 queued, 8 staged uploads, 12 runs kept. **Memory is not capped** (no portable limit on Windows); the subprocess isolation and the timeout are the bounds. |
| Bounded temporary lifecycle | The workspace is `<system temp>/globiq_local_agent` (never inside the repository; override with `GLOBIQ_LOCAL_AGENT_DIR`). It is emptied when the server starts, runs expire after 2 hours, staged uploads are consumed when a run starts, and "Delete this local run now" removes a run immediately. |
| No external transmission | The code imports no network client; the server binds to loopback only (`0.0.0.0`, `::` and other hosts are refused). The web page talks only to the local agent. |
| Browser protections | `Host` must be the loopback name (DNS-rebinding guard); a browser `Origin` must be on the allowlist (Vite dev and preview ports); POSTs need a non-simple content type; `nosniff`, `no-store`, `no-referrer` on every response; the Stage 06 HTML report is served under `sandbox; default-src 'none'` and shown in a sandboxed iframe; PDFs are served inline from a different origin than the web app with `frame-ancestors` limited to the allowlist. |
| No logging of contents | The server logs nothing per request; the worker prints one line (status); errors carry the exception class and a short, path-scrubbed message, never document text. |
| No secrets in reports | Report content is tested to contain no run folder, user-profile or drive path. |
| No persistent storage of sensitive documents | See the lifecycle row. Run folders are temporary and git-ignored by living outside the repository. |

Not claimed: malware scanning, PDF sanitising, authentication of the local user (anyone who can reach `127.0.0.1:8765` on that machine can use the agent), or protection against a hostile local process. This is a single-user developer tool.

## 5. Input and output contracts

**HTTP** (all under `/api/local`): `GET /health`, `GET /catalog`, `POST /uploads` (raw PDF; header `X-File-Name` is a label), `POST /runs`, `GET /runs`, `GET /runs/<id>`, `GET /runs/<id>/files/<key>`, `DELETE /runs/<id>`. Errors are `{"error": {"code", "message"}}` with stable codes.

**Run request**
```json
{ "sources": { "first": {"kind": "sample", "id": "inv_base"}, "second": {"kind": "upload", "id": "up_0123456789abcdef"} },
  "pair_id": "invoice_packing_slip", "relationship": "declared_synthetic", "synthetic_attestation": true, "strict_units": false }
```
**Run view** (`GET /runs/<id>`): `{run, comparison, advisory}`. `run` follows [`local-run.schema.json`](../../../../services/document-processor/local_agent/local-run.schema.json) (`local-agent-run/1`): authority block (`LOCAL_TEST_RUN_NON_AUTHORITATIVE`, `backend_record: false`, `granted_authority: NONE`), request echo, per-document identity (SHA-256, size, label, source kind), per-stage native statuses, a read-only selection of the Stage 07 Output (type, classifier score and threshold, outcome, counts, issues), the comparison state, the advisory state, the outcome and the limitations. `comparison` is the unchanged `cmp-0.1` result and `advisory` the unchanged `stage09-advisory/1` document (or `null`).

**Files per run** (`<key>`): `report.json`, `report.md`, `comparison.json`, `comparison_report.md`, `advisory.json`, `first|second.source.pdf`, `first|second.output.json`, `first|second.output_summary.md`, `first|second.evidence_report.html`, `first|second.evidence_annotated.pdf`. The run view lists which of them exist right now.

## 6. Source viewing and evidence

The Review Workspace offers, per document: the original PDF, the Stage 06 **annotated PDF copy** and the Stage 06 **evidence report** (both produced by the existing Stage 06 code inside the run), and per finding the evidence id, evidence status, page, block and trust. Boxes are block-level. If the annotated overlay does not exist, the page says "Source highlighting is unavailable for this document", lists the evidence metadata and draws nothing.

## 7. Local execution guide (Windows PowerShell)

Prerequisites: Python 3.12+ with `pymupdf`, `requests`, `scikit-learn`, `scipy`, `numpy`, `joblib`, `jsonschema` (and `pytest` for the NLP suite); Node 20+ for the web app. Avoid `2>&1` on native programs in Windows PowerShell 5.1.

```powershell
# From anywhere inside the clone. The repository path may contain non-ASCII characters; always quote it.
$repo = git rev-parse --show-toplevel
$env:PYTHONDONTWRITEBYTECODE = '1'

# 1. Terminal A - the local agent (loopback only)
Set-Location "$repo\services\document-processor"
python -m local_agent serve --port 8765

# 2. Terminal B - the web app
Set-Location "$repo\apps\web"
npm install        # first time only
npm run dev        # http://localhost:5173
```
Open `http://localhost:5173/dashboard/documents/local-agent`, pick the scenario `IP03_invoice_packing_quantity_discrepancy`, tick the declaration, press **Run the workflow**. The page opens `/dashboard/documents/review?local=<run id>` and updates until the run finishes.

Headless (no browser):
```powershell
Set-Location "$repo\services\document-processor"
python -m local_agent samples
python -m local_agent run --first-sample inv_base --second-sample ps_short9 --declare-synthetic --out-dir "$env:TEMP\agent_report"
python -m local_agent run --first-file "C:\path\to\a.pdf" --second-file "C:\path\to\b.pdf" --declare-synthetic   # your own synthetic PDFs
```
If the C: drive is full, point the workspace elsewhere first: `$env:GLOBIQ_LOCAL_AGENT_DIR = 'D:\globiq_agent_ws'`. To use another Python, call it by full path (for example `D:\anaconda\python.exe -m local_agent serve`).

## 8. Known limitations

- Synthetic data only. Every accuracy-related statement in the NLP documents (template-generated dataset, uncalibrated classifier score, block-level evidence, no real OCR) applies unchanged.
- The relationship is a tester's assumption. The tool cannot verify that two documents belong together.
- The five configured pairs only; `packing_slip` is not a Backend `PACKING_LIST` (owner decision Q8).
- Quantities are compared as numbers; a missing unit is flagged (`UNITS_NOT_STATED`); no conversion.
- No memory cap for the worker on Windows; no authentication on the local server; one user, one machine.
- Local runs are temporary. They are not versions, not records and not evidence for the Backend (see [`BACKEND_HANDOFF_CONTRACT.md`](BACKEND_HANDOFF_CONTRACT.md)).
- The agent was exercised with headless Chrome against the Vite dev server (see Phase 07), not with every browser.

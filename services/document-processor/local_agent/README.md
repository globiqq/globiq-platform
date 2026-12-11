# Local Document Agent (Stage 09 Phase 06) - LOCAL, SYNTHETIC test tool

Runs two synthetic PDFs through the **existing** NLP Stages 01-07 and the **existing** Stage 08 comparison, adapts the result with the **existing** Stage 09 advisory contract and writes a reproducible report. Orchestration only: no NLP stage is changed, nothing is sent to or stored in the Backend, nothing is approved, and the relationship between the documents is a tester's declaration, never verified.

Full documentation: [`docs/05-contracts/stage-09-human-review/phase06/`](../../../docs/05-contracts/stage-09-human-review/phase06/LOCAL_WORKFLOW_ARCHITECTURE.md) (architecture, security, contracts, execution guide) and [`phase07/`](../../../docs/05-contracts/stage-09-human-review/phase07/FINAL_VALIDATION_REPORT.md) (tests and evidence).

```powershell
$repo = git rev-parse --show-toplevel
Set-Location "$repo\services\document-processor"
python -m local_agent samples                      # the bundled synthetic documents and scenarios
python -m local_agent serve --port 8765            # loopback only; the web app talks to this
python -m local_agent run --first-sample inv_base --second-sample ps_short9 --declare-synthetic
```

| File | Role |
|---|---|
| `worker.py` | one PDF through the seven existing stages in its own process; writes stage files and `worker_status.json` |
| `orchestrator.py` | creates runs, runs the workers, the comparison and the advisory; keeps run state |
| `store.py` | the private temporary workspace (bounded, ephemeral, generated names only) |
| `samples.py` | the bundled synthetic fixtures, selectable by id, digest-checked |
| `report.py` | `report.json` / `report.md`, reproducible |
| `server.py` | loopback HTTP API for the web app |
| `excel_flow.py` | Excel Trade Reconciliation runs: staged workbooks, inspection, confirmed mapping, reconciliation, digest-checked evidence (`/api/local/xl/*`) |
| `excel_worker.py` | runs the `excel_reconciliation` engine on one run folder in its own process |
| `local-run.schema.json` | the run state vocabulary (`local-agent-run/1`); local only |
| `tests/` | security, boundary and end-to-end tests, the Phase 07 acceptance scenarios |

Tests (from this folder's parent, `services/document-processor`):
```powershell
python -m unittest discover -s local_agent/tests -p "test_security_and_boundaries.py"   # fast, no NLP
python -m unittest discover -s local_agent/tests -p "test_workflow_e2e.py"              # real NLP, about 3 minutes
$env:LOCAL_AGENT_SWEEP = '1'; python -m unittest discover -s local_agent/tests -p "test_workflow_e2e.py"   # + all 34 bundled scenarios
```
Python dependencies are those of the NLP pipeline (PyMuPDF, requests, scikit-learn, scipy, numpy, joblib, jsonschema); the agent itself uses only the standard library.

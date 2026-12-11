# Document processor — candidate worker boundary

Candidate sequential pipeline: permitted intake reference → preprocessing / OCR → document-type classification → extraction → normalization → source/evidence links → candidate result.

The worker provides **candidate fields with provenance, uncertainty, unknown and failure states**. Domain comparison policies, cross-tenant access rules, case disposition and human approvals stay authoritative in the backend.

Target document families include commercial/financial, transport, origin, inspection, health/agricultural, and applicable customs documents as directed on 2026-11-02. Inclusion does **not** mean per-type rules, OCR accuracy or compliance decisions have been validated.

Provider adapters and process isolation are replaceable options. **No provider choice and no Backend integration is committed.** A first candidate implementation of the NLP/PDF stages is proposed in [`ragab_nlp/`](ragab_nlp/README.md) (see below).

## Candidate NLP/PDF pipeline — `ragab_nlp/` (proposal, synthetic data only)

Status: **candidate / proposal for maintainer review. Not approved, not wired into the Backend, not production-ready.** Owner: the AI/Data (NLP) workstream. Placement under `services/document-processor/` is a proposal; the maintainer decides whether it stays here, moves to `experiments/` or elsewhere.

Seven stages, each a separate command with its own tests: Intake → Reading → Understanding (TF-IDF + logistic regression, uncalibrated scores) → Extraction → Interpretation → Evidence → Output. Stage 06 Evidence and Stage 07 Output are **implemented but pending the NLP owner's manual acceptance**. The pipeline never approves, matches or compares anything, and it keeps raw values, interpreted values, ambiguity, missing evidence and source references separate.

What this is **not**:
- **Not the Backend–AI interface.** Its result, `out-0.1`, is an NLP-internal, provisional schema. It is deliberately not shaped to the Backend's candidate `extraction_result` and no adapter, ingress or contract change is included. The unresolved integration questions are recorded in [`ragab_nlp/OUTPUT_BACKEND_INTEGRATION_GAPS.md`](ragab_nlp/OUTPUT_BACKEND_INTEGRATION_GAPS.md) and are for the Backend lead to decide.
- **Not real-world evidence.** Every document used is synthetic (dataset `AyoubChLin/Company-document-dataset-v2`, generator labels). No accuracy on real documents is claimed. Scanned/OCR pages are only simulated; an OCR handoff 0.1 exists as a proposal, and no OCR engine is included.
- **Not a packing-list mapping.** NLP `packing_slip` is not treated as equivalent to Backend `PACKING_LIST`.

Running it: the guides in `ragab_nlp/` were written with `ragab_nlp/` directly under the project root, so run their commands from **this folder** (`services/document-processor/`). Some guides still show the author's original local `Set-Location` path; adapt it. The ML model bundle needed by the Understanding stage (about 1 MB) is committed under `ragab_nlp/understanding/classification/ml/artifacts/primary/` through the scoped `.gitignore` in this folder; a missing model is an error, never a fallback. Python dependencies (taken from the imports, not from a lock file; none is provided yet): the pipeline stages need PyMuPDF, requests (Intake), scikit-learn, scipy, numpy and joblib (Understanding) and `jsonschema` (the Output schema check); the tests need pytest; only the research scripts under `ragab_nlp/evaluation/` additionally import `datasets`, `sentence-transformers`, `setfit`, `matplotlib`, `psutil` and `dill`.

**Local Document Agent (Stage 09 Phase 06).** [`local_agent/`](local_agent/README.md) is a LOCAL, synthetic-data-only driver that runs two PDFs through the seven stages above and the Stage 08 comparison for manual testing and shows the result in the web Review Workspace. It is orchestration only: it changes no stage, writes nothing to the Backend and approves nothing. See [`docs/05-contracts/stage-09-human-review/phase06/`](../../docs/05-contracts/stage-09-human-review/phase06/LOCAL_WORKFLOW_ARCHITECTURE.md).

Not included on purpose: the third-party OCR package, generated result folders, embedding caches, the legacy experiment model and the large fine-tuned checkpoint.

**Excel Trade Reconciliation (local MVP).** [`excel_reconciliation/`](excel_reconciliation/README.md) is a separate, deterministic spreadsheet path (no PDF stage, no model): two `.xlsx` workbooks -> safe intake -> user-confirmed identity and column mapping -> rule-based reconciliation with exact decimals -> findings with exact cell evidence. It is served by the same Local Document Agent (`/api/local/xl/*`) and shown in the web app at `/dashboard/documents/local-agent/excel`. Synthetic data only; nothing goes to the Backend. See [`docs/05-contracts/excel-trade-reconciliation/`](../../docs/05-contracts/excel-trade-reconciliation/README.md). Extra dependency: `openpyxl`.

# Stage 09 Phases 06 + 07 - implementation report

**Status: `LOCAL_DOCUMENT_AGENT_MVP_READY_FOR_FOUNDER_TESTING` (Track A, local, synthetic). Track B (Backend integration) is prepared as contracts and documentation only.** Nothing here is a Backend approval, a Founder verification, a risk acceptance or a ledger event. The work is local commits on `feat/stage-09-phase-06-07-local-document-agent`, not pushed.

## Scope

- **Phase 06**: a local workflow - pick or upload two synthetic PDFs, run the existing NLP Stages 01-07 on each, run the existing Stage 08 comparison under an explicit synthetic declaration, adapt with the existing Stage 09 advisory contract, view everything in the Review Workspace, export a reproducible report. See [`phase06/LOCAL_WORKFLOW_ARCHITECTURE.md`](phase06/LOCAL_WORKFLOW_ARCHITECTURE.md) and [`phase06/BACKEND_HANDOFF_CONTRACT.md`](phase06/BACKEND_HANDOFF_CONTRACT.md).
- **Phase 07**: a repeatable acceptance suite with real execution, evidence and a validation report. See [`phase07/FINAL_VALIDATION_REPORT.md`](phase07/FINAL_VALIDATION_REPORT.md), [`phase07/E2E_TEST_MATRIX.md`](phase07/E2E_TEST_MATRIX.md), [`phase07/GOLDEN_PATH_EXECUTION_REPORT.md`](phase07/GOLDEN_PATH_EXECUTION_REPORT.md), [`phase07/FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md`](phase07/FRONTEND_MANUAL_ACCEPTANCE_GUIDE.md).

## What changed in the repository

| Area | Files |
|---|---|
| Local orchestration (new) | `services/document-processor/local_agent/` (`worker.py`, `orchestrator.py`, `store.py`, `samples.py`, `report.py`, `server.py`, `__main__.py`, `settings.py`, `local-run.schema.json`, `README.md`) |
| Agent tests and acceptance (new) | `services/document-processor/local_agent/tests/` |
| Review Workspace (new + 4 small edits) | `apps/web/src/pages/dashboard/documents/local/`, `apps/web/src/services/localAgentApi.js`, `apps/web/src/config/localAgent.js`; edits to `ReviewWorkspace.jsx`, `review.css`, `App.jsx` (route), `DashboardLayout.jsx` (tab) |
| Web tests (new) | `apps/web/tests/local/` (tests and six fixtures generated from real runs) |
| Documentation (new) | `docs/05-contracts/stage-09-human-review/phase06/`, `phase07/` (with `evidence/`), this report |
| Untouched | `services/document-processor/ragab_nlp/`, `packages/contracts/`, `apps/api/`, the Phase 04 persistence draft, `.github/` |

## Decisions I made without the Founder (please review)

1. The local agent is a **separate standard-library server** under `services/document-processor/local_agent/`, not a Django route: the Backend has no authority model for local test runs and the task forbade creating one.
2. The relationship declaration reuses the existing **fixture-manifest** claim (bound to two digests) rather than adding a new relationship mode to the engine, so the engine is unchanged and the label stays "ASSUMED - NOT verified".
3. Local safety limits (10 MB, 30 pages, 240 s, one run at a time, 2 h lifetime) are my choices.
4. The local section appears **first** in the Review Workspace when `?local=` is present, separately framed, and the tab "Local Test Run" was added to the Document Agent tabs.
5. Commits carry **no** Claude co-author trailer, following the preference recorded earlier in this project, although the session reminder offers one; add it if you want it.

## Known blockers and deferred work

See the validation report (section 4) and the handoff contract (section 4). The pre-existing Stage 08 snapshot test failure is untouched.

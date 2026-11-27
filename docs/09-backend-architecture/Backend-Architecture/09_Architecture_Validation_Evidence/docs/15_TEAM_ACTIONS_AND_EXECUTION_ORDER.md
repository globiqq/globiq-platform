# Team handoff / execution order

| Priority | Owner | Deliverable | Verification evidence |
|---|---|---|---|
| P0 | Founder/Backend + Aya | Django/DRF and FastAPI small API slices with production-grade identity semantics | Same review/link/hold/tenant tests on both; test code/commit references |
| P0 | Backend + Samar + Aya | PostgreSQL role+pool+tenant/RLS tests and migrations | SQL, connection role, RLS bypass negative evidence |
| P0 | Backend + Ragab + Aya | Durable job/outbox + fake provider with crash/timeout/replay | Controlled fault injection traces and one-effect invariants |
| P0 | Backend + Samar + Aya | Private object store upload/download/revocation and checksums | Forbidden byte access tests and provider config |
| P0 | Aya + Backend | Port Stage8 80 P0/P1 scenarios against actual app | CI results, logs, failures, regression evidence |
| P0 | Samar + Aya | DB/object/audit/holds/jobs isolated recovery | Restore report with lineage reconciliation and measured RPO/RTO |
| P1 | Ragab + Aya | Versioned synthetic Invoice/Packing extraction QA | Ground-truth fixture set and candidate/evidence accuracy results |
| P1 | Mostafa + Backend | Viewer projection and error/status UI contract tests | Field level negative tests and e2e response snapshots |
| P1 | Founder + Ragab + Aya | Representative usage and cost measurement | p95/p99, queue age, reviewer-minutes, cost-per-qualified-case |

Do not involve real customer PDFs or external OCR/LLM egress without separate permission and legal/business rights qualification.

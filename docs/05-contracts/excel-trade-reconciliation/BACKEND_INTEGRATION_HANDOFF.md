# Backend integration handoff

Audience: the Backend lead and team. Nothing here is implemented in `apps/api`, and nothing here changes an existing Backend contract. These are the decisions and pieces needed before Excel reconciliation results could become Backend records.

## What exists (local only)

* A deterministic engine with a versioned result (`xl-reconciliation-result/0.1`, `xl-rules/0.1`), a content digest, typed findings and cell-level evidence bound to workbook SHA-256s.
* A local run protocol (`/api/local/xl/*`, `local-agent-xl-run/1`) for a tester on one machine. It is **not** a proposal for the Backend API shape.

## Gaps and decisions

| # | Topic | Needed |
|---|---|---|
| X-1 | Document type | The candidate Backend contract knows `COMMERCIAL_INVOICE` and `PACKING_LIST` only. Spreadsheet trade reports (PO outstanding / receipt status) need a type decision (and whether they are "documents" or "data imports"). |
| X-2 | Custody and storage | Where uploaded workbooks live (private storage, retention, deletion), and whether evidence snapshots may be stored (the current Backend design forbids evidence storage). |
| X-3 | Identity and tenancy | Mapping the user-confirmed company identity to Backend organizations; issuer vs represented company; who may confirm. |
| X-4 | Mapping persistence | Whether confirmed column mappings are stored per counterparty/template, versioned and reused; who approves them. |
| X-5 | Business rules | Approved definitions for received, outstanding, returns netting, schedules and totals (see the Founder questions). Until then the engine reports and never adjusts. |
| X-6 | Currency / units | Authoritative source of currency and unit per workbook or per counterparty; FX policy (none today). |
| X-7 | Findings and review | Mapping XF findings to Backend ComparisonRun / Finding records; review states; who may acknowledge, approve, reject, close or settle; audit trail. |
| X-8 | Authority | Every local result is `LOCAL_TEST_RUN_NON_AUTHORITATIVE`. A Backend ingress would need its own authority design (as for Stage 09 D-01). |
| X-9 | Real-data policy | Approved handling policy before any real customer workbook is processed. |
| X-10 | Execution | Worker isolation in production (the local tool uses a subprocess with a timeout; no memory cap on Windows). |

## Suggested projection (proposal only)

A Backend ingress could accept the result envelope as-is (digest-verified) and project each finding to `{finding_id, category, status, rule_id, item_key, field, values.a/b (normalized + cell refs), difference, explanations[type,text], review_required}` with the two workbook digests as document-version references. Matching comparisons would stay in the stored result for audit, not as findings.

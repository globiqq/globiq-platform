# Backend quality gates — Definition of Ready/Done

## Definition of Ready (DOR)
- WBS WP ID and bounded task contract uniquely identified, correct owner/reviewer, dependency predecessor accepted or documented safe synthetic stub.
- Source ID/version/hash/approval status pinned; decision not upgraded; no open policy/data gate for intended effects.
- Allowed file/DB/action scope and forbidden paths explicit; environment and rights-qualified synthetic fixture manifest available.
- Positive, negative, cross-tenant and failure oracles approved by QA **before** code; missing ones stop rather than rationalize.
- Migration/backfill/rollback concept documented when touching persistence; feature flag or fail-closed path specified.
- Human review availability; CI command plan and acceptance IDs assigned.

## Definition of Done (DOD) / task acceptance
1. Diff only planned files (exceptions approved via change control); change includes relevant tests/contract updates.
2. Executed test report: command, exit status, UTC time, environment, commit SHA, fixture digest and failing/skipped records. `EXECUTED_REFERENCE_ONLY` never counted for product gate.
3. P0 negative-path tests for affected tenant, maker-checker, revocation/rights, stale version, hold and audit, plus idempotency/concurrency where relevant.
4. DB schema constraints/migrations checked on actual candidate DB with rollback rehearsal where change affects state; SQLite is not PostgreSQL proof.
5. Required CI checks *actually configured* and PASS; secret scan, dependency checks, schema/contract lint, code quality according to accepted stack.
6. Independent human review and blocking comment resolution; coding AI reviewer does not satisfy human signoff.
7. Trace WP → operation/invariant/test/ADR updated; actual evidence linked, decision remains conditional unless signed separately.
8. Merge by authorized human only; rollback and incident/failure behavior recorded; release acceptance separate.

## Core gates proposal
`GQ-01` Source & approval; `GQ-02` scope/rights; `GQ-03` P0 negative tests; `GQ-04` cross-tenant/BOLA; `GQ-05` review independence; `GQ-06` current holds/staleness; `GQ-07` idempotency/audit; `GQ-08` persistence/schema; `GQ-09` API schema/Viewer; `GQ-10` AI candidate/worker; `GQ-11` private storage/restore; `GQ-12` independent review; `GQ-13` CI and artifacts; `GQ-14` staged synthetic release; `GQ-15` policy gates; `GQ-16` cost/performance (measured not invented).

## Evidence and NO-GO
- `DESIGNED_NOT_RUN`, `EXECUTED_REFERENCE_ONLY`, `EXECUTED_PRODUCT`, `REVIEWED`, `ACCEPTED_TASK`, `BLOCKED_ENV`, `BLOCKED_POLICY`, `FAILED`, `WAIVED_WITH_AUTHORITY`; never treat a mock or doc static check as product pass.
- No Protected `Review/Link/Compare` write if live effective rights/holds/independence/transactional audit not qualified. No live recovery/rule publish/finding closure/real data without independently granted authority. No ignored P0 security failure, no reclassification to P1 to green a PR.
- A release decision requires named founder authorization and separate real-data/provider rights if applicable; task acceptance is not deployment approval.

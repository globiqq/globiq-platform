# 16 — Test Strategy: Design vs Evidence

## Truthfulness
All tests in `registers/STAGE8_TEST_CASES.csv` are **NOT EXECUTED**. Test definition, static hash verification and manifest/CSV integrity are not system evidence. No certification/penetration-test/restore success claim.

## Acceptance oracle per test
Record: fixture (synthetic, versioned, rights-qualified), precondition and state revision, actor/tenant/role/purpose, operation and exact version, failure injection point, expected positive/negative/unknown outcomes, DB and blob assertions, audit/correlation evidence, owner, environment/commit/observed date and rerun proof. Never treat `HTTP 200` as proof of a correct business decision.

## Layers
1. Domain invariant unit: stable Person/Maker checker, version, holds, outcome vs freshness, rights.
2. API/contract negative: cross-tenant object/property list/get, Viewer minimal projection, error info hiding, active Membership.
3. Transaction/DB integration: commit+audit, optimistic revisions, duplicate intents, deadlocks, RLS optional if configured.
4. Worker/provider integration: outbox/lease, crash/ACK replay, wrong version/attempt, provider 429/timeout, hostile OCR output.
5. File/storage: private-only, scan limits, hash checks, URL revocation window, mismatched restored object.
6. Resilience/DR: DB restart, storage outage, queue backlog, restore drill and cost/latency observation.
7. Independent human/product oracle: qualified Review, unknown evidence, trade comparison rule/finding closure and rights (pending actual authorities).

## P0 before Stage 9 success and Stage 10 accepted baseline
- Unauthorized Org B resource guess never discloses existence or data; Viewer detail leak negative.
- Own-maker Reviewer cannot approve; independent versioned link and scoped recheck; last-admin recovery not shortcut.
- Current Hold blocks comparison/review at effect even with delayed projection.
- Commit timeout retries yield one logical effect; required audit always reconstructible.
- Worker untrusted response never changes approved fields or cross-version state.
- DB/blob restore preserves exact checksums, protected decision lineage and historical truth.
- Real-data/provider egress and unqualified Rule/Finding/recovery actions stay disabled.

## Execution logs
For each test `execution_status=NOT_RUN` until a named person executes on named commit/env and saves proof. Failure or not-run is not pass. Include adversarial security oracle independent of implementer, and explicit re-test after fix.

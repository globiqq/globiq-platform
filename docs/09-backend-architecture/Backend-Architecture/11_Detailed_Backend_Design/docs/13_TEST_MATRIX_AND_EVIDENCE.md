# 13 — Test design, evidence oracles, stage9 handback

## Counts and status
- **32** Stage4 invariants preserved with enforcing owner/test in `registers/INVARIANT_ENFORCEMENT_AND_TESTS.csv`.
- **41** Stage6 operations mapped to owner/route/guard/revision/audit and test.
- **30** additional P0 security/race/recovery scenarios.
- **103** Stage11 Runtime Test Candidates in `registers/STAGE11_RUNTIME_TEST_PLAN.csv`, ALL `NOT_RUN_ON_PRODUCT`.
- Stage9 reference remains **72 PASS + 1 expected XFAIL** on isolated reference/contracts only. Stage8's **80 product tests** remain NOT_RUN. Stage11 plan does not add product PASS evidence.

## How to execute (conditional)
1. Select a Framework A/B slice under SP-01 (Django/DRF, FastAPI) with the **same** synthetic fixtures, policy guards and metrics; do not rank by framework popularity.
2. Provision isolated PostgreSQL runtime/test credentials, reviewer role and tenant dataset. Verify composite FKs/partial active membership index, transaction/advisory lock/optimistic revision under concurrency. If RLS candidate, test special roles, pooled session reuse and default deny.
3. Execute core P0 tests on actual protected endpoints and domain transactions; report `PASS/FAIL/BLOCKED` with commit SHA, environment, precise request, observed result, actor/scopes, timestamps, redacted traces.
4. Verify object storage ACL, revoked access and digest mismatch; worker crashed after claim and replay after unknown outcome; no provider egress of real client data.
5. Restore DB+blob+holds+audit in isolated environment; verify read/write unblocking only after consistency checks.
6. Load tests against representative source files/peak concurrency; report real latency, CPU, memory and per-qualified-case cost; no invented numeric acceptance thresholds.

## Test artifact evidence envelope
`test_id`, `source_decision_ids`, `git_sha`, `environment_image`, `database_version`, `fixture_digest`, `actor_identity_class`, `resource_org_scope`, `precondition`, `action`, `expected`, `observed`, `redacted_logs_ref`, `reviewer`, `run_at`, `decision`. Never place actual customer PII/raw PDFs in results.

## Quality-gate rule
`PASS_REFERENCE` != `PASS_PRODUCT`; `PASS_STATIC` != `PASS_POSTGRES`; `PASS_SQL_LINT` != actual migration. A blocker remains open until the correct environment and decision owner approve evidence. Required gate source: Stage10 `G10-06..10` and `S10-ADR-01..11`.

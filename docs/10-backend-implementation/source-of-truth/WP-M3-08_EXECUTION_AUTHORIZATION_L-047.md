# WP-M3-08 — Founder execution authorization (L-047)

**Status:** `FOUNDER_GO — AUTHORIZED_FOR_SYNTHETIC_INTERNAL_IMPLEMENTATION_ONLY`  
**Decision date:** 2026-12-04 (Africa/Cairo)  
**Baseline main:** `ecbfa6167e30bec7d46eccddbae027f6f47d865c`  
**Plan:** A2 v1.2  
**Risk:** P0 / R3-PROTECTED-STATE  
**Operation:** O23  
**Module:** BE-M08  
**Invariants:** S4-I12, S4-I32  
**ADR:** S10-ADR-07 remains policy-gated; no promotion is authorized.

## 1. Founder decision and human-role disposition

The Founder gives B1/B2 GO for the bounded O23 synthetic internal implementation. Under L-045/W-002, independent human QA, second-person architecture review and additional team-role participation are waived as blockers. The Founder is the sole human acceptance authority; AI code review and test analysis are advisory. Automated tests and CI remain mandatory.

## 2. Verified dependencies

- **WP-M2-05:** merged PR #40, commit `ccc2aeb27d1226fd0870ae61808a646826b2b80f`; transactional audit and committed-intent primitives are available.
- **WP-M3-07:** merged PR #56 (BE-M06) and PR #57 (O22); current main is the PR #57 merge commit `ecbfa6167e30bec7d46eccddbae027f6f47d865c`. Exact synthetic IV-01/PV-01 link is available under L-041/L-042.
- **WP-M3-11:** merged PR #47, commit `9ae70d8e547c68fd5cd283b2a8bf8334a60d62f9`; Founder-accepted with limitations under L-046. The live O35 authority source remains uncommissioned and live reliance remains UNKNOWN.

## 3. Authorized implementation boundary

Implement O23 as an internal command/service and append-only, versioned comparison result for an exact, currently qualified synthetic version-scope link. Bind the result to the exact Invoice/Packing List versions, source digests, link revision, lot scope, demo rule ID/version, actor, membership, intent and audit receipt. Use the existing BE-M12 transaction and idempotency primitives. Preserve historical outcomes; do not silently rerun or rewrite an earlier result when a version is superseded.

The only comparison rule authorized is:

- Rule ID: `demo_quantity_lot`
- Rule version: `demo-v0.1-not-qualified-for-trade`
- Rule status: `DEMO_TEST_ONLY_NOT_QUALIFIED_FOR_TRADE`

The rule compares the exact quantity candidates only when both are PRESENT, both source documents bind to the same requested lot, and UOM strings match. Different quantities yield `POTENTIAL_DISCREPANCY`; equal quantities yield `MATCHED`; incompatible UOM without a qualified conversion yields `INCONCLUSIVE`; missing/non-present quantity or lot mismatch yields `NOT_RUN`. No conversion is inferred.

Keep the three axes separate:

- `comparison_outcome`: immutable demo-rule result.
- `freshness`: CURRENT at creation; STALE after a compared source version is superseded.
- `current_reliance`: always UNKNOWN for this unqualified demo rule and uncommissioned live authority boundary.

A demo `MATCHED` is not a trade, bank, customs, legal or compliance decision. The rule cannot be activated for commercial use and cannot produce QUALIFIED reliance.

## 4. Scenario oracle boundary

The existing `tests/fixtures/synthetic/invoice_pl/scenarios.json` oracle remains the deterministic reference (SHA-256 `88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f`, pinned by the L-018 fixture inventory):

| Scenario | Pair | Expected demo outcome | Freshness | Current reliance |
|---|---|---|---|---|
| S1 | IV-01 / PV-01 | MATCHED | CURRENT | UNKNOWN |
| S2 | IV-03 / PV-03 | POTENTIAL_DISCREPANCY | CURRENT | UNKNOWN |
| S3 | IV-01 / PV-01 after IV-02 supersedes IV-01 | MATCHED (historical) | STALE | UNKNOWN |
| S4 | IV-04 / PV-04 | INCONCLUSIVE | CURRENT | UNKNOWN |
| S5 | IV-05 / PV-05 | NOT_RUN | CURRENT | UNKNOWN |

The existing O22 qualified link is specifically IV-01/PV-01. S2, S4 and S5 may be used for deterministic rule/oracle tests, but they must not be persisted as qualified product comparisons unless exact link and scope evidence exists for those exact versions. S3 tests historical outcome/freshness separation; no automatic rerun is allowed.

## 5. Allowed paths

- `apps/api/src/globiq/capabilities/trade_execution/comparison/**`
- `apps/api/src/globiq/platform/identity/models.py` (model registration only)
- `apps/api/src/globiq/platform/identity/migrations/0015_comparison_run.py` (additive, history-preserving)
- `tests/integration/postgres/wp_m3_08/**`
- `tests/integration/postgres/wp_m2_03/membership_cases.py` (add only the new comparison table to the existing explicit disposable-test TRUNCATE reset, before its referenced link table)
- `.github/workflows/backend-harness.yml` (one additive test job; no existing job may be removed, skipped or weakened)
- `docs/10-backend-implementation/source-of-truth/WP-M3-11_DEFERRED_QA.md` (record the L-045/W-002 current-scope disposition only; no source evidence or fixture qualification is changed)
- This WP packet, the L-047 execution record and the approval/acceptance registers.

All other paths are read-only. Do not change O22/O35 authority behavior, existing source fixtures, L-018/L-041/L-042, prior migrations, dependencies, public routes or production settings under this authorization.

## 6. Required verification

- Pure deterministic tests for S1–S5 and all value-state/UOM/lot boundaries.
- PostgreSQL product tests for exact linked scope, actor/tenant isolation, current O35 fail-closed behavior, intent replay/conflict, immutable historical result, transactional audit/receipt rollback, lock ordering/concurrency and migration integrity.
- Migration 0015 apply, no model drift, empty reverse/reapply preserving predecessor data, and populated reversal refusal preserving comparison history.
- Regression of existing WP-M3-06 and WP-M3-07 suites; no skipped mandatory case.
- Docs Integrity and the full additive Backend Harness on the final PR head.

Primary command: `python tests/integration/postgres/wp_m3_08/run.py --run-id <run_id>_<attempt>`. Reuse the established disposable PostgreSQL 17.11, CPython 3.12, Django 5.2.19 and hash-pinned Backend test environment. Do not weaken the existing runner or its lifecycle checks.

## 7. Explicit exclusions and rollback

No public API/route, real customer documents, external provider egress, real trade rules, rule publishing, authoritative MATCHED, human review claim, live O35 commissioning, customer pilot, production deployment or external compliance claim. If exact source/link/scope or O35 evidence is unavailable, return UNKNOWN/NOT_RUN or deny the protected effect; never use a permissive fallback. Rollback is a code revert with populated comparison/audit history preserved; migration reversal must refuse to destroy populated history.

## 8. Acceptance record

- Founder authorization: L-047.
- Human QA / independent review: `NOT_PERFORMED — WAIVED_FOR_SCOPE` under L-045/W-002.
- Branch: `docs/wp-m3-11-founder-waiver-wp-m3-08-go` (documentation authorization branch; implementation may use a subsequent scoped branch).
- Product tests: `NOT_RUN` at authorization time.
- Task acceptance: not yet granted; requires actual implementation and passing automated evidence plus Founder acceptance.


## 9. Execution evidence update (L-048)

**Execution branch head:** `f9efbbafc806f610f689fe459ebe1fa1728cdf26`  
**PR:** [#58](https://github.com/globiqq/globiq-platform/pull/58)  
**Backend Harness run:** [47258195766](https://github.com/globiqq/globiq-platform/actions/runs/47258195766) — **22/22 jobs passed**  
**Docs Integrity run:** [47258195738](https://github.com/globiqq/globiq-platform/actions/runs/47258195738) — **passed**  
**Dedicated O23 job:** `product-demo-comparison`, job `144790880826`, run `47258195766_1` — **10/10 tests passed**.

### Executed environment and evidence

- CPython 3.12 x86_64; Django 5.2.19; psycopg 3.3.9; disposable PostgreSQL 17.11 pinned by image digest.
- All nine L-018 scenario and expected-extraction oracle files were SHA-256 verified before tests.
- Ten product tests passed: append-only result and transactional audit/receipt; sequential and concurrent idempotent replay; changed-authority intent conflict; S1–S5 scenario outcomes and value-state handling; tenant isolation; stale-vs-historical outcome; O35 UNKNOWN fail-closed; unqualified rule rejection; audit-failure rollback; unresolved-intent reconciliation.
- Database constraints verified exact immutable link snapshot and actor/membership consistency. Runtime role has no UPDATE, DELETE or TRUNCATE permission on comparison history.
- Migration 0015 passed model-drift check, clean apply, empty reverse/reapply, and populated-history reversal refusal. Runner cleanup reported no errors.
- Existing 21 Backend Harness jobs also passed, including `synthetic-provider-no-egress`; no existing check was removed, skipped or weakened.

### Current disposition

- **Implementation:** `IMPLEMENTED_AND_AUTOMATED_VERIFIED` for first-party synthetic internal development only.
- **Human QA / independent review:** `NOT_PERFORMED — WAIVED_FOR_SCOPE` under L-045/W-002; no additional human is assigned.
- **Live O35:** not commissioned; live reliance remains `UNKNOWN` and fail-closed.
- **Founder acceptance / merge:** not yet recorded. This execution update is evidence of passing automated gates, not an implicit Founder acceptance or merge.
- **Still excluded:** real customer data, external provider egress, public routes, live authority, production and deployment.

## 10. Final implementation-head verification (L-049)

On 2026-12-04 (Africa/Cairo), Codex verified [PR #58](https://github.com/globiqq/globiq-platform/pull/58) at `ea812e9f8dc026caac38eaf40a3fb4c9fb6530ca`. GitHub Actions tested merge ref `df660e50b3dcca9fa48eadbf5e06498ebc31d706`, whose parents were main `ecbfa6167e30bec7d46eccddbae027f6f47d865c` and that PR head.

- [Backend Harness run 47258572585](https://github.com/globiqq/globiq-platform/actions/runs/47258572585) passed 22/22 jobs. [Docs Integrity run 47258572572](https://github.com/globiqq/globiq-platform/actions/runs/47258572572) passed.
- [O23 job 144792155386](https://github.com/globiqq/globiq-platform/actions/runs/47258572585/job/144792155386) passed 10/10 cases on disposable PostgreSQL 17.11. Cleanup reported zero errors. The same job verified migration `0015_comparison_run` clean apply, no model drift, empty reverse/reapply with predecessor evidence preserved, and refusal to reverse populated comparison history.
- All nine L-018 scenario and expected-extraction oracle SHA-256 values were verified against the raw Git blobs. The O23 runner also verified the pins before execution. The `scenarios.json` SHA-256 is `88b407ad6946f2fd79c2d73ecf095ef203b2bfebd4b6cd59907476cbb703580f`.
- [Synthetic provider no-egress job 144792155432](https://github.com/globiqq/globiq-platform/actions/runs/47258572585/job/144792155432) passed on the same tested merge ref.
- Human QA remains **`NOT_PERFORMED — WAIVED_FOR_SCOPE`** under L-045/W-002. Founder acceptance and merge remain pending. L-048 records the earlier run.

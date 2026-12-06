# WP-M5-01 — Bounded synthetic storage commit recovery

## Authorization

On 2026-12-06 the Founder authorized D-01–D-08, AR-01–AR-06 and R-M501-1 for test-only execution, in-memory mutations, CI and one Draft PR. The original GO pinned 9605f92cbe26ed31e80f357e3e331d69a706bae7. The separate BA-M501-01 decision moved the pin to 2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113 under the same scope. The [baseline Backend Harness](https://github.com/globiqq/globiq-platform/actions/runs/47622277259) passed 32/32 jobs and [Docs Integrity](https://github.com/globiqq/globiq-platform/actions/runs/47622277260) passed. The D1, Stage 4, Stage 6, Stage 10, Stage 11 and Plan v1.0 manifests matched the [source pins](../../docs/10-backend-implementation/source-of-truth/SOURCE_PINS.csv) in the fresh worktree.

Branch: test/wp-m5-01-storage-commit-recovery. The allowlist is this record, [recovery_cases.py](../../tests/integration/postgres/wp_m5_01/recovery_cases.py) and [run.py](../../tests/integration/postgres/wp_m5_01/run.py).

## Raw fixture verification

R-M501-1 permits unchanged L-018 bytes in disposable private Linux/PostgreSQL under the existing qualified intake and internal evidence scope. New recovery cases use IV-01 only. The following on-disk raw hashes matched:

| Fixture | SHA-256 |
| --- | --- |
| IV-01 | 1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26 |
| IV-02 | ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963 |
| PV-01 | f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da |

## Execution

Hosted results are pending. The local runner reported BLOCKED_ENV before connecting. The existing product-private-storage CI job supplies Ubuntu 24.04, CPython 3.12, hash-locked Django 5.2.19 and psycopg 3.3.9 and disposable PostgreSQL 17.11 image digest ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f. The unchanged runner command uses tests/integration/postgres/wp_m5_01/run.py with the GitHub run ID and attempt joined by an underscore.

S4-I07/I17/I30/I31 and Stage 6 O13/O15/O41 and intent reconciliation apply to the exact managed source, atomic publication and guarded evidence handoff. The runner selects 13 unchanged storage methods, four separately seeded recovery methods and separate in-memory mutations for the qualified seal and current evidence authority checks.

## Acceptance ceiling

Partial synthetic engineering scope. Independent review is NOT_PERFORMED. Human QA is NOT_PERFORMED — WAIVED_FOR_SCOPE where L-045 applies. Full WP-M5-01 remains pending. Provider qualification, operational custody, original evidence rights, public O15, original document delivery, presigned handles, retention and legal holds, production restoration and disaster recovery remain open or NOT_RUN. S10-ADR-06 remains RECOMMENDED_UNVALIDATED.

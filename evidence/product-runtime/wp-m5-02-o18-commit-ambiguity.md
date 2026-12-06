# WP-M5-02 O18 commit ambiguity

The Founder activated Alternative C, D-01–D-13 and AR-01–AR-08 on 2026-12-06 in the project conversation. The exact baseline is `1109d88cfca06bc3a6222b7259db8e51b3eae84f` and the branch is `test/wp-m5-02-o18-commit-ambiguity`. The change covers only this evidence record, `tests/integration/postgres/wp_m5_02/recovery_cases.py` and its existing `run.py`.

The baseline [Backend Harness](https://github.com/globiqq/globiq-platform/actions/runs/47651987784) passed 32/32 jobs and [Docs Integrity](https://github.com/globiqq/globiq-platform/actions/runs/47651987708) passed. The prior [worker job](https://github.com/globiqq/globiq-platform/actions/runs/47651987784/job/146089907818) passed 12 methods in 43.125 seconds and reported zero cleanup errors. Those results cover the baseline, including process recovery following confirmed commit and definite SQL rollback.

## Source and execution bounds

R-M502-1 restricts IV-01 reuse to `WP-M5-02_DISPOSABLE_POSTGRESQL_O18_COMMIT_AMBIGUITY_TEST_ONLY`, with existing synthetic actors, private custody, bounded extraction purpose and `mock-syn-v1`. The following raw GitHub blobs and fresh worktree files matched. IV-02 and PV-01 retain existing regression scope. IV-05 and PV-05 remain synchronous-only.

| File | Bytes | SHA-256 |
| --- | ---: | --- |
| IV-01.content.json | 2255 | `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26` |
| IV-02.content.json | 2265 | `ed36d27597a2413a7548333059bec2b68e958ee9860c0e087d9435e4e5d1f963` |
| PV-01.content.json | 2255 | `f40e5d173f197f84f920a21594bd2815756b2a6229561cde8cb9fefb7538f6da` |
| Existing WP-M4-06 commit relay | 7025 | `49bbe25f81103e88a10a0e83a240bc28d37cc4c77d141aee0bcef7d36cafda5c` |

The hosted worker workflow provides Ubuntu 24.04, CPython 3.12, Django 5.2.19 and psycopg 3.3.9. The product lock is `853ee28b77708f7d76e761851ca43c3d43592c54f231ef63bfe0dc24c4a7d93e`. The disposable image is `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`.

```sh
"$RUNNER_TEMP/wp-m5-02/bin/python" tests/integration/postgres/wp_m5_02/run.py --run-id "${GITHUB_RUN_ID}_${GITHUB_RUN_ATTEMPT}"
```

## Verification inventory

| Case | Required observation | Hosted implementation result |
| --- | --- | --- |
| `test_o18_reconciles_committed_result_after_commit_ack_loss` | Real `execute()` exception, exact backend settled, one complete O18 result, original O16 and custody unchanged, fresh reconciliation and zero producer calls | PASS |
| `test_o18_recovers_after_unforwarded_commit_and_qualified_reclaim` | Real `execute()` exception, exact backend settled, unchanged claimed snapshot, fresh reconciliation, database-clock eligibility, stale generation denied and one replacement-generation result | PASS |
| M01 | Scoped verifier bypass detected with a synthetic read seam, restored verifier rejects the seam and ordinary reconciliation succeeds, persisted history unchanged | DETECTED AND RESTORED |
| Worker and namespace regressions | Existing 12 methods in each intended job, two new methods in the dedicated worker job only, migration 0011 lifecycle and cleanup | PASS |

The executor stays on its existing SCRAM login and effective role, separate from the dispatcher. The relay is disarmed for the source read and armed after the real O18 audit and receipt write. Backend settlement and scoped durable row observations establish the fault result. M01 is an in-memory verifier probe with no persisted corruption.

On implementation head `fa9b520873ee2cf44011c2af07cb11519a710711` and tested merge `2fa9633b696b909a2226b0833626f416065994e9`, the [worker job](https://github.com/globiqq/globiq-platform/actions/runs/47663907497/job/146127527273) ran 12 existing methods in 31.479 seconds and two new methods in 14.797 seconds. No methods failed or skipped. The [namespace and no-egress job](https://github.com/globiqq/globiq-platform/actions/runs/47663907497/job/146127527016) ran its existing 12 methods in 92.918 seconds with zero new methods. Both jobs reported empty cleanup error lists. The dedicated worker job verified the hosted fixture and relay pins. It proved clean migration 0011 application, no model drift, empty reversal/reapplication, predecessor preservation and populated reversal refusal.

- F5 forwarded the exact COMMIT after disconnecting the executor and withheld the reply. The actual Django and psycopg errors were both `OperationalError`, with no SQLSTATE. Target backend 1982 settled and independent observer 1991 verified generation 1, a revision-2 attempt, 12 exact scoped candidates and one each of O18 audit, receipt and execution-evidence rows. Fresh reconciliation returned COMPLETED without producer calls or duplicate effects.
- F6 withheld the exact COMMIT and produced the same error classes. Target backend 2119 settled and observer 2128 verified zero O18 effects and the unchanged claimed snapshot. Fresh reconciliation returned LEASED. Database-clock eligibility was reached under the effective 10-second lease, 1-second backoff and three-attempt limit. The stale generation produced `IntentConflict`. Generation 2 committed the single complete result.
- Both result snapshots verified the service actor, absent human membership attribution, exact O16 linkage, resource and revision, expected intent and result digests, and unchanged source custody and historical scope. M01 detected the scoped verifier bypass, restored the guard and preserved persisted history.

Local `git diff --check`, 29 documentation checker tests and the six Docs Integrity scripts passed. The existing reference harness exited 0 with the recorded contract limitation and the Windows symlink skip. Local product verification remains BLOCKED_ENV because the runner requires GitHub-hosted synthetic Linux. See the implementation [Backend Harness](https://github.com/globiqq/globiq-platform/actions/runs/47663907497) and [Docs Integrity](https://github.com/globiqq/globiq-platform/actions/runs/47663907493). The PR records CI for the documentation closeout head separately.

The [first hosted worker start](https://github.com/globiqq/globiq-platform/actions/runs/47663756485/job/146126965868) on head `930af641682715e9b1b183419d612680019de0c0` reported an `ImportError` before any worker method ran. The runner placed WP-M5-01 first on the import path, and both packages use the name `recovery_cases.py`. The worker runner now selects its own file by exact path. F5, F6 and M01 remained NOT_RUN on that attempt.

This evidence is limited to bounded synthetic commit ambiguity. Full WP-M5-01, WP-M5-02 and WP-M5-05 acceptance remain pending. Stage 11 coverage, same-lease resubmission, operational worker qualification, production failover, provider egress and real data remain NOT_RUN. Independent human review remains NOT_PERFORMED. ADR-05 stays RECOMMENDED_UNVALIDATED. GQ-15 and L2 remain in force.

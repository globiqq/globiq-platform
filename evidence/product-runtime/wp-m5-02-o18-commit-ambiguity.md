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

## Advisory evidence corrections

**F01 — Reviewed execution checkpoint.** PR #85 head `4ed9a9af57d714f7bdb764aa264cd67c4c682d00` and tested merge `7cfb2bcf37ce6be35ea05287a035da75582778a9` were verified against the [Backend Harness run](https://github.com/globiqq/globiq-platform/actions/runs/47664347091) with 32/32 successful jobs and [Docs Integrity](https://github.com/globiqq/globiq-platform/actions/runs/47664347053) with a successful result. These runs apply to the reviewed head.

- The [worker job](https://github.com/globiqq/globiq-platform/actions/runs/47664347091/job/146128881076) passed 12 existing methods in 32.606 seconds and two new methods in 14.897 seconds, for 14 distinct methods. M01 was separately reported as detected and restored. There were zero failures, skips or cleanup errors. The qualified fixture and shared relay pins matched. Migration 0011 verification covered clean application, drift, empty reversal/reapplication, predecessor preservation and populated reversal refusal.
- F5 disconnected the executor, forwarded the COMMIT, and withheld the reply. Django and psycopg each reported `OperationalError` without a SQLSTATE. Backend 1975 settled and observer 1984 verified the committed generation-1 result, revision-2 attempt, 12 candidates and one each of the attributable O18 audit, receipt and execution-evidence records. Reconciliation returned COMPLETED with zero producer calls and no duplicate effect.
- F6 withheld the COMMIT and produced the same error classes without a SQLSTATE. Backend 2112 settled and observer 2121 verified zero attributable O18 effects before recovery. The original claimed state, O16 evidence and source custody were preserved. Reconciliation returned LEASED. The test waited for database-clock eligibility under the effective 10-second lease, 1-second backoff and three-attempt limit. Qualified reclaim advanced the job to generation 2, where one complete O18 result committed.
- The [WP-M5-04 namespace and no-egress job](https://github.com/globiqq/globiq-platform/actions/runs/47664347091/job/146128881214) passed its 12 existing methods in 78.293 seconds, with zero new fault methods and empty cleanup errors.

**F02 — Attribution.** The new assertions verify the exact expected candidate values, scoped source identity, result digest, O18 audit attribution, receipt linkage and execution generation. The `result_grant_id` transition lacks a comparison to an independently obtained expected human result grant. The expected intent digests are computed by the existing `Intent.bind_extraction_result` using independently specified fields. The assertions establish scoped binding consistency. Independent validation of the canonical encoding algorithm remains outstanding. These evidence limits establish no product defect.

**F03 — Scoped non-interference.** The snapshots cover the tested job and attempt, candidates, O18 audit, receipt and execution evidence, original O16 receipt and audit, and other audits for the attempt. They also cover the document version, upload intent, custody audits for those resources, exact source bytes and filesystem identity metadata, and correction and review records for the tested document version. Database-wide non-interference remains unverified.

**F04 — Recovery.** After qualified reclaim the old lease yielded `IntentConflict`. The submitted stale envelope carried both the previous owner and previous generation. Isolated owner-only and generation-only rejection cases were outside this new test. Same-lease resubmission and a dedicated concurrent-reclaim race at the ambiguous commit boundary are NOT_RUN. The observed timing and retry values apply to the synthetic run.

**F05 — Mutation and environment.** M01 was a single in-memory probe of the completed-evidence verifier using a synthetic inconsistent observation. The original verifier rejected the observation, the assertion detected the temporary bypass, and restoration reproduced the rejection and normal reconciliation with unchanged persisted evidence. Actual database corruption recovery and comprehensive mutation coverage remain unverified. The no-egress evidence applies to the separate 12-method WP-M5-04 job. F5 and F6 were excluded from that selection. Local product execution remains BLOCKED_ENV.

### Proposed residual limitations for Founder review

| ID | Proposed limitation |
| --- | --- |
| RR-01 | Exact managed synthetic IV-01 only. |
| RR-02 | Same-lease resubmission NOT_RUN. |
| RR-03 | Dedicated concurrent reclaim during commit ambiguity NOT_RUN. |
| RR-04 | Independent exact `result_grant_id` attribution remains unverified. |
| RR-05 | Expected intent digests reuse the existing canonical binder. Independent verification of the algorithm remains outstanding. |
| RR-06 | Unrelated-effect observations are restricted to the documented snapshot scope. |
| RR-07 | The stale-lease rejection exercises owner and generation together. Isolated guard cases remain outside this proof. |
| RR-08 | One targeted M01 mutation. Comprehensive mutation coverage NOT_RUN. |
| RR-09 | The synthetic read seam leaves persisted database corruption recovery unverified. |
| RR-10 | The bounded relay covers the two observed COMMIT cases. Exhaustive transport failure coverage remains unverified. |
| RR-11 | HTTP acknowledgement loss, power loss, database failover and coordinated restore NOT_RUN. |
| RR-12 | The separate namespace-proof job excludes the new F5/F6 methods. |
| RR-13 | Local PostgreSQL product execution BLOCKED_ENV. Product evidence comes from hosted synthetic execution. |
| RR-14 | Independent human review NOT_PERFORMED. L-045/W-002 remains limited to its applicable engineering QA scope. |
| RR-15 | Full WP-M5-01 and WP-M5-02 acceptance PENDING. ADR-05 RECOMMENDED_UNVALIDATED. |
| RR-16 | Full Stage 11, production worker qualification, operational custody, provider integration and exactly-once guarantees remain unverified. |

RR-01 through RR-16 await Founder acceptance. Full WP-M5-05 acceptance remains PENDING, with L-100 limited to its recorded slice. L-019, GQ-15, L2, A1/A2, existing deferrals and the canonical dependency graph remain in force. O37–O40 remain NOT_RUN.

## Founder acceptance and closure record

On 2026-12-06 (Africa/Cairo), Mohamed Ayman (Founder / Backend Lead) explicitly accepted `BOUNDED_O18_COMMIT_AMBIGUITY_VERIFICATION_ONLY` as `PARTIAL_ENGINEERING_SLICE_ACCEPTED_WITH_LIMITATIONS` for [PR #85](https://github.com/globiqq/globiq-platform/pull/85) at `aa54d17b1085ecd8a6751b2c07ee67d2788b4f83`, tested merge `57a4438946d956ac61beb6d4d45fc3ba126ae8f8`, baseline `1109d88cfca06bc3a6222b7259db8e51b3eae84f`. The Founder authorized this documentation closure. See the [Approval Ledger](../../docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md), L-101 through L-105. L-101 and L-102 retrospectively record qualification and GO granted before implementation. The prior implementation and advisory checkpoints above are retained.

- L-101 records R-M502-1 for the unchanged first-party `IV-01-content` / `dv-syn-iv-01`, 2255 bytes, SHA-256 `1302f028f0fca6467d082422ae2e7e13f390b2227548bc1017059da438e87b26`, solely for `WP-M5-02_DISPOSABLE_POSTGRESQL_O18_COMMIT_AMBIGUITY_TEST_ONLY`. The scope covers the two new scenarios and their scoped verifier probe under existing actors, managed custody, internal `DOCUMENT_EXTRACTION`, `mock-syn-v1`, and disposable synthetic Linux and PostgreSQL. IV-02 and PV-01 retain their regression-only scope. IV-05 and PV-05 remain synchronous-only.
- L-102 records the earlier Alternative C GO with D-01–D-13 and AR-01–AR-08 for the original three paths, F5/F6, M01, existing regressions, one Draft PR and mandatory CI. This closure changes only the ledger and this evidence record.
- L-103 records Founder verification based on the AI advisory review and hosted evidence. ChatGPT inspected source, runner changes, diffs, committed evidence and hosted logs. It did not rerun the tests. Codex-reported local integrity checks are separate, and independent human review remains `NOT_PERFORMED`.
- L-104 records explicit Founder acceptance of all sixteen RR-01–RR-16 limitations listed above for the exact accepted head. The earlier proposed status is part of the historical advisory record. F01–F05 are accepted within the same scope, including the limits on attribution, snapshot coverage, joint owner and generation rejection, M01 and namespace evidence.
- L-105 records partial engineering slice acceptance. The source trace is WP-M5-02, BE-M05/BE-M12, O16/O17 as supporting boundaries, O18 result acceptance as the targeted boundary, S4-I08 candidate-only behavior and S4-I28 scoped atomic evidence. S10-ADR-05 remains `RECOMMENDED_UNVALIDATED`.

### Hosted results at the accepted checkpoint

- [Backend Harness 47667919575](https://github.com/globiqq/globiq-platform/actions/runs/47667919575) passed 32/32 and [Docs Integrity 47667919541](https://github.com/globiqq/globiq-platform/actions/runs/47667919541) passed. These runs apply to the accepted correction head. The documentation closure head requires its own automatic checks.
- The [worker job](https://github.com/globiqq/globiq-platform/actions/runs/47667919575/job/146140046783) passed 12 regressions in 43.476 seconds and two recovery methods in 16.415 seconds, with zero failures, skips or cleanup errors. All three fixture pins and the shared relay pin matched. Migration 0011 clean application, no model drift, empty reversal/reapplication and predecessor preservation passed. Populated reversal was refused with history preserved.
- F5 reported Django and psycopg `OperationalError` without SQLSTATE. Backend 1982 settled and observer 1991 verified the committed generation-1 result, revision-2 attempt, 12 exact candidates, and one attributable audit, receipt and execution-evidence row. Reconciliation returned COMPLETED without reexecuting the producer or duplicating the effect. M01 was detected and restored as one separate in-memory probe.
- F6 produced the same exception classes without SQLSTATE. Backend 2118 settled and observer 2127 verified zero original O18 effects. Reclaim followed settled evidence and database-clock eligibility under the observed 10-second lease, 1-second backoff and three-attempt limit. The stale lease yielded `IntentConflict`, and one generation-2 result committed with unchanged O16 and source custody evidence.
- The separate [namespace and no-egress job](https://github.com/globiqq/globiq-platform/actions/runs/47667919575/job/146140046300) passed 12 existing methods in 61.651 seconds, with zero new methods and zero cleanup errors. `EXECUTED_PRODUCT` applies to observed synthetic behavior in scope. Local PostgreSQL remains `BLOCKED_ENV`.

Full WP-M5-01, WP-M5-02 and WP-M5-05 acceptance remain `PENDING`. L-100 remains bounded. L-019 remains `NOT_QUALIFIED / BLOCKED_POLICY`, O37–O40 remain `NOT_RUN`, and S10-ADR-11 remains `RECOMMENDED_SCOPE_GATED`. A1/A2, GQ-02, GQ-15 and L2 remain in effect. L-045/W-002 applies only to its recorded engineering QA scope. WP-M4-04 and WP-M4-05 stay deferred, WP-M4-07 stays dependency gated, WP-G-06 stays `BLOCKED_MECHANICS_APPROVAL`, AG-10 stays `BLOCKED`, DEC-31 stays `RECOMMENDED`, S10-ADR-08 stays `RECOMMENDED_POLICY_GATED`, A3 stays proposed and ineffective, and ARCH-GAP-REVIEW-COMPARISON-01 stays open. The canonical dependency graph, milestone state and completion count are preserved.

PR #85 remains Draft. Founder manual merge and post-merge verification remain pending.

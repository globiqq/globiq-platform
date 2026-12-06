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

The local runner reported BLOCKED_ENV before connecting. The existing product-private-storage CI job supplies Ubuntu 24.04, CPython 3.12, hash-locked Django 5.2.19 and psycopg 3.3.9 and disposable PostgreSQL 17.11 image digest ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f. The unchanged runner command uses tests/integration/postgres/wp_m5_01/run.py with the GitHub run ID and attempt joined by an underscore.

S4-I07/I17/I30/I31 and Stage 6 O13/O15/O41 and intent reconciliation apply to the exact managed source, atomic publication and guarded evidence handoff. The runner selects 13 unchanged storage methods, four separately seeded recovery methods and separate in-memory mutations for the qualified seal and current evidence authority checks.

### Hosted storage evidence

The [storage job](https://github.com/globiqq/globiq-platform/actions/runs/47624080203/job/146001532255) tested implementation head 88f8cbfad33aea5e9d22d5fb79ae9f27a5e27f77 at synthetic merge b6270e005b17b4f5ffff2a3c76660c64b1516601. It ran:

```bash
"$RUNNER_TEMP/wp-m5-01/bin/python" tests/integration/postgres/wp_m5_01/run.py --run-id 47624080203_1
```

The runner printed CPython 3.12.3, Django 5.2.19 and psycopg 3.3.9 and matched all three fixture pins. Original storage regression methods passed 13/13 in 6.999 seconds. Recovery methods passed 4/4 in 4.198 seconds. All four internal commands surfaced OperationalError. Each backend was settled before a separate connection checked the outcome. The existing HTTP view was outside the fault injection path.

| Case | Effective role and faulted PID | Post-fault documents / versions / operation audits / receipts | Qualified reconciliation and final counts |
| --- | --- | --- | --- |
| F5-SEAL | globiq_private_storage_custodian, 615 | 0 / 0 / 1 / 1 | SEALED. Original-key lookup succeeded. Counts stayed 0 / 0 / 1 / 1. |
| F6-SEAL | globiq_private_storage_custodian, 713 | 0 / 0 / 0 / 0 | QUARANTINED. Original-key lookup was unresolved. O13 was denied. Explicit qualified seal retry yielded 0 / 0 / 1 / 1. |
| F5-O13 | globiq_m2_runner, 568 | 1 / 1 / 1 / 1 | COMMITTED. Lookup and replay retained the same version and 1 / 1 / 1 / 1. Missing or revoked authority denied handoff. Current independent qualification returned exact bytes. |
| F6-O13 | globiq_m2_runner, 666 | 0 / 0 / 0 / 0 | SEALED. Lookup was unresolved and handoff denied. Explicit qualified same-key retry yielded 1 / 1 / 1 / 1. |

All four preserved device/inode, the complete sealed file state, 2,255 bytes, the IV-01 digest and original O12 evidence. O13 retained the original seal audit and receipt. The suite checked exact key, payload and preallocated effect attribution.

Two concrete in-memory mutants ran on independently seeded cases. Skipping the qualified seal was killed by F6-SEAL's unauthorized-publication assertion. Bypassing current evidence authority was killed by F5-O13's unqualified-handoff assertion. Both originals were restored. Other candidate mutations were NOT_RUN. The recovery oracles directly checked exact attribution, file state and absence of a reconcile-only effect. The unchanged regression suite checked object replacement and scope denial.

Migration 0010 clean apply, drift check, empty reverse/reapply, predecessor preservation and populated-history reversal refusal passed. There were no skips or cleanup errors. The first [hosted attempt](https://github.com/globiqq/globiq-platform/actions/runs/47623823289/job/146000657259) exposed a test assertion that hashed device/inode alone. The correction compares the complete sealed file state. No product file changed.

### Independently verified advisory checkpoint (F01)

Reviewed head `adf8fe487cd5e51390b02efb76640b15a9356563`, GitHub-tested merge `8b1eac101cdd4d44b06da5559c4812f086143c96`. Backend Harness [47624298737](https://github.com/globiqq/globiq-platform/actions/runs/47624298737) passed 32/32 jobs, and [Docs Integrity 47624298714](https://github.com/globiqq/globiq-platform/actions/runs/47624298714) passed. The [storage job](https://github.com/globiqq/globiq-platform/actions/runs/47624298737/job/146002224386) passed 13/13 existing methods in 6.893 seconds and 4/4 new methods in 4.126 seconds. Both executed mutants were killed and restored. Migration 0010 checks and all three hosted raw fixture hashes passed, with zero skips or cleanup errors.

| Case | Effective role | PID | Server outcome | Post-fault counts | Final counts |
| --- | --- | ---: | --- | --- | --- |
| F5-SEAL | globiq_private_storage_custodian | 615 | Committed | 0/0/1/1 | 0/0/1/1 |
| F6-SEAL | globiq_private_storage_custodian | 712 | Uncommitted | 0/0/0/0 | 0/0/1/1 |
| F5-O13 | globiq_m2_runner | 568 | Committed | 1/1/1/1 | 1/1/1/1 |
| F6-O13 | globiq_m2_runner | 666 | Uncommitted | 0/0/0/0 | 1/1/1/1 |

Counts are documents / versions / operation audits / receipts. All four internal callers received `OperationalError`. All four object-state and byte-preservation assertions passed. This checkpoint is separate from the implementation run above. The advisory evidence correction creates a new head whose CI was pending when this record was written. See the [PR checks](https://github.com/globiqq/globiq-platform/pull/81/checks) for that execution.

### Mutation coverage (F02)

| Executed mutation | Oracle | Targeted assertion message | Restoration |
| --- | --- | --- | --- |
| `skip_qualified_seal` | F6-SEAL | `Publication accepted an unqualified seal` | Original restored |
| `skip_current_evidence_authority` | F5-O13 | `Unqualified evidence was handed off` | Original restored |

Four candidates were left out of the two-mutant run:

- Exact seal attribution filter removal was `NOT_RUN`. The run used direct operation and receipt attribution assertions and inherited scope-denial checks for this evidence.
- Exact object identity verification removal was `NOT_RUN`. The run used direct file-state and byte assertions and inherited replacement rejection.
- Seal reconcile-only guard bypass was `NOT_RUN`. The run directly asserted `UnresolvedIntent` and absence of a seal audit and receipt before explicit retry.
- O13 reconcile-only guard bypass was `NOT_RUN`. The run directly asserted `UnresolvedIntent` and absence of publication, audit and receipt before explicit retry.

These four were omitted from the selected mutation set. Their cited checks are positive or negative assertions and regression evidence. Mutation evidence is limited to the two executions in the table.

### Assertion boundaries (F03)

`assert_command` checks original actor and key, operation, tenant, membership, purpose, resource and resource revision, decision and membership revision, receipt-to-audit relationship, effect ID and canonical payload digest. It does not independently compare every audit grant and policy revision field. After the denied F6-SEAL publication attempt, the test checks document and version absence. It has no separate complete O13 audit and receipt absence assertion at that point.

The pre-publication O15-compatible denial checks do not isolate missing publication from missing evidence authority. F5-O13 separately exercises missing authority, qualified handoff and revoked authority. The existing suite supplies concurrent publication, replacement, revocation and role/privilege regression coverage. Dedicated concurrent recovery and HTTP fault injection were `NOT_RUN`. Recovery across all authorization transitions remains unverified.

### Source-to-test crosswalk (F04)

| Source | Actual evidence and limit |
| --- | --- |
| [S4-I07](../../docs/09-backend-architecture/Backend-Architecture/04_Domain_and_Data_Model/registers/STAGE4_INVARIANTS.csv) | The managed O12 upload is upstream setup whose original evidence is checked for preservation. Seal and O13 exercise attributable exact source bytes and identity, preallocated version and maker, and original-key recovery. Full O12 and O13 remain outside this qualification. |
| [Stage 6 operations and seams](../../docs/09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/registers/STAGE6_OPERATIONS.csv) and [same-intent reconciliation](../../docs/09-backend-architecture/Backend-Architecture/06_Interactions_and_API_Contracts/docs/11_ERRORS_IDEMPOTENCY_CONCURRENCY.md) | O13/S02/S16 and O41/S14 are exercised through atomic publication, audit and receipt checks after backend settlement. F5 reconciles the committed intent. F6 observes absence before qualified retry. This covers only the exercised O13 and O41 effects. |
| S4-I17 and S4-I31, O15/S13, Stage 11 P0-AUTH-01 | New internal handoff checks cover the F03 scope. Cross-organization substitution and role/privilege checks are inherited. The public O15 operation and full P0-AUTH-01 matrix remain unqualified. |
| S4-I30 | Private object preservation is exercised. Retention, deletion and legal-hold policy remain open. |
| [Stage 11 runtime registry](../../docs/09-backend-architecture/Backend-Architecture/11_Detailed_Backend_Design/registers/STAGE11_RUNTIME_TEST_PLAN.csv) | P0-STORAGE-01 has related exact-object and inherited missing/replacement regression evidence. Its post-restore and reliance paths were not run. P0-AUDIT-01 has analogous O13/O41 atomicity evidence and inherited storage rollback evidence. Its Review audit fault was not run here. P0-DR-01 coordinated database, object, hold and audit restore was `NOT_RUN`. Full Stage 11 qualification remains pending. |
| [S10-ADR-06](../../docs/09-backend-architecture/Backend-Architecture/10_ADRs_and_Conditional_Baseline/adrs/S10-ADR-06.md) | Disposable Linux custody and PostgreSQL supply bounded engineering evidence. ADR-06 stays `RECOMMENDED_UNVALIDATED`. |

## Proposed residual register

These are proposed for later Founder acceptance. They describe coverage, open qualification gates and design limitations. No product defect was established by the advisory review.

| ID | Proposed residual |
| --- | --- |
| RR-01 | HTTP fault injection `NOT_RUN`. |
| RR-02 | Four candidate guard mutations `NOT_RUN`. |
| RR-03 | No dedicated concurrent recovery race executed. |
| RR-04 | Independent audit grant and policy revision attribution is incomplete. |
| RR-05 | No separate complete O13 audit/receipt absence assertion after the denied F6-SEAL publication attempt. |
| RR-06 | Pre-publication handoff denial does not isolate missing publication from missing evidence authority. |
| RR-07 | The reused relay retains its existing reply-handling limitations. Server outcome and backend settlement are checked independently. |
| RR-08 | Power-loss, crash, restored identity and coordinated filesystem/database restore `NOT_RUN`. |
| RR-09 | Local PostgreSQL `BLOCKED_ENV`. |
| RR-10 | Independent human review `NOT_PERFORMED`. Human engineering QA `NOT_PERFORMED` and waived for scope only where L-045 applies. |
| RR-11 | Provider and operational custody qualification pending. |
| RR-12 | Real source rights and original PDF/image evidence qualification pending. |
| RR-13 | Public O15, delivery handles and presigned delivery uncommissioned. |
| RR-14 | Retention, deletion and legal-hold policy unresolved. |
| RR-15 | Production failover and disaster recovery unqualified. |
| RR-16 | Full Stage 11, WP-M5-01 and M5 acceptance pending. ADR-06 stays `RECOMMENDED_UNVALIDATED`. |

## Acceptance ceiling

Partial synthetic engineering scope. Independent review is NOT_PERFORMED. Human QA is NOT_PERFORMED — WAIVED_FOR_SCOPE where L-045 applies. Full WP-M5-01 remains pending. Provider qualification, operational custody, original evidence rights, public O15, original document delivery, presigned handles, retention and legal holds, production restoration and disaster recovery remain open or NOT_RUN. S10-ADR-06 remains RECOMMENDED_UNVALIDATED.

## Founder-accepted correction checkpoint and closure

On 2026-12-06 (Africa/Cairo), the Founder accepted the bounded synthetic storage recovery slice at `984fdd04edd8bef44621ca83be55f715385fc379` as `PARTIAL_ENGINEERING_SLICE_ACCEPTED_WITH_LIMITATIONS` and authorized documentation closure. The original scoped GO and separate BA-M501-01 amendment are recorded in L-091 and L-092. L-093 records Founder verification of AI-assisted evidence, L-094 records the bounded risk acceptance, and L-095 records partial slice acceptance. [Approval Ledger](../../docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md)

The accepted checkpoint tested merge `0b3d8217b83e32a16a75f80fea4bfa7ac958a001` against effective baseline `2ea8f5e5ca13aeb23c514afd9ddb02ef4b77e113`. [Backend Harness 47625779275](https://github.com/globiqq/globiq-platform/actions/runs/47625779275) passed 32/32 jobs. [Docs Integrity 47625779171](https://github.com/globiqq/globiq-platform/actions/runs/47625779171) passed. The [storage job 146006780201](https://github.com/globiqq/globiq-platform/actions/runs/47625779275/job/146006780201) passed 13/13 existing tests in 6.729 seconds and 4/4 recovery tests in 3.959 seconds. No failures, errors, skips or cleanup errors were reported. Both concrete mutants were killed by the assertions in F02 and restored. The four omitted candidates remain `NOT_RUN` for the recorded reasons. All three hosted fixture pins matched. Migration 0010 clean apply, model-drift check, empty reversal and reapplication, predecessor preservation and populated-history reversal refusal passed.

| Case | Restricted role and backend PID | Server outcome | Post-fault to final counts | Reconciliation |
| --- | --- | --- | --- | --- |
| F5-SEAL | globiq_private_storage_custodian, 616 | Committed | 0/0/1/1 to 0/0/1/1 | SEALED. Original-key reconcile-only recovered the existing seal. |
| F6-SEAL | globiq_private_storage_custodian, 714 | Uncommitted | 0/0/0/0 to 0/0/1/1 | QUARANTINED. Original lookup was unresolved and unqualified publication denied. Qualified same-key retry sealed the original object. |
| F5-O13 | globiq_m2_runner, 569 | Committed | 1/1/1/1 to 1/1/1/1 | COMMITTED. Original-key replay retained the exact version. Missing or revoked evidence authority denied handoff. Current independent qualification permitted exact internal JSON. |
| F6-O13 | globiq_m2_runner, 667 | Uncommitted | 0/0/0/0 to 1/1/1/1 | SEALED. Original lookup was unresolved and handoff denied. Explicit qualified same-key retry published once. |

Counts are documents / versions / operation audits / receipts. Each internal caller received `OperationalError`, and the independent observer confirmed the outcome after backend settlement. All four passed identity, complete file-state, digest, size and byte-preservation assertions for 2,255 approved IV-01 bytes. The F03 attribution limits and F04 coverage ceilings still apply.

The Founder accepted all sixteen residuals in the preceding register solely for this synthetic engineering slice. L-094 preserves the complete accepted list. ChatGPT reviewed the repository and hosted evidence and did not independently execute the tests. Independent human review remains `NOT_PERFORMED`. Human engineering QA remains `NOT_PERFORMED` and waived for scope only where L-045/W-002 applies. Local PostgreSQL remains `BLOCKED_ENV`.

Full WP-M5-01, the five deferred QA areas beyond this evidence, and M5 acceptance remain pending. No new WP-M5-02 prerequisite acceptance applies. ADR-06 remains `RECOMMENDED_UNVALIDATED`. Founder manual merge is pending. Closure-head CI was pending when this record was written. The accepted execution above is separate from the closure-head run, and post-merge verification remains pending. [PR checks](https://github.com/globiqq/globiq-platform/pull/81/checks)

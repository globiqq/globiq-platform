# WP-M1-04 decision record — framework evidence and implementation path

**Status: ACCEPTED, `FOUNDER_VERIFIED`** ([L-036](APPROVAL_LEDGER.md)), subject to green CI on the final acceptance commit; not merged. **Django + Django REST Framework** is the **conditional** implementation path for M2. This is not product security or architecture acceptance. `S10-ADR-02` stays `DEFERRED_TECH_SELECTION`. **M1 is not exited. No M2 work is authorized.** The 103 product tests are **NOT_RUN**.

| Field | Value |
| --- | --- |
| Work Package | [WP-M1-04](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M1-04.md): P0, `R4-POLICY-AUTHORITY`, `DECISION_GATE`, gates GQ-01, GQ-02, GQ-12, GQ-15 |
| Authorization; decision and acceptance | [L-035](APPROVAL_LEDGER.md), documentation only; L-036 from [PR #31 comment 7267076177](https://github.com/globiqq/globiq-platform/pull/31#issuecomment-7267076177) |
| Decision owner and verifier | Mohamed Ayman, Founder / Backend Lead (**not independent**) |
| Prepared by | Claude Code, which also implemented both candidates. Preparation is assistive; it is not a review or an approval |
| Independent QA, independent technical review | **NOT_PERFORMED**. GQ-12: NOT_PERFORMED (not required for engineering review under v1.1; see section 11) |

## 1. Baseline and sources

`main` `9d590ec766cafba19fb15a5a210d7768cb3e1951` (merge of PR #30, 2026-11-30 01:34:28 UTC). CI on that commit, all success: [docs integrity 46335681603](https://github.com/globiqq/globiq-platform/actions/runs/46335681603) (Main guard passed), [harness and DB lifecycle 46335681689](https://github.com/globiqq/globiq-platform/actions/runs/46335681689), [Django 46335681621](https://github.com/globiqq/globiq-platform/actions/runs/46335681621), [FastAPI 46335681566](https://github.com/globiqq/globiq-platform/actions/runs/46335681566).

| Source | Pin |
| --- | --- |
| WP-M1-04 packet | SHA-256 `8d8af83544746ec6935176e832fa3b8d775547abacb291fc16049e999a38ea15` |
| [`S10-ADR-02`](../../09-backend-architecture/Backend-Architecture/10_ADRs_and_Conditional_Baseline/adrs/S10-ADR-02.md) | `afedef006fa8371794a6e6b4d725c7633f188c53190a78d450b0b73c8876d29e` |
| [`S10-ADR-01`](../../09-backend-architecture/Backend-Architecture/10_ADRs_and_Conditional_Baseline/adrs/S10-ADR-01.md) | `1afe5f87474fe1a09d260904d92d300a45a88afe8337eae4402f5c2d9cb04171` |
| [Frozen oracles](../../../experiments/framework-spike/WP-M1-01.md) (L-029, L-030) | file `a95e273d70a0c6797574c340af1ffde3368b907fba636978b219aaa9b5651478`; 15 input digests verified on every candidate run |
| [Milestone entry and exit](../Backend-Implementation-Plan/02_Work_Breakdown/04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md), [summary](../Backend-Implementation-Plan/04_Final_Handoff/03_MILESTONE_GO_NO_GO.md) | Plan v1.0 manifest (L-023) |
| [Change control](../Backend-Implementation-Plan/03_Agents_Team_Quality/09_CHANGE_CONTROL_AND_POLICY_EXCEPTIONS.md), [plan change control](../Backend-Implementation-Plan/04_Final_Handoff/11_PLAN_CHANGE_CONTROL.md), [architecture sign-off protocol](../../09-backend-architecture/Backend-Architecture/10_ADRs_and_Conditional_Baseline/docs/09_CHANGE_CONTROL_AND_REVIEW.md) | pinned originals |
| [Plan v1.1 amendment](../plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md) | L-024 |

## 2. Accepted reference results

All `EXECUTED_REFERENCE_ONLY`, isolated candidates, real PostgreSQL 17.11 in disposable CI. Counts are from the runs on `9d590ec`.

| | Django/DRF ([record](WP-M1-02_EXECUTION_RECORD.md), L-032) | FastAPI ([record](WP-M1-03_EXECUTION_RECORD.md), L-034) |
| --- | --- | --- |
| EO-01 to EO-15 | 15 PASS | 15 PASS |
| Same 19 P0 negatives | 19 PASS | 19 PASS |
| Candidate-specific checks | none | 15 PASS (sessions, CSRF, validation, telemetry) |
| Mutations detected | 7/7 | 9/9 (the same 7, plus CSRF and expiry) |
| Migrations apply, roll back, reapply (empty database) | PASS | PASS |
| Versions | Django 5.2.19, DRF 3.18.3 | FastAPI 0.163.1, SQLAlchemy 2.1.8, Alembic 1.20.1 |
| Lock SHA-256 | `62cfc862c9eeafdc1b31f46afce9db61f1d8c230463501217e07b833d533eb67` | `fbf263150c22c27b067a80726e097aa22814958fd10c88fe0f15b184e027713f` |
| Application code lines; Linux packages | 380; 7 | 586; 20 |

The two satisfied the same oracles and P0 negatives. **The oracle results do not separate them.** More tests and mutations on the FastAPI side cover its own handwritten code and are not a quality advantage. 41 of the FastAPI application lines exist only to reproduce Django's input rules, which a product would not have to do.

## 3. Founder direction

Given by the Founder in the Claude Code session of 2026-11-30 (an instruction, not a signature):

> "I select Django + Django REST Framework as Globiq's Backend implementation framework for the upcoming M2 development work."

The Founder states that this is an explicit Founder technical direction, not an agent recommendation, and that the Django/DRF against FastAPI choice is **not to be reopened without new material evidence**.

**Formal decision** ([comment](https://github.com/globiqq/globiq-platform/pull/31#issuecomment-7267076177), 2026-11-30 02:31:07 UTC, on head `c2b78f88da8baf5b70539eea9bc274ff8180fae1`):

> "I formally select Django + Django REST Framework as Globiq's conditional Backend implementation path for M2."

**Scope:** a conditional implementation path for M2 under change level **L1** ("proposed ADR/framework/schema/API contract change; record impact/alternatives and owner signoff before affected implementation; no automatic architecture acceptance"). It is **not** acceptance of the product architecture or of any ADR, and it authorizes no M2 implementation, deployment, real data or release.

## 4. Team fit — Founder-reported evidence

> "Most of the Globiq development team has substantially greater experience with Django than with FastAPI."

The Founder records this as **decisive** for the implementation direction, and expects it to improve implementation efficiency, maintainability, onboarding and defect investigation. It is a report by the Founder. It is **not** a measured productivity study or an independently validated skill assessment. No headcount, experience level, productivity or cost figure is recorded. The repository contains no existing backend server that could corroborate or contradict it.

## 5. Rationale and trade-offs

| Founder basis | What the evidence shows | Limit |
| --- | --- | --- |
| Equal oracle and P0 results | Section 2 | Equal results justify neither choice by themselves |
| Authorization, transaction, audit, concurrency on real PostgreSQL | Shown by both, with mutation proofs | Scripted concurrency; superuser; one synthetic field |
| More maintained authentication, session, CSRF and administrative infrastructure | Django supplies password hashing, sessions, CSRF and inactive-user handling that FastAPI needed handwritten or lacks | **Administrative infrastructure was not used or tested.** Built-in functions are not product security validation. Domain authorization is handwritten in both |
| Django 5.2 LTS | [Django's table](https://www.djangoproject.com/download/), read 2026-11-30: 5.2 LTS extended support to April 2028 | The product version is pinned by a later task; an upgrade is needed before that date |
| Team fit | Section 4 | Founder-reported |

**Trade-offs accepted by choosing this path (engineering judgement):** domain code tends to couple to the Django ORM; asynchronous and OpenAPI-first use is unproven here (DRF schema tooling was not evaluated); synchronous operation is assumed.

**Not measured:** performance, load, hosting cost and operational effort. CI job time (137 s Django, 103 s FastAPI on `9d590ec`) is **not** performance evidence; password verification differed greatly (1,249 ms against 94 ms, median of 7, one Windows machine), which probably accounts for much of it. These are outstanding evidence and do not by themselves reopen the direction.

## 6. Why FastAPI is not selected for the core backend now

- The team has substantially less experience with it (Founder-reported, decisive).
- The candidate had to write security-sensitive session, CSRF, password and input code that Django largely supplies, which Globiq would own and maintain.
- It carries more packages (20 against 7). In the 12 months to 2026-11-30, PyPI listed 127 FastAPI releases across 44 minor lines against 31 Django releases across 5.

**FastAPI is not shown to be defective.** It met every frozen oracle and P0 negative. It stored only session-token digests, used shorter sessions and had explicit transaction handling. Its weaknesses found here are candidate choices that can be fixed. A later separately justified service may be assessed on its own evidence; this record decides nothing about one.

## 7. Comparison bias and evidence limits

- **Not independent:** one agent built both, Django first. FastAPI reused the decision order, reason codes, row-lock design, triggers and closely transcribed oracle and P0 tests, and benefited from earlier mistakes.
- FastAPI's input handling was adjusted to match Django, so Django was the reference there; that comparison ran locally and only partly in CI.
- The agent's earlier preflight recommendation also favoured Django, which matched the ADR's prior "leading hypothesis".
- The oracles were drafted with Codex and approved by the Founder.
- Few CI runs; no stress or deadlock testing; one synthetic field; database superuser; no product service.
- Django ran only under its test server. No production server was selected or tested.
- Verification of both candidates was Founder-led.

## 8. Security risks inherited from the candidates

L-032 and L-034 accepted these **for the isolated candidates only**. **None of those acceptances applies to M2 or product work.**

| Both candidates | FastAPI also |
| --- | --- |
| Database superuser; no restricted role or row-level security; trigger bypass and `TRUNCATE` possible | Handwritten session, CSRF and password code without independent review |
| Fictional identity; no rate limiting, lockout or logout | No session cleanup; no `Secure` cookie; session not rechecked inside the decision |
| Best-effort denial audit; no separate read permission or read audit; specific denial reasons to members | Some unhandled 500s; database messages may include input values |
| Incomplete mutation coverage; deadlocks, performance, deployment, backup and recovery untested | Limited input-parity proof; egress not measured at network level |

## 9. Findings not in the accepted records

Found on 2026-11-30 by reading candidate code, settings and installed dependency source. **Not behaviour-tested.** The check scripts are not in the repository. No candidate was changed.

| Candidate | Finding |
| --- | --- |
| FastAPI | scrypt uses N=2^14, r=8, **p=1**. [OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html), read 2026-11-30, lists N=2^14 only with **p=5**: the setting is **below that guidance**. This was an implementation error |
| FastAPI | The user table has no active flag; there is no way to deactivate a user and end access |
| FastAPI | CSRF relies on the token alone; no `Origin` check |
| **Django** | Log settings set `django.request` and `django.server` to `CRITICAL`, so **unhandled server errors are not logged** |
| **Django** | The default database session backend **stores the raw session key**; read access to that table would allow session takeover |
| **Django** | Session lifetime is the **14-day default**; session and CSRF cookies are **not `Secure`** |
| Django (favourable) | PBKDF2 with 1,000,000 iterations, above OWASP's 600,000; inactive users and password changes end access; `Origin` is checked when present (all read in source, untested here) |

**The three Django findings apply to the selected path.** Product work must address them and test the result.

**Founder disposition (L-036):** acknowledged, **not accepted**. The findings "require appropriate assessment, configuration, implementation and product-level testing before the relevant M2 security work can be accepted." Django's administration capabilities were not tested, and its built-in components are not claimed to meet product security requirements.

## 10. Open requirements and validation gates

- **Product FLV-7** for every security-sensitive M2 change: product P0 negatives (`EXECUTED_PRODUCT`), real PostgreSQL evidence, fail-closed authorization, atomic audit verification, a per-Work-Package risk acceptance before merge and worker-path coverage where relevant.
- **Spikes:** SP-01 `PARTIAL_REFERENCE_ONLY` in its register (unchanged; the candidates add reference evidence only), SP-02 and SP-06 open. Stage 9 product runtime proof `BLOCKED`; final architecture gate not met; AG-16 `OPEN`.
- **ADRs:** `S10-ADR-02` `DEFERRED_TECH_SELECTION`; `S10-ADR-01` `RECOMMENDED_UNVALIDATED` (neither slice tested modularity); `S10-ADR-04` and others unchanged. The plan routes ADR reconciliation through WP-M7-01 and WP-M7-02.
- **For the M2 packets to specify and test:** restricted database role, row-level security and pooled tenant context; identity, session storage and lifetime, secure cookies, logout, revocation, rate limiting; password hashing; server-error logging; production server; migrations on populated data; recovery.

## 11. Architecture and QA approval requirements

Plan v1.1 replaced independent **code** review. It did not amend the architecture package or remove QA roles (conflict C-3). Nothing below is waived.

| Requirement | Source | Position for this record |
| --- | --- | --- |
| A1. Packet limits the agent to read-only planning, `NO_CODE_OR_POLICY_EFFECT`; `R4` is "human authority only, no AI implementation or auto-approval" | WP-M1-04 packet; owner rules | **Determined (L-036):** preparation was within L-035; no autonomous policy decision, ADR approval or implementation was authorized |
| A2. Human reviewer role: "Authorized business/rightsholder + QA where applicable"; "independent competent reviewer when needed" | Packet; governance map | **Determined (L-036):** Founder-led verification for this limited L1 decision record. Further QA for M1 exit or architecture acceptance stays open |
| A3. `S10-ADR-02` acceptance: product P0 evidence, explicit approver, dated sign-off; owner "Backend Lead + Aya QA" | ADR; ADR register | **Open.** Required before any `ACCEPTED`; Founder substitutions for earlier tasks do not cover it |
| A4. Architecture changes: "Independent technical reviewer plus founder/competent business rightsholder where business policy or customer rights changes" | Architecture sign-off protocol, step 4 | **Open for ADR changes**; no independent reviewer is assigned. See T4 |
| A5. Architecture baseline sign-off lists QA, AI/Data, Frontend and DevOps reviewers, all `PENDING` | Same, sign-off skeleton | Open; concerns the architecture baseline |
| A6. "Exact P0 list and mandatory checks remain subject to review by founder and QA" | Milestone entry and exit, introduction | **Open for M1 exit.** QA review has not happened; the Founder acted as task-specific QA substitute for WP-M1-01 to M1-03 only |

## 12. Gate reconciliation

The table keeps the proposals as drafted; the Founder's dispositions follow it. No source is edited.

| # | Tension | Proposed disposition | If rejected: blocker and authority needed |
| --- | --- | --- | --- |
| T1 | M1 exit needs an "evidence-linked founder framework selection"; the architecture gate says "**framework selection OPEN** until fair spike and relevant runtime tests" | Record the Founder's conditional path as the plan's M1 selection. The architecture gate and `GATE-FRAMEWORK-SELECTION` pin **stay OPEN**, pending product runtime tests and architecture acceptance | M1 cannot exit until the gate is closed through L1/architecture change control, with the A3 and A4 authorities and product tests |
| T2 | Summary no-go: "Framework selected from reference-only anecdote"; primary table: "No declaring a winner from old reference prototype alone" | Not triggered: the basis is new, equal-oracle, two-candidate runtime evidence on real PostgreSQL with mutation proofs, plus Founder-reported team fit. The evidence remains **reference-only**, and the decisive team-fit input is a report, not a measurement | M1 cannot exit without further evidence, at least product-level tests, under a new authorization |
| T3 | ADR needs product evidence and Aya/QA co-ownership | These bind **ADR acceptance**, not the L1 path. The ADR stays deferred | The path could not be recorded without QA approval (Aya, or a substitute the Founder lawfully designates for this task) |
| T4 | Sign-off protocol asks for an independent technical reviewer on changes | No ADR text or status changes, and Django/DRF is already the ADR's leading hypothesis, so no superseding ADR is made now. Read as binding on ADR acceptance or change | If it reaches this L1 path, recording it is blocked until an independent technical reviewer is assigned and decides |
| T5 | M2 entry row lists WP-M1-04; WP-M2-01's own dependencies are only WP-M0-03 and WP-M0-05 | Apply the stricter rule: **no M2 Work Package, WP-M2-01 included, starts before WP-M1-04 is accepted**. Registers unchanged | WP-M2-01 could be proposed on its own dependencies; it still needs its own authorization |

On the agent's reading, **no source rule expressly prevents recording a conditional L1 path** with the Founder as owner. That reading depends on T3, T4, A1 and A2, which only the Founder or the named authority can settle.

### Founder dispositions (L-036)

| # | Disposition |
| --- | --- |
| T1 | The conditional path satisfies the implementation-framework selection element of the M1 plan, subject to separate exit verification. The architecture selection gate stays **OPEN** and `S10-ADR-02` deferred |
| T2 | Not based on an old reference prototype alone. Still reference-only; no product readiness |
| T3 | Product P0 evidence and the relevant Aya/QA architecture approval stay **mandatory** before ADR acceptance. Not waived |
| T4 | No ADR modified, superseded or promoted. The sign-off protocol still applies to formal ADR changes. No independent architecture review is claimed. **If a competent authority establishes that it is mandatory for this direction itself, the affected M2 authorization stays blocked until resolved** |
| T5 | No M2 Work Package, WP-M2-01 included, is authorized before WP-M1-04 is accepted. M1 exit and M2 entry are assessed separately |

The decision is `FOUNDER_VERIFIED`. The blockers described above for a rejected proposal do not arise from these dispositions, apart from the condition in T4.

**Change proposal (plan change control item 3): CP-M1-04-01.** Change: Django/DRF as the conditional backend implementation path for M2. Alternatives: section 6, and recording `NO_GO`. Rollback: section 13. Evidence: sections 2 to 9. Authority: Founder decision in the verification comment. It rebaselines no ADR, pin or plan version.

## 13. Reversal triggers and migration implications

**Reopen only on new material evidence**, for example: a product P0 failure caused by the framework; a restricted role or row-level-security tenant context that proves unworkable; a serious unpatched advisory; a material change in the team; OpenAPI or asynchronous needs becoming central; a support or upgrade path that cannot be met before April 2028; or contrary evidence at M7.

A reversal needs a superseding decision stating data, contract and migration impact. Historical decisions and audit records are never deleted. Down-migrations that drop history are not a product rollback.

| When | Cost (judgement; not estimated in time) |
| --- | --- |
| Before WP-M2-02 | Low: isolated candidates only |
| After identity and tenancy | Medium to high: application and persistence rewrite; password-hash and session migration |
| From M3 | High: protected history and migrations must be preserved |

SQL constraints and triggers and HTTP-level oracles are the most portable parts. Nothing is deployed and no product data exists.

## 14. M2 entry conditions

All are needed. Item 1 is met only after green CI on the acceptance commit and the human merge.

1. WP-M1-04 verified, accepted in the ledger and merged.
2. M1 exit under FLV-8, in a separate record against merged `main`. The M2 entry row names WP-M0-03, WP-M0-05 and WP-M1-04; requiring the M1 exit first is a **proposed** extra condition, neither adopted nor rejected in L-036, which says both are assessed separately.
3. A separate authorization for each M2 Work Package, with paths, dependencies, runtime, data scope and its QA or reviewer arrangement.
4. Dependencies: WP-M2-01 on WP-M0-03 and WP-M0-05; WP-M2-02 on WP-M1-04 and WP-M2-01, `R3-PROTECTED-STATE`, under FLV-7.
5. M2 no-go stays: "No protected write if tenant/resource/right/hold guards unqualified."
6. The section 9 findings are addressed and product-tested before the relevant M2 security work is accepted, and no T4 review requirement is outstanding.

## 15. Decision risks for Founder disposition

These are risks of **making this decision now**. They are separate from the candidate risks and accept nothing for production.

| ID | Risk |
| --- | --- |
| DR-1 | The evidence comes from isolated reference candidates, not production-tested services |
| DR-2 | The candidates are not independent, and the preparer built both |
| DR-3 | The decisive team-fit input is Founder-reported and unmeasured |
| DR-4 | Performance, hosting cost and operational effort are unmeasured |
| DR-5 | Django production serving, restricted role, row-level security, pooling, administration, OpenAPI and asynchronous use are untested |
| DR-6 | No independent QA or technical review; section 11 requirements remain open |
| DR-7 | ORM coupling raises the cost of a later reversal |

**Founder disposition (L-036):** DR-1 to DR-7 are acknowledged and accepted **only for making the conditional implementation-path decision**. They are not acceptance of product security or release risks, and no L-032 or L-034 acceptance carries into M2.

## 16. Founder verification and acceptance

- [PR #31 comment 7267076177](https://github.com/globiqq/globiq-platform/pull/31#issuecomment-7267076177) by `mohamedayman12oo54-cmd`, 2026-11-30 02:31:07 UTC, verifies head `c2b78f88da8baf5b70539eea9bc274ff8180fae1`: the three-file scope, L-035, this record, the accepted reference evidence, governance and ADR sources, and residual risks. Decision `FOUNDER_VERIFIED`.
- CI on that head, both success: [46340671931](https://github.com/globiqq/globiq-platform/actions/runs/46340671931) (docs integrity), [46340671988](https://github.com/globiqq/globiq-platform/actions/runs/46340671988) (`backend-harness`, `test-db-lifecycle`). The candidate workflows did not run on this documentation change; their evidence is the `main` runs in section 1.
- Acceptance recorded in L-036. The commit recording it changes only the ledger and this record; its CI result is reported on PR #31.

## Pending

1. Green CI on the final acceptance commit.
2. Human merge.
3. M1 exit, separately under FLV-8. M2 is not authorized.

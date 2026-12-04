# M1 exit record — DRAFT, M1 NOT EXITED

> **Status:** **BLOCKED.** The QA review of M1 has **not** happened, there is **no** Founder FLV-8 verification, and **no** exit event is recorded. This file is preparation only. A blank field is not an approval.

| Field | Value |
| --- | --- |
| Milestone | M1, increment A: equivalent Django/DRF and FastAPI security slices, and the framework selection |
| Reviewed commit | `main` `556c2dd32a5d2bf71fed6195f280f34151136bfa` (merge of PR #31) |
| QA review (section 6) | **NOT RECORDED** |
| Founder FLV-8 verification (section 8) | **NOT RECORDED** |
| Ledger exit event | **None**. The last event on the reviewed commit is L-036 |
| Prepared by | Claude Code, on 2026-11-30. It also implemented both candidates. Preparation is assistive; it is not QA, a review or an approval |
| Independent code review | **NOT_PERFORMED** (GQ-12: not required under v1.1) |

## 1. Basis

The Founder's instruction in a Claude Code session on 2026-11-30 (an instruction, not a signature) asked for the QA review package and the exit record on branch `docs/m1-formal-exit`, as one Draft PR, with files under `source-of-truth/` only. It sets:

- **Preferred QA route:** Aya as the actual human QA reviewer, subject to availability, eligibility and verifiable evidence. No substitute without a separate Founder decision.
- **Proposed order for this closeout:** complete the formal M1 exit before authorizing any M2 Work Package. This is not a change to any dependency register. The source M2 entry row lists WP-M0-03, WP-M0-05 and WP-M1-04, and no source found states that M1 exit must come first.

Rules: [milestone entry, exit and NO-GO](../Backend-Implementation-Plan/02_Work_Breakdown/04_MILESTONE_ENTRY_EXIT_AND_NO_GO.md) (primary), [go/no-go guide](../Backend-Implementation-Plan/04_Final_Handoff/03_MILESTONE_GO_NO_GO.md), [acceptance matrix](../Backend-Implementation-Plan/04_Final_Handoff/registers/MILESTONE_ACCEPTANCE_MATRIX.csv), FLV-8 in [Amendment A1](../plan-amendments/v1.1/GOVERNANCE_AMENDMENT.md) (L-024), and the [WP-M1-04 decision record](WP-M1-04_DECISION_RECORD.md).

## 2. Evidence on `main`

PR #31 was merged by the maintainer on 2026-11-30 02:38:54 UTC. Parents `9d590ec` and `91b5fe3`; the merged content equals the PR head.

| Run | Commit | Result |
| --- | --- | --- |
| Docs integrity [46342176354](https://github.com/globiqq/globiq-platform/actions/runs/46342176354) | `556c2dd` | `docs-integrity` success: 29 tests and six checks; **Main guard ran and passed** |
| Backend harness [46342176377](https://github.com/globiqq/globiq-platform/actions/runs/46342176377), `backend-harness` | `556c2dd` | success: 178 PASS, 1 XFAIL; `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`; **103 product tests NOT_RUN** |
| Same run, `test-db-lifecycle` | `556c2dd` | success: PostgreSQL 17.11, disposable database created, used and dropped; no schema |
| Django candidate [46335681621](https://github.com/globiqq/globiq-platform/actions/runs/46335681621) | `9d590ec` | success: **34 PASS** (15 oracle cases, 19 P0 negatives); **7/7 mutations detected**; final rerun 34 PASS |
| FastAPI candidate [46335681566](https://github.com/globiqq/globiq-platform/actions/runs/46335681566) | `9d590ec` | success: **49 PASS** (15 oracle cases, 19 P0 negatives, 15 FastAPI checks); **9/9 mutations detected**; final rerun 49 PASS |

- The candidate workflows are path-filtered and did not run on `556c2dd`. Between `9d590ec` and `556c2dd` nothing changed outside `source-of-truth/`, so the candidate runs describe the code on `main`.
- Both candidate runs verified the 15 frozen fixture digests and, on PostgreSQL 17.11, applied the migrations to an empty database, rolled them back and reapplied them. Django: 22 tables, 4 functions, 9 triggers; only `django_migrations` left after rollback. FastAPI: 16 tables, 4 functions, 9 triggers; models matched; only `alembic_version` left.
- These counts come from the run logs. No artifacts are stored, and GitHub expires logs.
- All candidate evidence is **`EXECUTED_REFERENCE_ONLY`**. No test was run for this record.

## 3. Work Packages

All four comments are unedited, final-head CI succeeded before each merge, and the maintainer merged each PR with a merge commit. `main` CI passed after each merge.

| WP | Authorization → acceptance | PR; verified → final head | Merge (UTC) | Record |
| --- | --- | --- | --- | --- |
| M1-01 equal oracles | L-028, L-029 → L-030 | [#28](https://github.com/globiqq/globiq-platform/pull/28); `ba3e26a` → `a380988` | `0a3ce94`, 2026-11-29 22:42 | [specification](../../../experiments/framework-spike/WP-M1-01.md) |
| M1-02 Django/DRF slice | L-031 → L-032 | [#29](https://github.com/globiqq/globiq-platform/pull/29); `6ebfb33` → `ea45ab2` | `8004418`, 2026-11-29 23:56 | [execution record](WP-M1-02_EXECUTION_RECORD.md) |
| M1-03 FastAPI slice | L-033 → L-034 | [#30](https://github.com/globiqq/globiq-platform/pull/30); `6d76376` → `d12ff28` | `9d590ec`, 2026-11-30 01:34 | [execution record](WP-M1-03_EXECUTION_RECORD.md) |
| M1-04 framework decision | L-035 → L-036 | [#31](https://github.com/globiqq/globiq-platform/pull/31); `c2b78f8` → `91b5fe3` | `556c2dd`, 2026-11-30 02:38 | [decision record](WP-M1-04_DECISION_RECORD.md) |

Each commit after a verified head changed only the ledger and that task's record or specification.

## 4. Exit criteria

| Criterion (source) | Evidence | Status before human review |
| --- | --- | --- |
| Entry: WP-M0-01, 03, 04, 05 | L-008, L-016, L-020, L-022; M0 exited (L-025) before L-028 | Met |
| "Identical Django/DRF vs FastAPI oracles" (exit proof); equivalent protected cases pass (guide) | Section 2; Q1, Q2 and Q4 | Evidence present, reference only |
| "Evidence-linked founder framework selection"; named decision | L-036: Django/DRF, **conditional** M2 path; disposition T1, subject to separate exit verification | Recorded; exit verification pending |
| Same-oracle evidence and human framework decision (matrix) | As above | Recorded |
| NO-GO: winner declared from an old reference prototype alone, or anecdote | New two-candidate evidence and Founder-reported team fit (L-036, T2) | Not triggered on the preparer's reading; Founder to verify |
| "Exact P0 list and mandatory checks remain subject to review by founder and QA (not weakening accepted D1)" | QA so far: Founder as task-specific substitute (L-029, L-031 D3, L-033 D3; evidence review L-032, L-034). L-036 keeps further QA for M1 exit **open** | **OPEN — blocker** |
| FLV-8 record and ledger exit event | None | **Pending** |

## 5. Selection and its limits

L-036 selects **Django + Django REST Framework** as the **conditional** Backend implementation path for M2 (change level L1). It accepts no architecture, ADR or product security. The decisive team-fit input is Founder-reported. The two candidates met the same oracles and P0 negatives, so those results do not separate them.

## 6. QA review checklist

### Reviewer instructions

- The review is of **evidence for the M1 exit**. It is not a code-review gate, an architecture or ADR approval, or a product test.
- Answer every item in your own words. Nothing here pre-selects an outcome, and the preparer's observations below are leads to check, not findings or a complete list.
- State your name, role and GitHub account; whether you authored or prepared any of the work reviewed; the commit and runs you examined; and anything you could not examine.
- Record the result as **your own dated comment on this PR** from your own account. This file is not filled in for you.

Test files: Django [oracles](../../../experiments/framework-spike/django-drf/tests/test_oracles.py), [P0](../../../experiments/framework-spike/django-drf/tests/test_p0.py), [setup](../../../experiments/framework-spike/django-drf/tests/support.py), [mutations](../../../experiments/framework-spike/django-drf/mutations.py), [services](../../../experiments/framework-spike/django-drf/reference/services.py); FastAPI [oracles](../../../experiments/framework-spike/fastapi-reference/tests/test_oracles.py), [P0](../../../experiments/framework-spike/fastapi-reference/tests/test_p0.py), [setup](../../../experiments/framework-spike/fastapi-reference/tests/support.py), [own checks](../../../experiments/framework-spike/fastapi-reference/tests/test_fastapi.py), [mutations](../../../experiments/framework-spike/fastapi-reference/mutations.py), [services](../../../experiments/framework-spike/fastapi-reference/reference_app/services.py).

| # | Check | Evidence to examine |
| --- | --- | --- |
| Q1 | **Oracle integrity.** The 15 inputs, digests and expected outcomes are those approved at `9924a1d`, and both candidates verified them | [Frozen specification](../../../experiments/framework-spike/WP-M1-01.md) (its later change is status text); [shared loader](../../../experiments/framework-spike/shared/eo_fixtures.py); L-029; "15 digests ... verified" in both candidate logs |
| Q2 | **P0 classification and required negatives.** EO-01 is positive; EO-02 to EO-15 are the 14 P0 cases. Judge whether those and the 19 supplementary P0 negatives are the right and sufficient set for M1, with none downgraded | Specification "Common oracles"; both P0 files. A comparison of the two shows differences only in names, `401`/`422` status codes (L-033 D7) and the CSRF header |
| Q3 | **D1 and Stage 4 consistency.** Nothing weakens accepted D1 policy | [D1 register](../../09-backend-architecture/Backend-Architecture/D1_Identity_Authorization_and_Trust_Boundaries/registers/DECISION_REGISTER.csv) (DEC-21, 26, 27 are accepted; **DEC-31 is only recommended**); [Stage 4 invariants](../../09-backend-architecture/Backend-Architecture/04_Domain_and_Data_Model/registers/STAGE4_INVARIANTS.csv) S4-I01, I03, I05, I09, I19, I28, I29 |
| Q4 | **PostgreSQL authorization evidence:** maker-checker (EO-08, 09, 10), tenant isolation (EO-05), admin and role (EO-06), rights (EO-12), revocation (EO-04, 07), stale version (EO-11), hold (EO-13) | Oracle and P0 tests; per-fixture tables in both execution records; candidate runs |
| Q5 | **Atomic audit and rollback:** EO-01 same transaction; EO-14 audit failure; EO-15 abort at commit; denial still holds if its audit fails | `test_eo_01`, the `fault` helper, `test_p0_failed_denial_audit_still_denies` |
| Q6 | **Concurrency, locks and mutations:** EO-03, double confirmation, facts locked during an open decision, database uniqueness; M1 to M7 in both, M8 and M9 in FastAPI; migrations on an empty database | P0 "concurrency" and "database guarantees" sections; mutation files; candidate logs |
| Q7 | **Limits and untested protections** are stated honestly, and you know which matter | "Limitations" and "Not mutation-proven" in both execution records; observations below |
| Q8 | **Reference and product evidence are separated.** Nothing counts as a product pass; 103 product tests stay NOT_RUN; L-032 and L-034 risk acceptances stay limited to the candidates | Runs, ledger, records |
| Q9 | **Decision scope and security findings.** The selection stays conditional; the unvalidated findings are carried to M2 | [Decision record](WP-M1-04_DECISION_RECORD.md) sections 3, 9, 10 and 14; L-036 |
| Q10 | **Blocking judgement.** Is any mandatory P0 check failed, absent or insufficient **for the M1 exit**? If so, name it and the remediation | Q1 to Q9 |

### Observations from preparation (2026-11-30, from reading the code; not behaviour-tested)

| # | Observation |
| --- | --- |
| O1 | The only hold case, EO-13, applies a hold **and** a maker-revision change together. Its test requires the reason `HELD`; no test places a hold alone |
| O2 | Revocation between view and effect is tested for membership (EO-04) and role (EO-07). A review right removed between view and effect is not; EO-12 and the explicit-deny test set the right before the view, and the open-decision test covers removal during a decision |
| O3 | The open-decision test tries membership, role, right, hold and provenance changes. It does not try to supersede the version during an open decision |
| O4 | Accepted DEC-26 says unknown external supplier staff are not a standalone blocker. No oracle covers that case; the candidates deny any maker that is not `QUALIFIED` with a known user and person |
| O5 | Not mutation-proven in either candidate: the role, right, hold, version and revision checks individually, and the immutability triggers. Django CSRF is also not mutation-proven; FastAPI has further items in its record |
| O6 | Migrations ran on empty databases only; rollback and reapply are compared by tables and function and trigger counts. Tests connect as database superuser; no restricted role or row-level security; deadlocks untested |
| O7 | The 19 P0 names and assertions match, but each candidate has its own setup and snapshot code. One agent built both, FastAPI second |

### Outcome (exactly one, chosen by the reviewer)

| Outcome | Meaning | The comment must also contain |
| --- | --- | --- |
| `QA_APPROVED_FOR_M1_EXIT` | The P0 list and mandatory checks are adequate for the M1 exit | Answers to Q1 to Q10 |
| `QA_APPROVED_WITH_CARRIED_LIMITATIONS` | Adequate for the M1 exit, with limitations that must be carried | Answers, and each carried limitation with when it must be closed |
| `QA_CHANGES_REQUIRED` | A mandatory P0 check failed, is absent or is insufficient. M1 stays **BLOCKED** | Answers, each affected check and the remediation required. New tests need a separately authorized task |

If Aya cannot give a verifiable review, the state is **`BLOCKED_QA`** and the Founder decides separately. No reviewer is substituted automatically.

## 7. Open gates and carried items

An M1 exit would close none of these.

- `S10-ADR-02` `DEFERRED_TECH_SELECTION`; `S10-ADR-01` `RECOMMENDED_UNVALIDATED`.
- Architecture framework gate ("OPEN until fair spike and relevant runtime tests") and Stage 9 product runtime gate: **OPEN**.
- AG-04 (framework A/B; owner Founder, QA and Backend; default `DO_NOT_FREEZE_FRAMEWORK`), AG-05 and AG-06: **OPEN**. Neither M1 row names AG-04; treating it as outside the exit criteria is a reading the Founder is asked to confirm.
- AG-16: **OPEN** as a fact. GQ-12: **NOT_PERFORMED**.
- 103 product tests **NOT_RUN**. Product FLV-7 stays mandatory for security-sensitive M2 work.
- Decision record: section 9 findings (**Django:** server errors not logged, raw session keys stored, 14-day sessions and cookies not `Secure`; **FastAPI:** below-guidance password setting, no user deactivation, token-only CSRF); T3 (product evidence and Aya/QA approval before ADR acceptance); T4 (conditional blocker); DR-1 to DR-7.
- Not validated: restricted database role, row-level security and pooled tenant context; real identity, session lifetime, logout, revocation and rate limiting; auditing beyond the candidate slice (denial audit is best effort, no read audit); migrations on data; deadlocks, performance, deployment, backup and recovery.
- L-032 and L-034 risk acceptances do not extend to product development.
- Items carried from the [M0 exit record](M0_EXIT_RECORD.md), including L-012 (admin access, no branch protection).

## 8. Remaining human actions

1. **Founder:** confirm Aya's availability and GitHub account, and that the account can read and comment on this repository. No account is recorded as hers.
2. **Aya:** review and post the dated QA comment (section 6).
3. **Founder:** after the QA outcome, post a separate dated FLV-8 verification comment, in the Founder's own words, covering: `main` commit and runs examined (section 2); this PR's head; the four Work Packages; each exit and NO-GO criterion (section 4); the QA outcome and its carried limitations; the open items (section 7), including the AG-04 reading; the order "M1 exit before any M2 authorization"; and the decision. An approval uses the label `EXITED_ON_FOUNDER_VERIFICATION (independent review NOT_PERFORMED)`.
4. Only if both support exit: the exit event is appended under the next free ledger ID, and this record is completed from the two comments.
5. Green CI on the final commit, then a separate human merge.

An M1 exit authorizes **no** WP-M2-01 or other M2 work, changes no ADR, register or gate, and permits no deployment, real data or release.

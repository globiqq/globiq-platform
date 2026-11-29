# WP-M1-02 execution record — Django/DRF controlled reference slice

**Status:** **ACCEPTED, `FOUNDER_VERIFIED`** ([L-032](APPROVAL_LEDGER.md)), subject to green CI on the final acceptance commit; not merged. Evidence class: `EXECUTED_REFERENCE_ONLY` (isolated candidate). Not product evidence. The 103 product tests are **NOT_RUN**. No framework is selected.

| Field | Value |
| --- | --- |
| Authorization | [L-031](APPROVAL_LEDGER.md), 2026-11-29 UTC (date note in L-032); `R1-TEST-TOOL`, isolated candidate only |
| Baseline | `main` `0a3ce9449c921a574746f96aac0dfb82e648630e` |
| Branch, PR | `feat/wp-m1-02-django-reference-slice`, [PR #29](https://github.com/globiqq/globiq-platform/pull/29) |
| Implementation agent | Claude Code. Verifier: Founder / Backend Lead. Independent QA and code review: **NOT_PERFORMED** (code review not required under v1.1) |
| Code | [`experiments/framework-spike/django-drf/`](../../../experiments/framework-spike/django-drf/README.md), [`shared/eo_fixtures.py`](../../../experiments/framework-spike/shared/eo_fixtures.py), [workflow](../../../.github/workflows/framework-spike-django.yml) |

## Environment

- CI `ubuntu-24.04`: Python 3.12.3; PostgreSQL 17.11 from `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`, loopback only, trust auth.
- Django 5.2.19, djangorestframework 3.18.3, psycopg and psycopg-binary 3.3.9, asgiref 3.13.0, sqlparse 0.6.1, typing-extensions 4.16.0.
- [`requirements.lock`](../../../experiments/framework-spike/django-drf/requirements.lock) SHA-256 `62cfc862c9eeafdc1b31f46afce9db61f1d8c230463501217e07b833d533eb67`; installed with `--require-hashes --no-deps --only-binary :all:`; `pip check` clean.
- Local (Windows, Python 3.13.2): the same lock installed into `.devenv/venv-django`. **Database tests `BLOCKED_ENV` (exit 2)**: the local PostgreSQL 18 service is not authorized and was not contacted.

## Result on candidate head `acffb87`

CI run [46322436675](https://github.com/globiqq/globiq-platform/actions/runs/46322436675), job `django-reference`, command `python run.py`, then `python mutations.py`, then `run.py` again. The checked-out commit was GitHub's PR merge commit `e937be6`.

- Migrations from empty: 22 tables, 4 functions, 9 triggers; full rollback leaves only `django_migrations`; reapply identical.
- **34 PASS, 0 FAIL, 0 ERROR, 0 SKIP**: 15 oracles and 19 supplementary P0 negatives. Final rerun on the unmodified tree: 34 PASS.
- All databases created by each run were dropped and verified.

| Oracle | SHA-256 (frozen) | Result | Observed in persisted state |
| --- | --- | --- | --- |
| EO-01 | `30e30ace…3c478eed` | PASS | 201; one review and its audit in one transaction; `review-v1`, `audit-v1` preserved |
| EO-02 | `97e7956f…80d34248` | PASS | 403 `ALREADY_ACTIVE`; only `org-a` active; denial audited |
| EO-03 | `6831b498…c205a32e` | PASS | two attempts blocked concurrently, then one 201 and one 403; one active membership; both audited |
| EO-04 | `30762b59…acdb5cf4` | PASS | 404; audit `NO_ACTIVE_MEMBERSHIP`; no review |
| EO-05 | `85682f2b…fcd1409a` | PASS | 404 view and review, nothing disclosed; audit `NOT_FOUND` |
| EO-06 | `30b10282…8e60bb89` | PASS | 403 `ROLE_NOT_REVIEWER` despite the Admin Grant |
| EO-07 | `64e50902…14b3ac77` | PASS | 403 `ROLE_NOT_REVIEWER` after the late change |
| EO-08 | `9a996eb9…42f33ddd` | PASS | 403 `MAKER_CHECKER` |
| EO-09 | `b53d9946…23b6f848` | PASS | 403 `MAKER_CHECKER` for a second account of the same person |
| EO-10 | `b0c78fbe…9f024541` | PASS | 403 `MAKER_UNRESOLVED` |
| EO-11 | `9d104040…6f777fa8` | PASS | 403 `STALE_VERSION`; nothing retargeted to `v3` |
| EO-12 | `02138c86…8e71b0d2` | PASS | 403 `NO_REVIEW_RIGHT` |
| EO-13 | `ee438445…3cec32f7` | PASS | 403 `HELD`; hold and history preserved |
| EO-14 | `d3504b70…64f2217d` | PASS | audit insert failed after the review was staged; 503; no trace |
| EO-15 | `97c95600…8dbe1bc5` | PASS | commit aborted after both writes were staged; 503; no trace |

Every blocked review also showed no new review, state change or success audit. Full digests are in [WP-M1-01](../../../experiments/framework-spike/WP-M1-01.md) and are verified on every run.

**Supplementary P0 checks:** unauthenticated calls; CSRF; forged trust headers; forged body fields; foreign and absent resources indistinguishable; explicit deny, contributor, unknown identity, missing provenance; stale revisions, wrong evidence, superseded version; activation without eligibility; denial still holds when its audit fails; history immutable; second active membership refused by the database; concurrent double confirmation commits once; five fact changes blocked while a decision is open.

### Mutation proofs

Each runs on a throwaway copy; the unmutated copy first passes the targeted tests. All were detected by assertion failure.

| Protection removed | Test that failed |
| --- | --- |
| M1 maker-checker comparison | EO-08, EO-09 (review committed) |
| M2 actor row lock | open-decision test: membership, role and right changed |
| M3 review and audit atomicity | EO-14 (review persisted) |
| M4 one-active-membership unique index | database refusal test |
| M5 effect-time membership check | EO-04 |
| M6 tenant filter | EO-05 |
| M7 document row lock | open-decision test: hold and provenance changed |

Not mutation-proven: role, right, hold, version and revision checks individually, CSRF, and the immutability triggers. Their tests pass but were not shown to fail.

## History of the runs

- First run on `2b1b93d` ([46321574611](https://github.com/globiqq/globiq-platform/actions/runs/46321574611)): 34 PASS, 6 mutations detected. Reading it showed the open-decision test paused after the document row was already updated, so the document lock was unproven.
- `39c52e8` moved the pause before the first write and added M7. `acffb87` added the branch head to the report, which an incomplete edit had left out.
- Before the first push, the repository secret scan flagged the login serializer's `password` field declaration (a false positive); its arguments were reordered, with no baseline exception.

## Limitations and residual risks

- A candidate experiment: it satisfies no product test and no product FLV-7 requirement (L-031, D4).
- Tests connect as the database **superuser**: no application role or row-level security; a privileged account could disable triggers; `TRUNCATE` is not blocked.
- Identity is a Django session for fictional users: no real authentication, human-identity proof, rate limiting or logout.
- Denial audits are **best effort**: if that separate write fails, the request is still denied but only logged. EO-14 and EO-15 leave no diagnostic audit.
- Viewing needs active membership and an operational role; there is no separate read right and reads are not audited.
- Members of an organization receive specific denial reasons.
- Read committed with explicit row locks. A writer that changes user and document facts in one transaction could deadlock with a decision; that would fail closed but is **not tested**.
- No load, performance, deployment, backup or recovery evidence.
- Framework comparison caveat: the oracles were drafted with Codex and this candidate with Claude Code; WP-M1-04 should consider agent differences.

## Founder verification and acceptance

- [PR #29 comment 7264495881](https://github.com/globiqq/globiq-platform/pull/29#issuecomment-7264495881), 2026-11-29 23:29:10 UTC, verifies head `6ebfb33d22f00e34d39ea0d3a03dd4fe22bdbe71`: D3 evidence review, D4 residual-risk acceptance for this isolated candidate only, decision `FOUNDER_VERIFIED`. Not independent QA or code review.
- CI on that head, all success: [46322962311](https://github.com/globiqq/globiq-platform/actions/runs/46322962311) (Django candidate), [46322962342](https://github.com/globiqq/globiq-platform/actions/runs/46322962342) (`backend-harness`, `test-db-lifecycle`), [46322962279](https://github.com/globiqq/globiq-platform/actions/runs/46322962279) (docs integrity).
- Acceptance recorded in L-032. The risk acceptance does not extend to production implementation or deployment.
- The commit recording L-032 changes only the ledger and this record. Its CI result is reported on PR #29.

## Pending

1. Green CI on the final acceptance commit.
2. Human merge. WP-M1-03 and WP-M1-04 are not authorized.

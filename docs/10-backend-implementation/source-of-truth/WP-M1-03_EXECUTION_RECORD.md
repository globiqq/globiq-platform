# WP-M1-03 execution record — FastAPI controlled reference slice

**Status:** **ACCEPTED, `FOUNDER_VERIFIED`** ([L-034](APPROVAL_LEDGER.md)), subject to green CI on the final acceptance commit; not merged. Evidence class: `EXECUTED_REFERENCE_ONLY` (isolated candidate). Not product evidence. The 103 product tests are **NOT_RUN**. No framework is selected.

| Field | Value |
| --- | --- |
| Authorization | [L-033](APPROVAL_LEDGER.md), 2026-11-30; `R1-TEST-TOOL`, isolated candidate only |
| Baseline | `main` `8004418aec17719a9d814a27c01f8df4fba0d4c3` |
| Branch, PR | `feat/wp-m1-03-fastapi-reference-slice`, [PR #30](https://github.com/globiqq/globiq-platform/pull/30) |
| Implementation agent | Claude Code. Verifier: Founder / Backend Lead. Independent QA and code review: **NOT_PERFORMED** (code review not required under v1.1) |
| Code | [`experiments/framework-spike/fastapi-reference/`](../../../experiments/framework-spike/fastapi-reference/README.md), [workflow](../../../.github/workflows/framework-spike-fastapi.yml). The shared loader, frozen specification and Django candidate are unchanged |

## Environment and dependencies

- CI `ubuntu-24.04`: Python 3.12.3; PostgreSQL 17.11 from `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`, loopback only, trust auth, databases `globiq_test_wpm103_*`.
- FastAPI 0.163.1, Starlette 1.10.0, Uvicorn 0.54.0, Pydantic 2.14.3, SQLAlchemy 2.1.8, Alembic 1.20.1, psycopg 3.3.9, opentelemetry-api 1.45.2.
- [`requirements.lock`](../../../experiments/framework-spike/fastapi-reference/requirements.lock) SHA-256 `fbf263150c22c27b067a80726e097aa22814958fd10c88fe0f15b184e027713f`; installed with `--require-hashes --no-deps --only-binary :all:`; `pip check` clean.
- **Verification before installing (D5), 2026-11-30:** one wheel per pin for Linux cp312 and Windows cp313 downloaded and hashed against PyPI; `Requires-Dist` and `Requires-Python` read from each wheel; the graph closed over the pins; no advisory listed by OSV or PyPI.
- **One correction to the approved list:** `colorama 0.4.6` is required by nothing on either target, so it is **not** locked. No version changed. 21 pins: 20 on Linux plus `tzdata` on Windows.
- **Telemetry:** `fastapi` requires `opentelemetry-api` (wheel metadata). FastAPI also ships built-in telemetry that environment variables can turn on; the app disables it in code. No SDK, exporter or instrumentation is installed. The server removes `OTEL_*` settings and refuses Python-level connections outside loopback. That guard does not cover libpq, name lookups or other processes; there is no network-level egress measurement.
- Local (Windows, Python 3.13.2): the lock installed into `.devenv/venv-fastapi`. **Database tests `BLOCKED_ENV` (exit 2)**; PostgreSQL 18 was not contacted.

## Result on candidate head `90e973e`

`90e973e4b6aef461e00d31b737355c9848ecf3fc`; the checked-out commit was GitHub's PR merge commit `1e2285f`. CI, all success: [FastAPI 46331475789](https://github.com/globiqq/globiq-platform/actions/runs/46331475789), [Django 46331475768](https://github.com/globiqq/globiq-platform/actions/runs/46331475768) (34 PASS, 7/7), [harness and DB lifecycle 46331475799](https://github.com/globiqq/globiq-platform/actions/runs/46331475799), [docs integrity 46331475826](https://github.com/globiqq/globiq-platform/actions/runs/46331475826).

Commands: `run.py`, `mutations.py`, `run.py` again on the clean tree, `measure.py`.

- Migrations from empty: 16 tables, 4 functions, 9 triggers, matching the models; full rollback leaves only `alembic_version`; reapply identical.
- **49 PASS, 0 FAIL, 0 ERROR, 0 SKIP**: 15 oracles, 19 P0 negatives, 15 FastAPI checks. Final rerun: 49 PASS.
- The runner confirmed that the 34 oracle and P0 test names equal the Django candidate's.
- All databases created by each run were dropped and verified.

| Oracle | SHA-256 (frozen) | Result | Observed in persisted state |
| --- | --- | --- | --- |
| EO-01 | `30e30ace…3c478eed` | PASS | 201; one review and its audit in one transaction; history preserved |
| EO-02 | `97e7956f…80d34248` | PASS | 403; only `org-a` active; one decision audit |
| EO-03 | `6831b498…c205a32e` | PASS | two attempts waiting concurrently, then 201 and 403; one active membership; two audits |
| EO-04 | `30762b59…acdb5cf4` | PASS | 404; audit `NO_ACTIVE_MEMBERSHIP` |
| EO-05 | `85682f2b…fcd1409a` | PASS | 404, nothing disclosed; audit `NOT_FOUND` |
| EO-06 | `30b10282…8e60bb89` | PASS | 403 `ROLE_NOT_REVIEWER` despite the Admin Grant |
| EO-07 | `64e50902…14b3ac77` | PASS | 403 `ROLE_NOT_REVIEWER` after the late change |
| EO-08 | `9a996eb9…42f33ddd` | PASS | 403 `MAKER_CHECKER` |
| EO-09 | `b53d9946…23b6f848` | PASS | 403 `MAKER_CHECKER` for a second account of the same person |
| EO-10 | `b0c78fbe…9f024541` | PASS | 403 `MAKER_UNRESOLVED` |
| EO-11 | `9d104040…6f777fa8` | PASS | 403 `STALE_VERSION` |
| EO-12 | `02138c86…8e71b0d2` | PASS | 403 `NO_REVIEW_RIGHT` |
| EO-13 | `ee438445…3cec32f7` | PASS | 403 `HELD` |
| EO-14 | `d3504b70…64f2217d` | PASS | audit insert failed after the review was staged; 503; no trace |
| EO-15 | `97c95600…8dbe1bc5` | PASS | commit aborted after both writes were staged; 503; no trace |

Every blocked review also showed no new review, state change or success audit. Full digests are in [WP-M1-01](../../../experiments/framework-spike/WP-M1-01.md) and are verified on every run.

**P0 negatives:** the same 19 names and assertions as WP-M1-02, with `401` and `422` where D7 allows.

**FastAPI checks (15):** sign-in rotation; only digests stored; expiry; unknown, tampered or header-borne tokens; another session's CSRF token; wrong credentials; validation errors echo nothing; database errors log no submitted value; no token or password in responses or logs; accepted and refused body values; docs disabled; untrusted host; only the telemetry API installed; telemetry off despite environment settings; egress guard.

### Mutation proofs

Each runs on a throwaway copy; the unmutated copy first passes the targeted tests. All were detected by assertion failure.

| Protection removed | Test that failed | Also in WP-M1-02 |
| --- | --- | --- |
| M1 maker-checker comparison | EO-08, EO-09 (review committed) | yes |
| M2 actor row lock | open-decision test: membership, role and right changed | yes |
| M3 review and audit atomicity | EO-14 (review persisted) | yes |
| M4 one-active-membership unique index | database refusal test | yes |
| M5 effect-time membership check | EO-04 | yes |
| M6 tenant filter | EO-05 | yes |
| M7 document row lock | open-decision test: hold and provenance changed | yes |
| M8 CSRF check | CSRF P0 and cross-session CSRF test | additional |
| M9 session expiry check | expired-session test | additional |

**Not mutation-proven:** role, right, hold, version and revision checks individually; immutability triggers; session rotation; digest-only storage; error sanitizing and parameter hiding; body validators; trusted host; docs, telemetry and egress settings.

## Run history, failures and fixes

| Head | Run | Result |
| --- | --- | --- |
| `2d349a1` | [46329497858](https://github.com/globiqq/globiq-platform/actions/runs/46329497858) | 47 PASS, 9 mutations detected |
| `a719136` | [46329965143](https://github.com/globiqq/globiq-platform/actions/runs/46329965143) | **FAILED**: 46 PASS, 2 FAIL |
| `514eab7` | [46330622456](https://github.com/globiqq/globiq-platform/actions/runs/46330622456) | 48 PASS, 9 mutations detected |
| `90e973e` | [46331475789](https://github.com/globiqq/globiq-platform/actions/runs/46331475789) | 49 PASS, 9 mutations detected |

**Two defects in the candidate that the first green run did not show:**

1. A database error logged SQL parameters, which can hold submitted values and token digests. Parameters are now hidden and tested (`a719136`). SQLAlchemy's behaviour with and without the setting was also confirmed locally on an in-memory database.
2. **Accept and refuse behaviour differed from Django, outside D7.** FastAPI refused numbers sent as text (and text as numbers) and an activation with no body; it accepted NUL characters and `+json` media types; it did not trim the username. A local in-process comparison of both candidates' real request handlers, with identity and services stubbed, found this. After the fix (`90e973e`) 122 bodies gave **no difference in accept or refuse, or in values passed to the service**; refusals differ only as `422` against `400`. Further edge cases found while widening that comparison (surrogates, odd number and whitespace forms, long numeric text) are fixed in the same commit. The comparison script is not in the repository or CI; one FastAPI test covers a subset.

The run on `a719136` failed because of two errors in the new tests (the log was read before the traceback was written; a sample body began with a UTF-16 byte-order mark). `514eab7` fixed them without loosening an assertion. Before the Draft PR, no database test could run locally.

## Differences for WP-M1-04

| Aspect | Django/DRF | FastAPI |
| --- | --- | --- |
| Unauthenticated; invalid body | 403; 400 | 401; 422 (D7) |
| Input rules | serializer defaults | explicit validators and a media-type rule written to match |
| Refused body | names unknown fields | error types and known field names only |
| Sessions, CSRF, passwords | built in | handwritten: server-side rows, HMAC CSRF token, `scrypt`; a database row before sign-in |
| Persistence | ORM; one generated and one handwritten migration | SQLAlchemy; both migrations handwritten, checked against the models |
| Transactions | `atomic` block | explicit session transaction and explicit flush order |
| Server in tests | threaded live server in process | Uvicorn in its own process |

### Size, measured the same way

From `measure.py` on `90e973e`; code lines exclude blank and comment-only lines. No ranking is implied.

| Measure | Django/DRF | FastAPI |
| --- | --- | --- |
| Application code lines | 380 | 586 |
| Migration code lines | 229 (163 generated) | 133 |
| Test and support code lines | 553 (34 tests) | 839 (49 tests) |
| Runner and mutation tooling | 375 | 416 |
| Packages installed on Linux | 7 | 20 |
| CI job duration, one run each | 131 s (7 mutations) | 94 s (9 mutations) |

**Handwritten security code.** FastAPI: password hashing, session issue, rotation and expiry, CSRF derivation and check, authentication dependencies, cookie flags, error sanitizing, input and media-type rules, telemetry disabling, egress guard (`security.py` 50, `api.py` 170, `serve.py` 35 code lines). Django: strict serializer base, CSRF on sign-in, hidden-reason mapping and settings (`api.py` 76 code lines); the rest comes from the framework.

**Comparison bias.** The same agent built both, FastAPI second. The decision order, reason codes, row-lock design, triggers and the oracle and P0 tests follow the Django candidate closely, and FastAPI benefited from its lessons (for example the document-lock proof). The two are therefore not independent designs. The oracles were drafted with Codex.

## Limitations and residual risks

- A candidate experiment: no product test and no product FLV-7 requirement is satisfied or waived (L-033, D4).
- Tests connect as the database **superuser**: no application role or row-level security; a privileged account could disable triggers; `TRUNCATE` is not blocked.
- **Handwritten session, CSRF and password code with no independent review.** No rate limiting, lockout or logout; no cleanup of expired or pre-sign-in sessions, which anyone can create; the cookie is not `Secure` (loopback HTTP only). Fictional identities only.
- Session validity is checked when the request starts, not again inside the decision transaction (as in the Django candidate).
- Denial audits are **best effort**. EO-14 and EO-15 leave no diagnostic audit.
- Viewing needs active membership and an operational role; there is no separate read right and reads are not audited. Members receive specific denial reasons.
- A database error outside a decision (for example while reading) returns an unhandled `500`; database error messages themselves could still name a value.
- Input parity is shown for the compared bodies only, not proven in general; URL path inputs were not compared.
- Read committed with explicit row locks; deadlock behaviour is not tested.
- No load, performance, deployment, backup or recovery evidence.

## Founder verification and acceptance

- [PR #30 comment 7266086593](https://github.com/globiqq/globiq-platform/pull/30#issuecomment-7266086593), 2026-11-30 01:22:47 UTC, verifies head `6d763769281f32819686804f552ba9b5058ff663`: D3 evidence review, D4 acceptance of nine residual risks for this isolated candidate only, decision `FOUNDER_VERIFIED`. Not independent QA or code review.
- Final reviewed head `6d76376` (candidate code identical to `90e973e`; the later commit added this record). CI, all success: [46332477461](https://github.com/globiqq/globiq-platform/actions/runs/46332477461) (FastAPI: 49 PASS, 9/9 mutations, final rerun 49 PASS), [46332477475](https://github.com/globiqq/globiq-platform/actions/runs/46332477475) (Django: 34 PASS, 7/7), [46332477400](https://github.com/globiqq/globiq-platform/actions/runs/46332477400) (`backend-harness`, `test-db-lifecycle`), [46332477411](https://github.com/globiqq/globiq-platform/actions/runs/46332477411) (docs integrity).
- Acceptance and the exact accepted risks are recorded in L-034. They stay open concerns for production architecture, security validation and framework selection. The comparison bias stated above also stands.
- The commit recording L-034 changes only the ledger and this record. Its CI result is reported on PR #30.

## Pending

1. Green CI on the final acceptance commit.
2. Human merge. WP-M1-04 and framework selection are not authorized.

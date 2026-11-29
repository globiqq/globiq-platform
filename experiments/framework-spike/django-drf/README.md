# Django/DRF reference slice (WP-M1-02)

An **isolated experiment**, one of two framework candidates. It is not Globiq product code and does not select a framework (`S10-ADR-02` stays deferred). Authorized by ledger event L-031.

**Question:** can Django/DRF meet the frozen [WP-M1-01 oracles](../WP-M1-01.md) with real persistence, effect-time authorization, exact-version review, maker-checker independence and atomic audit?

## Layout

| Path | Content |
| --- | --- |
| [`reference/services.py`](reference/services.py) | The three operations and every authorization check |
| [`reference/models.py`](reference/models.py), [`migrations`](reference/migrations/0002_guards.py) | Spike schema; triggers for immutable history and anchor locks |
| [`reference/api.py`](reference/api.py) | DRF views, session identity, CSRF, strict request fields |
| [`tests/`](tests/test_oracles.py) | EO-01 to EO-15 and [supplementary P0 negatives](tests/test_p0.py), over HTTP against PostgreSQL |
| [`run.py`](run.py), [`mutations.py`](mutations.py) | Migration apply/rollback check, tests, report; proofs that the tests can fail |
| [`../shared/eo_fixtures.py`](../shared/eo_fixtures.py) | Reads the frozen inputs and verifies all 15 digests and outcome rows |

## Run

```sh
python -m venv .devenv/venv-django
.devenv/venv-django/bin/pip install --require-hashes --no-deps --only-binary :all: -r experiments/framework-spike/django-drf/requirements.lock
.devenv/venv-django/bin/python experiments/framework-spike/django-drf/run.py
```

On Windows use `.devenv/venv-django/Scripts/python.exe`.

The authoritative run is the `django-reference` CI job. **Locally the runner reports `BLOCKED_ENV` (exit 2) and contacts nothing**, because only the disposable CI database is authorized. Exit codes: `0` pass, `1` failed, `2` blocked, which is never a pass.

## Concurrency design

A decision locks the actor's account row, then the document row, re-reads every fact and writes the review and audit in one transaction (read committed). Database triggers make every writer of membership, role, review right, version, hold or provenance facts take the same anchor lock.

## Limits

- Results are `EXECUTED_REFERENCE_ONLY`. They satisfy no product test or product FLV-7 requirement; the 103 product tests stay `NOT_RUN`.
- Identity is a Django session for fictional users. Real authentication and human identity are WP-M2-02.
- The tests connect as the database superuser, so triggers and constraints are not protected against a privileged account; there is no separate application role or row-level security. `TRUNCATE` is not blocked.
- Admin Grant and read rights are minimal: viewing needs active membership and an operational role; there is no separate read right.
- No performance, load, deployment or recovery evidence.

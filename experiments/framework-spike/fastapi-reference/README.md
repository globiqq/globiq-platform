# FastAPI reference slice (WP-M1-03)

An **isolated experiment**, one of two framework candidates. It is not Globiq product code and does not select a framework (`S10-ADR-02` stays deferred). Authorized by ledger event L-033.

**Question:** can FastAPI meet the frozen [WP-M1-01 oracles](../WP-M1-01.md) with real persistence, effect-time authorization, exact-version review, maker-checker independence and atomic audit?

## Layout

| Path | Content |
| --- | --- |
| [`reference_app/services.py`](reference_app/services.py) | The three operations, their transactions and every authorization check |
| [`reference_app/security.py`](reference_app/security.py), [`api.py`](reference_app/api.py) | Handwritten passwords, sessions and CSRF; routes, strict request models, sanitized errors |
| [`reference_app/models.py`](reference_app/models.py), [`migrations`](migrations/versions/0002_guards.py) | SQLAlchemy spike schema; Alembic migrations with triggers for immutable history and anchor locks |
| [`tests/`](tests/test_oracles.py) | EO-01 to EO-15, [P0 negatives](tests/test_p0.py) and [FastAPI checks](tests/test_fastapi.py), over HTTP against PostgreSQL |
| [`run.py`](run.py), [`mutations.py`](mutations.py), [`measure.py`](measure.py) | Migration check, tests and report; proofs that the tests can fail; sizes of both candidates |
| [`../shared/eo_fixtures.py`](../shared/eo_fixtures.py) | Reads the frozen inputs and verifies all 15 digests and outcome rows (unchanged) |

## Run

```sh
python -m venv .devenv/venv-fastapi
.devenv/venv-fastapi/bin/pip install --require-hashes --no-deps --only-binary :all: -r experiments/framework-spike/fastapi-reference/requirements.lock
.devenv/venv-fastapi/bin/python experiments/framework-spike/fastapi-reference/run.py
```

On Windows use `.devenv/venv-fastapi/Scripts/python.exe`.

The authoritative run is the `fastapi-reference` CI job. **Locally the runner reports `BLOCKED_ENV` (exit 2) and contacts nothing**, because only the disposable CI database is authorized. Exit codes: `0` pass, `1` failed, `2` blocked, which is never a pass.

## Design

- A decision locks the actor's account row, then the document row, re-reads every fact and writes the review and audit in one explicit transaction (read committed, synchronous SQLAlchemy). Database triggers make every writer of membership, role, review right, version, hold or provenance facts take the same anchor lock.
- The session is a server-side row keyed by the SHA-256 of a random cookie token, rotated at sign-in and expiring after one hour by the database clock. The CSRF token is an HMAC bound to that session.
- FastAPI's built-in telemetry is switched off in code. Only `opentelemetry-api` is installed (FastAPI requires it); there is no SDK or exporter.
- Unauthenticated requests get `401` and invalid bodies `422`; the Django candidate returns `403` and `400` (L-033 D7).
- Request bodies are accepted and refused as in the Django candidate. Neither Pydantic's strict nor its lax mode matched, so [`api.py`](reference_app/api.py) holds explicit validators for types, whitespace, NUL and media type.

## Limits

- Results are `EXECUTED_REFERENCE_ONLY`. They satisfy no product test or product FLV-7 requirement; the 103 product tests stay `NOT_RUN`.
- The session, CSRF and password code is handwritten and unreviewed. No rate limiting, logout, lockout, session cleanup or `Secure` cookie (loopback HTTP only). Identities are fictional; real authentication is WP-M2-02.
- The tests connect as the database superuser: no application role or row-level security; `TRUNCATE` is not blocked.
- No separate read right; reads are not audited.
- No performance, load, deployment or recovery evidence.

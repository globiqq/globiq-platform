# Local and CI Backend environment (WP-M0-05)

This is a reproducible, framework-agnostic environment for Backend work before any application exists. Everything runs on synthetic configuration and fictional data. No real credentials, customer data or external services are used.

One standard-library entry point drives it: [`scripts/dev/devenv.py`](../../scripts/dev/devenv.py).

| Command | What it does |
| --- | --- |
| `python3 scripts/dev/devenv.py bootstrap` | Checks the Python version and `git`, and validates the synthetic config.<br>Creates `.venv` and installs the hash-pinned harness lock.<br>Records the exact versions in `.devenv/environment.json`. |
| `python3 scripts/dev/devenv.py smoke [--with-db]` | Runs the config check, the six docs-integrity checks and the Backend harness, and prints one status table. `--with-db` adds the test-database lifecycle. |
| `python3 scripts/dev/devenv.py testdb lifecycle` | Disposable PostgreSQL lifecycle: ready → create `globiq_test_<run-id>` → smoke → drop → verify dropped. `up`, `smoke` and `down` also run on their own. |
| `python3 scripts/dev/devenv.py teardown [--yes]` | Removes local state only: `.venv/`, `.devenv/` and `__pycache__/` under `tests/` and `scripts/`. It is a **dry run** unless `--yes` is given. |
| `python3 scripts/dev/devenv.py check-config` | Validates the synthetic configuration. |

On Windows, use `python` or `py`; the commands are otherwise the same.

**Exit codes:**
- `0`: passed.
- `1`: `FAILED`, or an unsafe input was refused.
- `2`: `BLOCKED_ENV`, meaning a tool or server is missing. **This is never a pass.**

## Pinned and recorded tools

| Tool | Pin | Where |
| --- | --- | --- |
| Python | **3.12–3.13** (bootstrap fails outside this range); the exact version is recorded | CI uses the runner's Python, 3.12.x on `ubuntu-24.04` |
| Harness dependencies | Exact versions and wheel SHA-256 values in [`tests/harness/requirements.lock`](../../tests/harness/requirements.lock), installed with `--require-hashes --no-deps --only-binary :all:` | `.venv` locally; a throwaway venv in CI |
| PostgreSQL (CI only) | `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f` (official image, multi-architecture index) | The `test-db-lifecycle` job service |
| `psql` / `pg_isready` | Not pinned; the version is recorded | The runner's preinstalled PostgreSQL client |
| pip, git | Not pinned; the versions are recorded in `.devenv/environment.json` | Local and CI |

The PostgreSQL major version is a **test-environment choice**. It does not decide `S10-ADR-03`.

## Synthetic configuration

[`synthetic.env.example`](synthetic.env.example) holds safety flags only:

| Key | Value |
| --- | --- |
| `GLOBIQ_ENV` | `local-synthetic` (CI: `ci-synthetic`) |
| `GLOBIQ_DATA_MODE` | `SYNTHETIC_ONLY` |
| `GLOBIQ_EXTERNAL_EGRESS` | `DISABLED` |
| `GLOBIQ_DEFAULT_TENANT_ACCESS` | `DENY` |
| Test DB host, port, user, prefix | `127.0.0.1`, `5432`, `postgres`, `globiq_test_` |

`GLOBIQ_*` environment variables override the file, and are validated with it. The validator refuses:
- unknown, duplicate or missing keys;
- any key that looks like a secret (`PASS`, `SECRET`, `TOKEN`, `KEY`, `AUTH`, `DSN`, `URL`);
- values that look like credentials, or URLs with userinfo;
- production or real-data markers;
- a non-local DB host, or a port below 1024;
- any other egress, tenant-access or data-mode value.

**A real `.env` is never read.** The tool refuses `.env` and `.env.*` paths, and Git ignores them.

## Test database lifecycle

| Where | Behaviour |
| --- | --- |
| **CI**, job `test-db-lifecycle` | A job-local `postgres` service runs on the runner's loopback, with `trust` auth (no password exists). Each run creates `globiq_test_<run id>_<attempt>`, then checks the server version, that there are no user tables, and a synthetic temp-table round trip. It then drops the database and verifies it is gone. If a step fails after the create, the database is still dropped. |
| **Local** | **`BLOCKED_ENV`** until a PostgreSQL client and server are available on `127.0.0.1:5432`. No Docker is assumed. |

**Guards:**
- Database names must match `globiq_test_[a-z0-9_]{1,40}`, and only those names are dropped.
- The host must be local.
- `PG*` environment variables, including any `PGPASSWORD`, are removed before `psql` runs.

**What this proves.** Only that a disposable database can be created, used and removed reproducibly. It is **not** PostgreSQL behaviour, schema, migration, tenant-isolation or product evidence, which belongs to WP-M2-01. SQLite or mock results are never accepted in its place.

## Teardown safety

`teardown` deletes a path only if it exists inside the repository, is git-ignored, contains no tracked file, and is not a symlink. It reports everything else as `REFUSED`, and never touches tracked work.

## What waits

| Item | When |
| --- | --- |
| Application settings loading, framework, app server and health-endpoint smoke, lint/format/type tools | M1 (framework spike) |
| Schema, migrations, tenant and foreign-key constraints, RLS on real PostgreSQL | WP-M2-01 (the Stage 11 SQL stays design-only) |
| Object storage, broker or worker emulators; docker-compose or devcontainer | Later, when the architecture needs them |
| A secrets manager and real credentials | Never in this repository |
| Restore and recovery drills (`S10-ADR-10`) | Later operations work |
| Local Docker or PostgreSQL install | Optional; the maintainer's choice |
| DevOps (Samar) handoff | Open item |

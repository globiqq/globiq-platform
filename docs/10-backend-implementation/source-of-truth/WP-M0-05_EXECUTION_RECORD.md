# WP-M0-05 — execution record

This record turns the [WP-M0-05 planning packet](../Backend-Implementation-Plan/04_Final_Handoff/task_packets/WP-M0-05.md) into a scoped task, following [`15_EVIDENCE_RECORD_TEMPLATE.md`](../Backend-Implementation-Plan/04_Final_Handoff/15_EVIDENCE_RECORD_TEMPLATE.md). The original packet is unchanged. Authorization, risk decision and image approval: ledger event [L-021](APPROVAL_LEDGER.md).

| Field | Value |
|---|---|
| WP / Task ID | WP-M0-05: Reproducible local and integration environments (`R1-TEST-TOOL`, `P0`; ADR `S10-ADR-10`, unchanged; gates GQ-01 / 02 / 03 / 08 / 11 / 12 / 13) |
| Packet objective | "Document pinned dev tools, isolated synthetic secrets, test database lifecycle, local smoke and tear-down commands." |
| Oracles | **Positive:** "Another developer can bootstrap without external/customer data, with recorded versions."<br>**Negative:** "No production secrets or permissive default tenant access." |
| Sources (pinned, read-only) | The packet:<br>• `07_VERIFICATION_EVIDENCE_AND_RELEASE.md` ("Missing running PostgreSQL… are `BLOCKED_ENV`; do not mark product tests PASS via SQLite/mock");<br>• `06_PERMISSIONS_SANDBOX_AND_SUPPLY_CHAIN.md` (egress denied by default; pinned dependencies);<br>• `S10-ADR-03` (PostgreSQL candidate) and `S10-ADR-10`.<br>The WP-M2-01 packet, which owns the real PostgreSQL migration proof. |
| Decisions (L-021) | 1. A disposable PostgreSQL in CI only, with no schema or migrations. Locally the DB steps are `BLOCKED_ENV`.<br>2. Python 3.12–3.13 supported, with exact versions recorded.<br>3. A synthetic configuration of safety flags only, validated.<br>4. Owner verification. Samar / DevOps is not involved; the DevOps handoff is an open item. |
| Base commit | `main` at `7962db9` (the PR #21 merge) |
| Branch | `chore/wp-m0-05-dev-environment`; local only until the maintainer authorizes a push |
| Allowed paths | • `scripts/dev/devenv.py` (new)<br>• `infra/local/{synthetic.env.example,README.md}` (new), and `infra/README.md` (one row)<br>• `tests/harness/test_environment.py` (new); `tests/harness/{run.py,README.md}` (the suite entry and one row)<br>• `.gitignore` (one line: `.devenv/`)<br>• `.github/workflows/backend-harness.yml` (one added job)<br>• `.github/{README.md,PULL_REQUEST_TEMPLATE.md}`, `CONTRIBUTING.md` and `CLAUDE.md` (CI documentation lines)<br>• `docs/10-backend-implementation/source-of-truth/{APPROVAL_LEDGER.md,WP-M0-05_EXECUTION_RECORD.md,README.md}` |
| Owner / reviewer | Mohamed Ayman (Founder / Backend Lead, sole maintainer). Agent: Claude Code. Review path: **explicit owner verification**. Independent review (GQ-12): **NOT_PERFORMED**. |
| Runtime | Python 3.12–3.13, with standard-library tooling. The existing hash-pinned harness lock is used, with no new Python dependency and no new action. CI database: `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`, used through the runner's preinstalled `psql` and `pg_isready`. |
| Fixtures and data | None beyond one synthetic smoke row in a temporary table of a disposable database. No customer or provider data. |
| Product tests | **NOT_RUN** |
| Task acceptance | **PENDING** |

## What was built

- **[`scripts/dev/devenv.py`](../../../scripts/dev/devenv.py)**, standard library only, with these commands:
  - `bootstrap`: Python 3.12–3.13 and `git` checks, config validation, `.venv` with the hash-pinned harness lock, and `.devenv/environment.json`;
  - `smoke [--with-db]`;
  - `testdb {lifecycle,up,smoke,down}`;
  - `teardown [--yes]`;
  - `check-config`.
- **[`infra/local/synthetic.env.example`](../../../infra/local/synthetic.env.example)**: safety flags only, with no password, token or URL. The [README](../../../infra/local/README.md) covers the pinned tools, the commands, the lifecycle, the guards and what waits.
- **`environment` suite** in the existing harness ([`tests/harness/test_environment.py`](../../../tests/harness/test_environment.py)). It uses the standard library only, fake process runners and throwaway Git repositories; no database is needed.
- **`test-db-lifecycle` job** in `backend-harness.yml`: `postgres:17.11@sha256:ff871389…2cdd3b4f`, `trust` auth on `127.0.0.1:5432`, `GLOBIQ_ENV=ci-synthetic`, and run id `<run_id>_<run_attempt>`.
- **`.gitignore`:** adds `.devenv/`.

## Pinned and recorded versions (local bootstrap, fresh clone, 2026-11-29)

| Item | Value |
| --- | --- |
| Python (bootstrap and venv) | 3.13.2. Supported range 3.12–3.13; CI uses the runner's 3.12.x. |
| pip | 24.3.1 (recorded, not pinned) |
| git | 2.54.0.windows.1 (recorded) |
| Harness dependencies | Exactly as locked: `jsonschema` 4.26.0, `referencing` 0.37.0, `jsonschema-specifications` 2025.9.1, `attrs` 26.1.0, `rpds-py` 2026.9.1 (`typing-extensions` is not needed on 3.13) |
| `requirements.lock` SHA-256 (LF) | `1762206d7c6438474d9d39e9c2795218e0048683dd4ec73f93c5f51c034d1037` |
| Synthetic config SHA-256 | `1f549897dcf0ccd0df4db6d01bb081115eac7672664c4fe70d54dfc43fb8970f` |
| `psql` locally | `UNAVAILABLE`: no PostgreSQL client is installed |
| PostgreSQL image (CI) | `postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`. Resolved 2026-11-29 from the Docker Hub registry; tag last updated 2026-11-06; the multi-architecture index includes linux/amd64. `17.12` (3 days old) was rejected under the two-week rule. |

`environment.json` records the pip version only, with no local install path.

## Verification runs (2026-11-29, Windows 10, local)

| Check | Result |
| --- | --- |
| **Positive oracle: fresh-clone bootstrap** | A fresh clone of the branch, with no `.venv` or `.devenv`: `bootstrap` **exit 0**. The versions above were recorded, and no external, customer or provider data was used. The only network access was the hash-checked PyPI wheel download. |
| `smoke`, twice | Both **exit 0**, with **identical** output: config OK, six docs-integrity checks OK, harness `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`. |
| `testdb lifecycle` | **Exit 2, `BLOCKED_ENV`** (`psql` and `pg_isready` not installed). It is reported as "this is not a pass". |
| `smoke --with-db` | **Exit 2, `BLOCKED_ENV`**: the overall result is not a pass. |
| `teardown` | Dry run: 5 paths listed, nothing deleted. `--yes`: `.venv/`, `.devenv/` and `__pycache__/` removed. `git status` is clean afterwards, so no tracked file was touched. |
| Harness at `d6f60cf` | Self-tests 21 PASS; contract 58 PASS / 1 XFAIL; fixtures 74 PASS; **environment 24 PASS / 1 SKIP**; product NOT_RUN (103). Exit 0. |
| Docs integrity | All six checks and 29 self-tests pass on `8f69310`, `4de4586` and `d6f60cf`. |
| Protected trees | No changes from `7962db9` to `d6f60cf`. |
| Latest `main` | `7962db9`; the branch contains it. |

**The one skip** is `test_neg_symlinks_refused`. It is a `@p1` test, skipped with `BLOCKED_ENV` because this Windows account cannot create symlinks. It runs on Linux CI. Symlink refusal is in the teardown code either way.

**A Windows note from verification.** In the long scratch-clone path, one `git status` listed 17 deep protected files as modified, with "Filename too long". Re-checking with `core.longpaths=true`, and in a second pristine clone, showed **no changes**. It was a path-length artifact of the scratch location, not a change made by teardown.

**Negative proofs.** Each mutation was staged in the scratch clone only, then reset. Every one gave **exit 1**:

| Mutation | Command(s) | Caught by |
| --- | --- | --- |
| Config egress `ENABLED` | `check-config`, harness | "value 'ENABLED' is not allowed"; `test_example_config_is_valid` |
| Config tenant access `ALLOW` | `check-config`, harness | "value 'ALLOW' is not allowed"; `test_example_config_is_valid` |
| `GLOBIQ_TEST_DB_PASSWORD` key added | `check-config` | "secret-like key is not allowed" |
| `GLOBIQ_TEST_DB_HOST=db.example.com` (env override) | `testdb lifecycle` | refused before any tool runs |
| `GLOBIQ_ENV=production` (env override) | `smoke` | "production or real-data marker is not allowed"; smoke FAILED |
| Test-DB prefix `app_` | `testdb down` | "value 'app_' is not allowed" |
| A tracked file inside ignored `.devenv/` | `teardown --yes` | `REFUSED .devenv (contains tracked files)`; the file was kept |
| Code: tenant check loosened to `DENY\|ALLOW` | harness | P0 `test_neg_permissive_tenant_access_rejected` |
| Code: `PG*` env no longer stripped | harness | P0 `test_neg_no_password_reaches_psql` |
| Code: no drop after a failed step | harness | P0 `test_neg_failure_after_create_still_drops_database` |
| Code: missing `psql` treated as a pass | harness | P0 `test_neg_missing_client_is_blocked_env_not_pass` |

**A defect found and fixed before push.** The first version of `test_neg_no_password_reaches_psql` used `assertNotIn` on the environment dictionary. On failure, that would have printed every environment variable into the log. The check is now boolean only, and the mutation was re-proved: "PGPASSWORD reached the psql environment", with nothing else printed.

## GitHub CI

*Superseded: see [Closeout](#closeout--2026-11-29) for the verified runs.* At the time of `4fcfffd`: **NOT_RUN.** The branch is local only, and no push is authorized yet. The `test-db-lifecycle` job has never run, so none of these is verified yet:
- the service start;
- the `127.0.0.1:5432` port binding;
- the health check;
- the runner's `psql` and `pg_isready`;
- the real create, smoke and drop.

If the service or client is missing, the job fails as `BLOCKED_ENV`, never as a pass.

## What waits

| Item | Status |
| --- | --- |
| Application settings loading, framework, app server and health-endpoint smoke, lint/format/type tools | **M1** |
| Schema, migrations, tenant and FK constraints, RLS, concurrency on real PostgreSQL | **WP-M2-01** (the Stage 11 SQL stays design-only) |
| Local PostgreSQL or Docker | Not installed. The local DB lifecycle stays `BLOCKED_ENV`; installing is optional. |
| Object storage, broker or worker emulators; docker-compose or devcontainer | Later, if the architecture needs them |
| A secrets manager and real credentials | Never in this repository |
| Restore and recovery drills (`S10-ADR-10`) | Later operations work |
| DevOps (Samar) handoff | Open item |

## Status

As of `4fcfffd`. For the final state, see Closeout.

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Test-database lifecycle | Locally **BLOCKED_ENV**; CI **NOT_RUN** until the push |
| Owner verification (L-021 review path) | **PENDING**, on the PR once pushed |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **PENDING** |
| `S10-ADR-03`, `S10-ADR-10`, Plan v1.0 acceptance | Unchanged: `RECOMMENDED_UNVALIDATED`, `RECOMMENDED_UNVALIDATED`, **PENDING** |

## Closeout — 2026-11-29

**PR.** [Draft PR #22](https://github.com/globiqq/globiq-platform/pull/22), from `chore/wp-m0-05-dev-environment` into `main`. It was pushed with the four commits above unchanged. `main` was `7962db9`, which the branch already contained, so no merge or rebase was needed.

**GitHub CI on head `4fcfffd`** (`pull_request` event):

| Job | Run | Result |
| --- | --- | --- |
| `test-db-lifecycle` | [46206462379](https://github.com/globiqq/globiq-platform/actions/runs/46206462379) | **success** |
| `backend-harness` | 46206462379 (same run) | **success**. Python 3.12.3 on `ubuntu-24.04`. Self-tests 21 PASS; contract 58 PASS / 1 XFAIL; fixtures 74 PASS; **environment 25 PASS, 0 SKIP**; product NOT_RUN (103 `DESIGNED_NOT_RUN`). Overall `REFERENCE_CHECKS_PASSED; PRODUCT_NOT_RUN`, exit 0. |
| `docs-integrity` | [46206462436](https://github.com/globiqq/globiq-platform/actions/runs/46206462436) | **success**. Every check passed; `main-guard` was skipped, as designed for PRs. |

**`test-db-lifecycle` details (job log):**
- **Image:** `docker pull postgres:17.11@sha256:ff87138949ad9a46f32ff23bd6852b52ce024a13dffe9b4087be98292cdd3b4f`, and the pulled digest matched.
- **Port:** published on the runner as `5432/tcp -> 127.0.0.1:5432` only.
- **Tools:** Python 3.12.3; client `psql` / `pg_isready` 16.16 (the runner's, recorded but not pinned); server `17.11 (Debian 17.11-1.pgdg13+2)`.
- **Database `globiq_test_46206462379_1`:**
  - `ready` (accepting connections) PASS;
  - `create` PASS;
  - `server version` 17.11 PASS;
  - `no user tables` 0 PASS;
  - `synthetic round trip` `synthetic-smoke` PASS;
  - `drop` PASS;
  - `verify dropped` 0 PASS.
- **Result:** `TEST_DB_LIFECYCLE_PASSED (disposable, no schema; not product or PostgreSQL evidence)`, exit 0.
- **Isolation as observed:**
  - Inside the job, the container listens on all interfaces of the job-private Docker network. No other container ran in the job, and the network is discarded with it.
  - The image logs its standard warning against `POSTGRES_HOST_AUTH_METHOD=trust`. Trust auth is the approved, password-less setting for this disposable job only (L-021).
  - The only data written was one synthetic row in a temporary table.

**Linux environment suite.** `test_neg_symlinks_refused`, skipped on Windows with `BLOCKED_ENV`, **ran and passed** on Linux (`"result": "PASS"` in the JSON report). In that CI run, no harness test was skipped, failed, errored or `BLOCKED_ENV`.

**Owner verification and acceptance.** [PR #22 comment 7248225610](https://github.com/globiqq/globiq-platform/pull/22#issuecomment-7248225610) (2026-11-29 00:36:07 UTC) is the owner verification required by the L-021 review path. Acceptance is recorded as [L-022](APPROVAL_LEDGER.md): **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)**, subject to successful CI on the closeout commit.

**Limitations accepted by the owner, and kept:**
- local PostgreSQL stays **`BLOCKED_ENV`**;
- PostgreSQL client versions are **recorded, not pinned**;
- `trust` authentication is restricted to the disposable CI test database;
- **product tests stay NOT_RUN**;
- the lifecycle is not PostgreSQL behaviour, schema, tenant-isolation or product evidence (WP-M2-01).

**Records correction.** The [GitHub CI](#github-ci) section and the [Status](#status) table above describe the state at `4fcfffd`, and are kept as historical evidence. This section supersedes them.

**Unchanged by closeout:** `devenv.py`, the configuration, the harness, the workflow and every other implementation file. This commit changes only the ledger and this record.

**Open items carried forward:**
- the DevOps (Samar) handoff;
- an optional local PostgreSQL or Docker install;
- runner client-tool drift (recorded per run).

**Final state:**

| Item | Status |
| --- | --- |
| Product passed / failed / skipped | **NOT_RUN** |
| Test-database lifecycle | CI **PASS** (disposable lifecycle only); locally **BLOCKED_ENV** |
| Owner verification | **COMPLETED** (PR #22 comment 7248225610) |
| Independent review (GQ-12) | **NOT_PERFORMED** |
| Task acceptance | **ACCEPTED_ON_OWNER_VERIFICATION (independent review NOT_PERFORMED)** (L-022) |
| `S10-ADR-03`, `S10-ADR-10`, Plan v1.0 acceptance | Unchanged: `RECOMMENDED_UNVALIDATED`, `RECOMMENDED_UNVALIDATED`, **PENDING** |
| Merge | **Not performed.** A maintainer action by merge commit, after green CI on the closeout commit. |
| WP-M1-01 | **Not started; not authorized** |

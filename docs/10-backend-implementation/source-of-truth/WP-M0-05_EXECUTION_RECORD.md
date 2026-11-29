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

Evidence is added below once it has been produced.

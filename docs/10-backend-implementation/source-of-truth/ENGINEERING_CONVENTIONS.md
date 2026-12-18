# Backend engineering conventions

**What this is.** A description of how the Backend code and tests are written today, so that a new contributor (human or agent) can match the existing style. It records observed practice. **It grants no authority, changes no rule in [CLAUDE.md](../../../CLAUDE.md) or [CONTRIBUTING.md](../../../CONTRIBUTING.md), and states no WP status.** Status comes from the [approval ledger](APPROVAL_LEDGER.md); sources come from the [source-of-truth index](README.md).

**How to read the labels.** Every convention names one or two real files. A line marked **[Unknown]** was not verified. Line numbers are those at the time of writing (`main` at `016e573`) and can drift; re-check before relying on one.

---

## 1. Project facts

- Django 5.2 and DRF 3.18 on PostgreSQL 17, a domain-modular monolith. Framework choice is a **conditional** path recorded in the ledger (L-036), not an accepted ADR.
- A synthetic-only engineering slice: no real data, no provider egress, no production. `DATABASES` is a dummy engine until the environment injects PostgreSQL (`apps/api/src/globiq/config/settings.py`).
- No linter, formatter, type checker or coverage tool is configured for `apps/api`. Do not add one without maintainer review (CLAUDE.md: dependency and config changes).

## 2. Structure and layering

- `apps/api/src/globiq/platform/` holds shared concerns: `identity` (with `membership`), `authorization`, `audit`, `decision_qualification`. `apps/api/src/globiq/capabilities/trade_execution/<module>/` holds one domain module each (`cases`, `documents`, `comparison`, `links`, `findings`, `reviewer_reads`); `capabilities/sourcing/catalog_validation.py` is the offline catalogue validator.
- A module normally has `models.py`, `services.py`, `views.py`, `urls.py` plus focused helpers. Examples: `cases/` (all four files) and `findings/` (`models.py`, `services.py`).
- Capability modules import `platform` with relative imports, e.g. `from ....platform.audit.services import AppliedDecision, Unavailable, locked_receipt, record_applied` (`links/services.py:14`).
- The Stage 11 documents propose a flat `modules/*` layout and mark it a candidate. The code follows the Stage 5 layout above. Keep following the code.
- **All 33 `app_label` declarations are `"identity"`**, and every migration lives in `platform/identity/migrations/` (`cases/models.py`, `comparison/models.py`). A new model follows this pattern unless the Founder decides otherwise.

## 3. Views and validation

- One `APIView` subclass per module, wrapped in `never_cache`, with a module-level `handle_exception` that maps domain exceptions to a status. Examples: `cases/views.py:16-29`, `reviewer_reads/views.py:30-40`.
- Validation is strict and hand-written: exact key sets, bounded values, no unlisted query parameters. Examples: `reviewer_reads/views.py` (`no_query`, and the exact `LINK_QUERY` set with one 36-character UUID per key), `membership/views.py:11-16` (a `Strict` serializer that rejects unknown keys), `identity/views.py:16-23` (login accepts exactly username and password).
- Routes are added only for a WP with a Founder GO. The HTTP surface today is `/auth/`, `/membership/` and `/api/v1/` (`config/urls.py`). There is no HTTP route for compare, review, link, finding creation, recheck, extraction or catalogue.

## 4. Errors

- Domain exceptions bubble to the view. Observed mapping: denial becomes **404** with a fixed body that does not reveal why; an intent conflict becomes **409**; an unavailable dependency or database error becomes **503**; invalid input becomes **400**. Examples: `reviewer_reads/views.py:38-43`, `membership/views.py` (`handle_exception`: 404, 409, 503).
- The body today is `{"detail": "<fixed message>"}` with no code and no request id. The documented candidate body `{"error":{"code","message","request_id"}}` is **not implemented**; see the proposed decision note N-1 (error envelope; PROPOSED, in its own docs PR). Do not invent a second style in a new route.

## 5. Database access, locks and transactions

- Every command runs inside one `transaction.atomic(durable=True)` and first requires PostgreSQL and a top-level transaction: `connection.vendor != "postgresql" or connection.in_atomic_block or not connection.get_autocommit()` raises `Unavailable` (`links/services.py:187-188`, `findings/services.py:28-29`; the vendor check appears 23 times in `apps/api/src`).
- **Lock order is user, then organization, then resource.** `users_locked` and `locked_org` are defined in `platform/identity/membership/services.py:36,58` and used in that order in `links/services.py:146-147`, `documents/review.py:84-85`, `documents/scope_review.py:215-216`, and (for the worker) `documents/extraction_jobs.py:111-121`. No inversion was found in the files read. Files only checked by search, not read, are **[Unknown]**.
- A per-resource advisory lock serializes a sequence: `pg_advisory_xact_lock(hashtextextended(...))` in `comparison/services.py:957` and `findings/services.py:100-102`.
- Invariants live in the database as `CheckConstraint`, composite `UniqueConstraint(organization, id)` keys and `RunSQL` triggers for append-only history. Example: `cases/models.py`; triggers in `0008_document_extraction.py`, `0010_evidence_read_authority.py`, `0011_extraction_jobs.py`, `0013_scope_review.py`, `0015_comparison_run.py`.

## 6. Re-qualification of authority (where `actor_now` is and is not used)

The rule is: authority is qualified before the effect and **again after any wait** (lock, advisory lock, receipt lookup). The mechanism differs by module.

- `actor_now(request, expected)` is defined at `platform/identity/membership/services.py:48` (it re-resolves the session and raises `Denied` if the actor changed). It is **used in 8 files**: `cases/services.py`, `documents/{evidence_read,extraction,provenance,services,source_read}.py`, `platform/decision_qualification/services.py`, and `membership/services.py` itself.
- It is **not used** in `links/`, `findings/`, `comparison/`, `documents/review.py`, `documents/scope_review.py`, `documents/storage_lifecycle.py` or `documents/extraction_jobs.py`.
  - `links/services.py` re-qualifies by calling `_qualified(...)` again (`:207`, `:225`).
  - `findings/services.py` calls `_qualify(...)` before the intent (`:91`), after the advisory lock (`:103`) and after the effect (`:123`).
  - `comparison/services.py` and `comparison/recheck.py` use a local `requalify()` closure (`comparison/services.py:894`; `comparison/recheck.py:239,254`).
  - `review.py`, `scope_review.py`, `storage_lifecycle.py`: the mechanism was **not read** **[Unknown]**. `extraction_jobs.py` has a `_qualify(worker, job, version, attempt)` (`:134`).
- **One known asymmetry (not fixed):** the legacy S1 comparison path skips the post-wait re-qualification (`comparison/services.py:961`, `if rights:` followed by `requalify()`). **DEV-1 is a finding recorded only in a local audit addendum (not in the repository); no Work Package exists for it and the Founder has not decided whether to fix or document it.** Do not copy that line as a pattern. **PROPOSED rule (not an existing rule; needs the Founder's decision):** no HTTP route may expose this path until it is fixed.
- Authority modules are `platform/authorization/<thing>_authority.py` (signed-grant resolvers with a `PURPOSE` constant, e.g. `finding_authority.py:11`). `def enabled()` exists in 6 of the 14 `*_authority.py` files only (`case`, `document`, `document_read`, `evidence`, `extraction_worker`, `provenance`).
- `UNKNOWN` is never `ALLOW`. Examples: `platform/authorization/services.py:37-44,70,76,91,104` (returns `Decision.UNKNOWN` for naive times, unqualified rights, unavailable dependencies); `links/services.py:127` requires exactly `VERIFIED_NO_HOLD`. Every caller of `Decision` was **not** traced **[Unknown]**.
- Tenant and role come from the server only: the organization is taken from the session user's membership (`links/services.py:137`) and every lookup filters by it (`links/services.py:165-170`). Views accept identifiers from the path or query, never an organization.

## 7. Idempotency and audit

- Every write command builds an `Intent.bind(key=..., actor_id=..., organization_id=..., operation=..., ...)` (`platform/audit/intents.py:76`), takes the receipt with `locked_receipt(intent)` (`platform/audit/services.py:55`), and records the audit decision and intent receipt together with `record_applied(...)` (`:74`) **inside the same transaction as the state change** (`findings/services.py:90-122`, `links/services.py:206-247`).
- A replay re-qualifies authority and returns without a second effect; `reconcile_only=True` reconciles and never creates (`findings/services.py:106-112`).
- The HTTP `Idempotency-Key` header is read in the views and passed as the intent key (`cases/views.py:40`, `documents/views.py:37`). Its format validation lives in `Intent.bind` and was **not read** **[Unknown]**.

## 8. Migrations

- Sequential `00NN_<topic>.py` in `platform/identity/migrations/` (0001 to 0016).
- **Reverse guards exist.** Every migration 0003 to 0016 ends with `RunPython(noop, guard)`, where the guard (`refuse_populated_reversal`, or `protect_history` in 0014 to 0016) locks the tables and **raises `RuntimeError` if any row exists** (`0004_trade_case.py:6-12,64`; `0014_version_scope_link.py:7-12,66`; `0016_finding.py:9-14`).
- `RunSQL` appears in 0004 to 0015 (13 operations); only `0014` gives a `reverse_sql` for one of its two (`RunSQL.noop`). In Django a `RunSQL` without `reverse_sql` is irreversible, so on an **empty** database a reversal past those migrations is expected to fail with an `IrreversibleError` after the guard passes. This is **[Inferred]** from Django behaviour; it was not run here.
- No document states a policy for `RunSQL` reversibility. See the proposed decision note N-2 (migration reversibility; PROPOSED, in its own docs PR). Until decided, add a populated-reversal guard to every new migration, as the existing ones do.

## 9. Tests

- One folder per WP: `tests/integration/postgres/wp_<id>/` with `run.py` and one or more `*_cases.py` (unittest style). 26 folders contain a `run.py`; `wp_m2_01` has none (its runner is `infra/postgresql/wp_m2_01.py`).
- **Exit codes** (`wp_m4_06/run.py:3-4`): 0 every mandatory case passed and every mutant was killed; 1 a case or mutant check failed or cleanup failed; **2 `BLOCKED_ENV`, never a pass**.
- **The product suites run only in hosted CI.** `infra/postgresql/wp_m2_01.py:37-46` (`verify_environment`) refuses to run unless the runner is Linux, `GITHUB_ACTIONS=true`, `RUNNER_ENVIRONMENT=github-hosted`, `GLOBIQ_ENV=ci-synthetic`, the run id matches `<GITHUB_RUN_ID>_<GITHUB_RUN_ATTEMPT>` and no `PG*`/`DATABASE_URL` variable is inherited. It then starts a pinned Docker PostgreSQL image. **Do not bypass this gate.** On a local machine every product runner exits 2.
- **Which suites contain mutation code.** By search for the words `mutant` or `mutation` in the suite's Python files (this shows the code mentions mutants; it does **not** show a mutant ran or was killed, which only a CI result can show):
  - Present in 12 suites: `wp_m2_02`, `wp_m2_05`, `wp_m3_03`, `wp_m3_07`, `wp_m4_01`, `wp_m4_02`, `wp_m4_03`, `wp_m4_06`, `wp_m5_01`, `wp_m5_02`, `wp_m5_06`, `wp_s09_03`.
  - **Absent in 15**: `wp_m2_01`, `wp_m2_03`, `wp_m2_04`, `wp_m2_06`, `wp_m3_01`, `wp_m3_02`, `wp_m3_04`, `wp_m3_05`, `wp_m3_06`, `wp_m3_08`, `wp_m3_09`, `wp_m3_10`, `wp_m3_11`, `wp_m3_12`, `wp_m5_04`.
  - Style, where present: a `MUTANTS` tuple of `(name, source-text patch, test name)` applied in memory (`wp_m4_06/run.py:73-105`). Patches match exact source text, so reformatting a patched line breaks its mutant.
- Reference harness conventions (`tests/harness/README.md:47-49`): name negatives `test_neg_<oracle>` and tag `@p0`/`@p1`; a `@p0` test is not skipped or marked XFAIL without a `@waived("L-NNN")` that names an existing ledger waiver.
- A new WP adds a CI job to `.github/workflows/backend-harness.yml` (33 job keys under `jobs:` on `origin/main` `016e573`, counted 2026-12-18) and an evidence file under `evidence/product-runtime/` (e.g. `wp-m4-06.md`).
- Frontend and AI tests are outside this document.

## 10. Config and logging

- Environment variables carry a `GLOBIQ_` prefix; names only are documented, never values. `GLOBIQ_ENV=ci-synthetic` turns on `SYNTHETIC_ORG_BOOTSTRAP` (`config/settings.py:43`). Never read or create a real `.env` (CLAUDE.md).
- There is no `LOGGING` configuration, no request id, no throttling and no metrics in `apps/api` (searched). Only one file imports `logging`: `comparison/projection_queries.py:3` (`logger` at `:20`). Method: `git grep -nE '^\s*(import logging|from logging)' origin/main -- apps/api` returned that one line, and `git grep -nE 'logging\.|getLogger|LOGGING' origin/main -- apps/api` found no use elsewhere (2026-12-18).

## 11. Commits, branches and documents

- One branch per task from up-to-date `main`: `feat/`, `fix/`, `test/`, `docs/`, `ci/` or `chore/<wp-id-or-topic>`. A few cohesive Conventional Commits (`feat:`, `fix:`, `test:`, `docs:`, `ci:`, `refactor:`, `chore:`), with a scope as the history shows (`CONTRIBUTING.md:14-15`).
- End commits with the attribution trailer the session specifies. Open PRs as Drafts targeting `main`. Never merge (CLAUDE.md).
- Never edit `docs/09-backend-architecture/Backend-Architecture/` or `docs/10-backend-implementation/Backend-Implementation-Plan/`. The ledger is append-only and written only by the Founder's recorded decisions.
- Backend changes follow CLAUDE.md "Backend changes only"; security-sensitive code needs the FLV-7 evidence before merge.

## 12. Known gaps in this document

Not verified, so not described: the SQL bodies of the migrations line by line; `documents/review.py`, `scope_review.py`, `storage_lifecycle.py` internals; every authority module other than `finding_authority.py` and `link_authority.py`; CI job-to-suite mapping beyond the runner list.

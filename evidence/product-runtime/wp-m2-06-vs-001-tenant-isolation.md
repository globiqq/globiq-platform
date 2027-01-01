# WP-M2-06: tenant isolation (VS-001, increment 7)

**Status: implemented locally. NOT product evidence yet.** Independent review (GQ-12): NOT_PERFORMED (not required under v1.1). Founder verification and the risk acceptance of FLV-7: not recorded.

Contract: IC-EP04-065. Results: [closing record](vs-001-backend-closing.md).

## How it works

* Migration 0020 forces Row-Level Security on organization, membership, Admin Grant, invitation and membership event, and on the membership versions, rights versions and evidence of 0019. The tenant policy is restrictive, so an extra permissive policy opens nothing. The owner of the tables is bound too.
* The database learns the company from a signed proof (`platform/identity/tenancy.py`). It is good for one transaction of one connection and at most 60 seconds. A plain setting proves nothing. No proof means no rows and no write.
* The company comes from the trusted context, the worker's own record, the custodian's command, or the person's own enrollment or invitation. A contract test lists the ten modules that may prove one.
* The role `globiq_actor_resolver` answers a person's own memberships before any company is known. It has no login, no attributes and no members.
* The issuer of an invitation must belong to its company (composite foreign key).
* Every other private table is classified in `tenancy.TABLES`. Cases, documents and the other trade tables keep the owner's scoped queries and composite keys. They have **no** Row-Level Security in VS-001.
* The worker keeps all its guards. It proves its own company only, and gained no authority.

## Preparing a database

1. Set `GLOBIQ_TENANT_PROOF_KEY` for the application and the worker: a random secret of at least 32 bytes, different from every other key.
2. Run the migrations.
3. Run `python manage.py provision_tenant_isolation` as a **database administrator (superuser)**, with the same key. It creates the resolver role and stores the key for the database.
4. Give the application role the rights it needs. `scripts/dev/runtime_grants.py` is the tested list for these routes. The role must not own tables, skip policies or be a member of another role.

Facts for operations:

* Between steps 2 and 3, and whenever the two keys differ, every protected request answers 503. A key rotation is therefore a short outage.
* The proof ends 60 seconds after the last check. This limits **all waiting since that check together**, not each statement. After that the command finds nothing and is refused, often as a 404. Keep the transaction time below 60 seconds, for example with `transaction_timeout` of PostgreSQL 17.
* Each authenticated read now takes a transaction number, so these reads cannot run on a hot standby.
* `provision_tenant_isolation --close` removes the key and stops every protected read. Reversal of 0020 is refused while a key is present.
* A later migration that changes rows of these tables must account for the policies, which also bind a table owner without `BYPASSRLS`. A direct change of a membership that cannot be kept as a version is refused.
* The key never goes to the server log during preparation. Leave `log_statement` below `all` in production anyway: it would log the short-lived proofs.

## RLS-01 to RLS-08

All of these ran on a private PostgreSQL 17.12 with a real restricted login. A restricted role owned the tables and functions, except the version trigger function, which ran as that owner in one exercise.

| Check | Local result |
| --- | --- |
| RLS-01 catalog | five models and three evidence tables enabled and forced; every private table classified |
| RLS-02 each command | own rows work; foreign rows are neither seen, changed, added nor moved, also with extra table rights |
| RLS-03 broad permissive policy | opens nothing |
| RLS-04 forged or replayed proof | 12 wrong proofs, a replay in the next transaction, a session-wide setting and an expired one show nothing |
| RLS-05 power of the runtime role | 21 statements refused; temporary views and tables open nothing |
| RLS-06 reuse and concurrency | commit, rollback, cancel, timeout, savepoints and a killed connection; two companies on four reused connections. The same endings ran again on Django's native pool. PgBouncer is not used |
| RLS-07 finding the actor | own facts only; the role cannot be assumed |
| RLS-08 replies | foreign and missing cases, members and companies give the same bytes; a repeated company UUID is refused |

## Outstanding gates

* Hosted CI on the newest head. The suites passed at `2fb7c57d`. The pool exercises and the shared exercises in `wp_m3_02/shared_run.py` came later and are **NOT_RUN** in hosted CI.
* The MIGRATOR of the hosted cluster may skip policies while it seeds two companies. So the hosted run proves the forced policy of the owner through the catalog only. The behaviour of a bound owner is proven locally only.
* The pool settings are in `apps/api/src/globiq/config/database.py`: 1 to 8 connections for each process and 5 seconds to wait for one. A deployment must use them and compare the total with the server's connection limit. Nothing is deployed here.
* The owners of links, review, scope review, comparison, recheck, findings, provenance, decision qualification, extraction, storage lifecycle and reviewer reads ran under the policies in hosted CI at `2fb7c57d` only, not on a developer machine.

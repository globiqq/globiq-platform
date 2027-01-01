# Core backend — domain-modular application (synthetic-only engineering slice)

The backend is the authoritative home for domain state, policy enforcement, organization/tenant isolation, approved business rules, and human decision workflow.

`src/globiq/platform/` holds bounded shared platform concerns; `src/globiq/capabilities/` separates sourcing and trade execution.

Keep domain operations behind explicit application interfaces. Internal modules are not individually deployed services by default. Database ownership and integration contracts are **design decisions pending review**.

**Status:** a Django 5.2 / DRF 3.18 engineering slice (pinned in `requirements.lock`) with 20 migrations in `src/globiq/platform/identity/migrations/` and routes under `/auth/`, `/membership/` and `/api/v1/` (trade cases, document intake, three read-only reviewer GETs, and two reviewer paths that always refuse). `DATABASES` is a dummy engine until the environment injects PostgreSQL. It is **synthetic-only**: no production database, real data, real storage, AI call or HTTP route for compare, review, link, finding creation, recheck, extraction or catalogue exists. Work package status is recorded only in the [approval ledger](../../docs/10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md); conventions are described in `docs/10-backend-implementation/source-of-truth/ENGINEERING_CONVENTIONS.md` once that file is merged.

The VS-001 session routes, the local server and the move to email sign-in are described in [SESSION_API.md](SESSION_API.md).

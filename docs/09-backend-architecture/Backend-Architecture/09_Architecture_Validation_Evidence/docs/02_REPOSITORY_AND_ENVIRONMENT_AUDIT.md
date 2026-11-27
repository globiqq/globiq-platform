# Repository/Environment Audit — exact snapshot

**GitHub:** `globiqq/globiq-platform` / branches `main` (tree `a5a6f8caef088f29b29d09f69c780457b4127505`) and `chore/repository-foundation-v0.2` (tree `4905679802cd7bbc9fc8f43cc530514f46a2ca4d`) inspected on 2026-11-25 using authenticated GitHub connection. Recursive tree had 1,228 entries. `apps/` contains six README-only blobs; no app server source in the main branch `apps/api` or `apps/web`; `services/document-processor` is a README-only candidate boundary. Repository also contains documentation governance scripts and tests, distinct from product runtime.

**Local environment:** Python 3.13.5; `pytest`, `jsonschema`, `FastAPI`, `pydantic`, `SQLAlchemy`, `SQLite` usable; Django, DRF, PostgreSQL server, `psql`, `psycopg`, Docker unavailable in this environment. Presence/absence here is not a statement about the team's machines.

**Impact:** A fair Django vs FastAPI comparison and PostgreSQL security/storage proof cannot be performed from this snapshot. We ran a narrowly scoped FastAPI TestClient synthetic prototype and a SQLite reference model. Do not select a framework or declare tenant isolation proven based on these tests.

**Source contracts:** `inputs/stage6/contracts` is an exact 26-file snapshot. `evidence/source_snapshot_sha256.csv` shows 26/26 copies byte-identical to the Stage6 inputs.

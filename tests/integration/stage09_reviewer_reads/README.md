# Stage 09 Phase 03 — reviewer read routes: view-layer tests (no database)

Run: `PYTHONPATH=apps/api/src python3 -m unittest discover -s tests/integration/stage09_reviewer_reads -v` (needs Django and DRF from `apps/api/requirements.lock`).

They run under Django's `SimpleTestCase`, which forbids every database query, so they prove the new HTTP layer itself never touches the database. They verify method restrictions, selector validation, neutral denial, fail-closed errors, exact output allowlists and read-only behavior, with the existing read services mocked, plus one test that runs the real services on a non-PostgreSQL connection to show they refuse. Authorization, tenancy, freshness and disclosure logic belongs to the existing services and is exercised against PostgreSQL by `tests/integration/postgres/wp_s09_03/` (not run in the authoring environment).

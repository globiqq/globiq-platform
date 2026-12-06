# Stage 09 Phase 03 — reviewer read routes on disposable PostgreSQL (CI)

**Status: AUTHORED, NEVER EXECUTED.** These cases were written without Docker or PostgreSQL available, by extending the accepted O25/O26/O28 scenario (`../wp_m3_10/projection_cases.py`). They may contain errors that only a real run reveals. Until the CI job `product-reviewer-reads-s09` passes, **no PostgreSQL verification of the new routes is claimed.**

* `reader_cases.py`: six cases (exact projection oracles over HTTP, one identical neutral 404 for every denial, unauthenticated, non-GET methods (403 CSRF or 405, never executed), finding read, advisory/Backend separation demonstration). They call the real DRF views with the scenario's own authenticated requests, because the accepted grants are bound to each request's session digest.
* `run.py`: derived mechanically from `../wp_m3_10/run.py` (same disposable cluster lifecycle, roles, migrations and runner); only the case class and labels differ.
* Not covered: the version-metadata route and the link-read route over HTTP; a stale-lineage case over HTTP.

Run in CI as `product-reviewer-reads-s09` (`.github/workflows/backend-harness.yml`), or locally with Docker: `GLOBIQ_ENV=ci-synthetic python tests/integration/postgres/wp_s09_03/run.py --run-id <id>`.

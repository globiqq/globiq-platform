# CI execution results

Dedicated job `product-scope-review-s2` runs `python tests/integration/postgres/wp_m3_07/s2/run_b2.py --run-id <run_id>_<attempt>` using pinned repository PostgreSQL 17.11 and locked product wheels. The job emits fixture digests, suite totals, migration evidence and cleanup results.

Preflight fixture and governing source pins: PASS. Hosted PostgreSQL, migration and regression execution: NOT_RUN at submission for CI.

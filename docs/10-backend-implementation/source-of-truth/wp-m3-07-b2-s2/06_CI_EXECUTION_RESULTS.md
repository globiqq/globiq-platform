# CI execution results

GitHub Actions ran on 2026-12-04 using tested merge ref `6cb76e938444258bda7a11a956fc205d8d70b997`. Its parents were the authorized baseline `fcf655a27a760f090a3ae8b8a815447541fe970f` and the tested implementation head `8dae1e769be1be86f62d62c14da293da4af1fc12`. The evidence below is pinned to that execution.

| Workflow or job | Verified result |
| --- | --- |
| [Backend Harness run 47305153146](https://github.com/globiqq/globiq-platform/actions/runs/47305153146) | PASS, 23/23 jobs |
| [Docs Integrity run 47305153219](https://github.com/globiqq/globiq-platform/actions/runs/47305153219) | PASS, including embedded-manifest registry and source/decision pins |
| [Dedicated S2 PostgreSQL job 144946153148](https://github.com/globiqq/globiq-platform/actions/runs/47305153146/job/144946153148) | PASS, 16 passed, 0 failures, 0 errors, 0 skips, 0 cleanup errors |
| [PostgreSQL infrastructure proof 144946153093](https://github.com/globiqq/globiq-platform/actions/runs/47305153146/job/144946153093) | PASS, separate WP-M2-01 test-foundation evidence |

The dedicated S2 job ran `python tests/integration/postgres/wp_m3_07/s2/run_b2.py --run-id 47305153146_1` against pinned disposable PostgreSQL 17.11. It verified L-050 fixture hashes, L-051 attestation bindings and L-018 sources and oracles. The revoked-reviewer denial passed. The S2 job itself proved migration `0013_scope_review` clean apply, no drift, composite foreign keys, empty reversal and reapplication, populated reversal refusal, and preservation of the full evidence snapshot. Audit and receipt rollback cases passed.

Docs Integrity recognized the registry entry for the execution-status JSON. The registry classifies it outside embedded digest verification. The dedicated runner independently validates the evidence pins, and Docs Integrity passed 13 source and 66 decision pin checks.

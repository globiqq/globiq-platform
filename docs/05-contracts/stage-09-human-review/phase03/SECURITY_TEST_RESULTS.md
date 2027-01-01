# Phase 03 — security and tenancy test results

**Status: PARTIAL EVIDENCE. The HTTP layer is verified without a database. Everything that depends on real PostgreSQL authorization (tenant isolation, role scoping, stale-lineage denial, grants) is covered by CI cases that were authored but NOT RUN here.** Nothing below is a verification, approval or risk acceptance. Environment: Windows 11, Python 3.14.6 in an isolated venv (Django 5.2.19, DRF 3.18.3 from the Backend lock; Python 3.14 is outside the repository's supported 3.12-3.13 range), no PostgreSQL, no Docker.

## 1. Executed locally (actual commands and results)
| Suite | Command | Result |
|---|---|---|
| Route and view tests, no database (`SimpleTestCase` forbids any query) | `PYTHONPATH=apps/api/src <venv>/python -m unittest discover -s tests/integration/stage09_reviewer_reads -v` | **23 tests, OK** |
| Django system check with the new routes | `python manage.py check` (settings `globiq.config.settings`) | **no issues** |
| URL table | resolver dump | exactly 5 new routes under `/api/v1`, all GET views |
| Existing Stage 08 suite (unchanged) | `python -m pytest ragab_nlp/tests/comparison -q` | 144 passed, **1 failed (the known, deferred snapshot regression)** |

Mutation check: seven defects were injected into the HTTP layer one at a time (HEAD and other methods allowed; denial leaking as 403; stale freshness allowed; finding disposition unrestricted; extra fields passed through; query parameters ignored; database error detail leaked). **All seven were caught** and the files restored.

## 2. What the 23 local tests establish (evidence by requirement)
| Requirement | Evidence |
|---|---|
| Unauthenticated access | 401 and **no** service call, on the four routes exercised over HTTP (O25, O26, O28, O31); O22 has no PostgreSQL HTTP case yet (see `tests/integration/postgres/wp_s09_03/README.md`) |
| Wrong method / zero writes from GET | Authenticated with valid CSRF: POST, PUT, PATCH, DELETE, HEAD, OPTIONS → 405. Authenticated without valid CSRF: POST, PUT, PATCH, DELETE → 403. Unauthenticated: all → 401. No protected service is called and no state changes in any case (spied; state compared per request). The module has no write, audit or persistence call (AST test) |
| Wrong tenant / wrong case / wrong role / wrong version / missing grant / stale lineage | simulated as the service's `Denied`: **one identical neutral 404** body for every cause on every route; the cause text never reaches the body |
| Dependency failure | `Unavailable`, `DatabaseError` → neutral 503; host name and "PostgreSQL" never in the body |
| Real services without PostgreSQL | with **no mocks**, all five routes fail closed (404/503) and disclose nothing |
| Unexpected fields in serialized responses | an extra field (audit payload, internal note, reviewer notes, storage path, attestation digest) → 503 and **not serialized**; a missing field → 503, never filled in |
| Freshness / reliance / outcome never upgraded | `STALE`, `UNAVAILABLE`, `null` freshness; `VERIFIED_NO_HOLD`, `CLEAR` reliance; `NOT_RUN`, `MATCH`, `APPROVED` outcomes → 503 |
| Finding never closed | any disposition other than `OPEN`, another field, revision 0 → 503 |
| Link only `QUALIFIED` | `APPROVED`, `VERIFIED`, `PENDING`, `null` → 503 |
| No filesystem path accepted or returned | traversal URLs do not resolve; query or body paths rejected or ignored; metadata has no path, bytes, locator, storage or digest key |
| Selector validation | revision 0 or oversized → 400; the link route needs exactly four valid UUIDs once each; extras, duplicates, bad UUIDs and path-like values → 400, service not called |
| No database access by the routes | the suite runs under a no-database test case |

## 3. Authored for CI, NOT RUN
`tests/integration/postgres/wp_s09_03/` (`reader_cases.py`, `run.py`) and the CI job `product-reviewer-reads-s09` in `.github/workflows/backend-harness.yml`. They extend the accepted O25/O26/O28 scenario (disposable PostgreSQL 17.11, signed fixture grants, five recipients including a foreign organization) and call the real DRF views with the scenario's own authenticated requests (the grants are bound to each request's session digest).

| CI case | Asserts |
|---|---|
| `test_http_detail_and_summary_equal_the_accepted_projection_oracles` | owner and detail reviewer read the exact accepted detail; the viewer reads the exact summary; `no-store`; audit, receipt, run and finding counts unchanged |
| `test_http_denials_are_one_identical_neutral_404` | viewer→detail, owner→summary, admin, foreign organization, unknown run, wrong revision: **one** identical 404 body |
| `test_http_unauthenticated_get_requests_are_refused_without_data` | 401, no data |
| `test_oracle_a_unauthenticated_non_get_is_401_without_data_or_execution` | 401 for every non-GET method, no service call, no state change |
| `test_oracle_b_authenticated_unsafe_without_valid_csrf_is_403_without_execution` | 403 (CSRF missing and invalid), no service call, no state change |
| `test_oracle_c_authenticated_valid_csrf_reaches_405_for_every_non_get_method` | 405 for every non-GET method, no service call, no state change |
| O31 positive and denial | **Not run and blocked**: the scenario's versions (IV-03/PV-03) are not registered in the document-read authority; see `tests/integration/postgres/wp_s09_03/README.md`. O31 is covered over HTTP only by oracles A, B and C. |
| `test_http_finding_read_is_open_only_and_role_scoped` | the original actor reads `{finding_id, revision, field: quantity, disposition: OPEN}`; viewer, foreign, admin, unknown id and wrong revision are one identical 404 |
| `test_demonstration_advisory_artifact_is_separate_from_backend_records` | see the integration architecture document |

**Not covered by any PostgreSQL case, written or run:** the version-metadata route and the link-read route over HTTP; a stale-lineage case over HTTP (stale denial is covered only by the accepted wp_m4_01 O36 tests and the local mock cases). These two routes are therefore **implemented and view-layer verified only**.
These cases have **never executed**: they may contain errors that only a real run will reveal. Until the CI job passes, **no PostgreSQL verification is claimed**.

## 4. Security findings
| ID | Finding | Severity | Status |
|---|---|---|---|
| F-1 | `findings.services.get_finding` loads the finding by primary key, and `comparison.services.qualify_finding_run` loads the run by primary key and revision, **before** comparing the run's organization with the actor's. The response is the same neutral denial, so no field leaks, but another organization's row is dereferenced before authorization. | low (no disclosure observed; timing and DB-level dereference only) | **existing accepted Backend code, not changed** (outside this authorization). Recommended: scope both queries by the actor's organization first, as a Backend change with its own GO |
| F-2 | The link-read route uses the service's default mapping profile; the S2 (Mapping B) profile cannot be selected by a client, correctly, so a link of that profile reads as not found | informational | by design; needs a decision before the route can serve S2 links |
| F-3 | The O25 detail DTO is a service-produced constant `freshness: CURRENT`; its truth rests on `qualify_projection_run`, which denies unless O36 freshness is `CURRENT` (code-read, confirmed) | informational | documented; the new allowlist refuses any other value |
| F-4 | Python 3.14 is outside the supported range and PostgreSQL was unavailable | environment | local results are not CI results |

No cross-tenant disclosure, no write, no audit mutation and no path acceptance was found in the layer built here. That statement is limited to the evidence above.

## 2026-12-07 hosted evidence reconciliation

The authoring environment did not run PostgreSQL. The initial CI failure involved reuse of a request after CSRF denial. A later [historical job](https://github.com/globiqq/globiq-platform/actions/runs/47656627631/job/146104441288) attempted ten methods. Eight passed and the two O31 methods errored during document-read grant setup on IV-03/PV-03, before any qualified GET assertion. The [corrected PR head](https://github.com/globiqq/globiq-platform/actions/runs/47833553106/job/146678591254) and [post-merge main](https://github.com/globiqq/globiq-platform/actions/runs/47842516444/job/146709603314) each passed eight of eight methods with zero failures, errors, skips or cleanup errors.

The executed unauthenticated GET and method/CSRF matrices cover O25, O26, O28 and O31. The O28 positive reads the OPEN Finding using the qualified Reviewer request. O22 PostgreSQL HTTP and qualified O31 GET were outstanding after those runs.

The five new Mapping A S1 methods are NOT_RUN at authoring time. They exercise the registered O22/O31 GET routes through the verified test-client session, including distinct grant denials, neutral responses, no-store and scoped non-mutation. SR-D11 requires verified S2 teardown before a fresh S1 lifecycle under the same validated GitHub run ID. R-S09-1 remains limited to the exact synthetic test scope. Actual TLS and dedicated stale-lineage HTTP remain NOT_RUN. Independent human review was NOT_PERFORMED. Founder acceptance is pending.

### 2026-12-07 first hosted S1 execution

PR #87 implementation head `4dd6cddea379e6b44183a298bd36c4ded01237a2` ran on tested merge `5ac6b79dfc28100d438849cd438025420b596e8c`. The [Reviewer Reads job](https://github.com/globiqq/globiq-platform/actions/runs/47887997751/job/146870225360) passed S2 8/8 and S1 5/5 on PostgreSQL 17.11, with zero failures, errors, skips or cleanup errors. All nine R-S09-1 pins matched. The enclosing [Backend Harness run](https://github.com/globiqq/globiq-platform/actions/runs/47887997751) and [Docs Integrity run](https://github.com/globiqq/globiq-platform/actions/runs/47887997825) retain the check results for this implementation head. Later PR heads require their own checks.

The tests verified the O22 three-field projection and scope/read-authority denials, and the O31 exact metadata projection, both independent grant denials, and the AVAILABLE → UNAVAILABLE → AVAILABLE custody sequence. Qualified requests reused their setup sessions. The GETs preserved scoped records and private custody state. The logs record separate process, Docker container/network, PostgreSQL system, credential-directory and custody identities under run `47887997751_1`. S1 started after verified S2 teardown. No human acceptance is recorded.

## 2026-12-30 VS-001 closure update

* **F-1 is resolved.** `findings.services.get_finding` and `comparison.services.qualify_finding_run` filter by the organization of the current actor in their first query.
* **The metadata and link-state routes are closed** by owner decision (D1 and D2 of the [closure record](../../../../evidence/product-runtime/vs-001-backend-final-closure.md)). The S1 cases now require the neutral 404 from each route with complete grants, without a service call, and exercise the internal reads directly with the same scope, grant and custody oracles as before.
* New cases check that an outage after the lookup answers like a missing item. The changed and new hosted cases are **NOT_RUN** until the job `product-reviewer-reads-s09` runs on a published head. The hosted results above belong to the earlier heads they name.

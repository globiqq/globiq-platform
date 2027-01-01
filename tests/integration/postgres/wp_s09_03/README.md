# Stage 09 Phase 03 — reviewer read routes on disposable PostgreSQL (CI)

**Status: CORRECTED, NOT EXECUTED.** The cases were revised after the first `product-reviewer-reads-s09` failure (PR #83, head `ecebc0f`) and were NOT run in the authoring environment (no Docker; no CPython 3.12 harness). **No PostgreSQL verification of the new routes is claimed until the CI job `product-reviewer-reads-s09` passes on the final head.**

## Root cause of the first failure (reproduced)

The earlier test reused ONE Django request object for POST, PUT, PATCH and DELETE. DRF's `SessionAuthentication` raises on a CSRF denial, and DRF's `_not_authenticated()` writes `AnonymousUser` onto the underlying `HttpRequest` (the `Request.user` setter writes through). The next method on that object therefore reached `resolve()` unauthenticated and returned 401, not 403 or 405.

Reproduction: a standalone Django/DRF script that mirrors `VerifiedSession`, `resolve()` and a reader view with `IsAuthenticated`. With one shared request: POST → 403, then PUT → 401 (the failing assertion); the underlying user goes from `Owner` to `AnonymousUser` after POST. With an independent request per method: every method → 403 (no CSRF token). With a valid token (Django's real CSRF token code): POST, PUT, PATCH, DELETE → 405. The PostgreSQL job itself was not run for this reproduction.

## Cases (`reader_cases.py`)

* Accepted oracles, unchanged: exact detail and summary projections, one identical neutral 404 for every denial, unauthenticated GET refused, the finding read, the advisory/Backend separation demonstration.
* **Oracle A** (no session): 401 for POST, PUT, PATCH, DELETE, HEAD, OPTIONS on each route; no data, no service call, no state change.
* **Oracle B** (session, CSRF missing or invalid): 403 for POST, PUT, PATCH, DELETE; no service call, no state change; the session still serves a later GET.
* **Oracle C** (session, valid CSRF): 405 for POST, PUT, PATCH, DELETE, HEAD, OPTIONS; no service call, no state change.
* Every non-GET request uses an **independent** request object for the same qualified session (the session digest is asserted equal to the setUp request's digest). Protected services are spied with `wraps=`, so behaviour is unchanged and call counts are checked.
* **O31** (exact-version metadata): oracles A, B and C only (unauthenticated 401, CSRF 403, valid-CSRF 405). No positive or denial case: see the O31 blocker below.

## Coverage of the five reviewer read routes

| Route | PostgreSQL HTTP positive | PostgreSQL HTTP negative |
|---|---|---|
| O25 comparison detail | authored, not run | authored, not run |
| O26 lifecycle summary | authored, not run | authored, not run |
| O28 finding read | authored, not run | authored, not run |
| O31 version metadata | **blocked, see below** | **blocked** (A/B/C oracles run in CI, passed) |
| O22 exact-pair link state | **blocked, see below** | **blocked** |

## O31 blocker (not implemented)

The reader scenario's invoice and packing versions are `IV-03` and `PV-03`. The document-read authority (`document_read_authority.provision`, guard `FIXTURES.get(version.fixture_id)`) registers only `IV-01`, `PV-01` and `IV-02`, so `provision` raises `Denied` for these versions. The first CI run confirmed it: both O31 cases errored at `self.ex.source.grant(...)` with `raise Denied`. A positive case therefore cannot pass legitimately, and a denial case would pass for the wrong reason. Registering `IV-03`/`PV-03` is a product-side fixture authority change and is NOT authorized by the Backend Lead's decisions. Resolution: a reader scenario on the S1 pair (`IV-01`/`PV-01`, mapping `MAPPING`), which also resolves the O22 blocker below.

## O22 blocker (not implemented)

The reader scenario confirms its link under the **S2** link profile (`LinkS2Cases`, mapping `syn-m307-mapping-b`). The O22 route calls `links.services.read(request, pair)` with default arguments, which resolve the **S1** profile (`mapping_ref=MAPPING`, `pair_ref=None`). The route has no profile selector, so the S2 link cannot be read over HTTP, and a legitimate positive case needs an S1-profile confirmed link plus an S1 `LINK_READ` grant bound to the reader session. That is a different scenario from this file. Adding a negative-only O22 case would pass for the wrong reason, so none was added. Decision needed: a separate S1 scenario for O22, or a documented limitation.

## Not covered

* O22 over HTTP (above).
* O31 positive and denial over HTTP (above).
* A stale-lineage case over HTTP.

## Run

CI: `product-reviewer-reads-s09` (`.github/workflows/backend-harness.yml`). Locally with Docker: `GLOBIQ_ENV=ci-synthetic python tests/integration/postgres/wp_s09_03/run.py --run-id <id>`.

## 2026-12-07 evidence reconciliation and S1 follow-up

The authoring-environment result above is historical. The first CI failure arose when a request object was reused after CSRF denial. The later O31 setup failures are recorded in [job 146104441288](https://github.com/globiqq/globiq-platform/actions/runs/47656627631/job/146104441288), where eight methods passed and two errored before their O31 assertions. The corrected [PR job](https://github.com/globiqq/globiq-platform/actions/runs/47833553106/job/146678591254) and [post-merge job](https://github.com/globiqq/globiq-platform/actions/runs/47842516444/job/146709603314) each passed all eight S2 methods. The O28 positive uses the qualified Reviewer request. The unauthenticated GET and method/CSRF matrices cover O25, O26, O28 and O31.

The bounded follow-up registers five new methods on Mapping A S1. They cover exact O22 link state, equivalent scope and independent LINK_READ denials, exact O31 metadata for both versions, independent document-read and metadata denials, and truthful metadata when disposable custody is unavailable. The R-S09-1 qualification covers eight exact synthetic inputs and one separately pinned integrity index. Qualified PostgreSQL GET verification for these methods is NOT_RUN at authoring time.

Under SR-D11 the unchanged hosted command starts S2 and S1 in separate processes, using the same genuine GitHub run ID. S1 starts only after the parent validates the eight S2 methods and verifies teardown. Each profile uses a fresh cluster, credentials and custody root. The parent checks distinct process, container, network, PostgreSQL system and directory identities and requires all thirteen methods and verified cleanup. The existing environment guard limits PostgreSQL execution to synthetic hosted CI.

The new tests use registered Django URLs with secure test-client semantics. Actual network TLS, stale-lineage HTTP and live authorities remain NOT_RUN. Non-mutation assertions are scoped to the tested tenants, resource and custody evidence.

The first hosted execution passed all 13 methods with verified teardown, zero failures, errors or skips, and all nine R-S09-1 pins matching. See the [dated security results](../../../../docs/05-contracts/stage-09-human-review/phase03/SECURITY_TEST_RESULTS.md#2026-12-07-first-hosted-s1-execution) for the implementation head, tested merge and exact run links.

### 2026-12-30 closed routes (VS-001)

The link-state and version-metadata routes have no approved public contract, so they always answer the neutral 404. The S1 cases ask twice with the same selectors and grants: the route, which must refuse without a service call, and the internal read, which keeps every earlier scope, grant and custody check. One new S1 case and one new S2 case cover an outage after the lookup. The suite now has nine S2 and six S1 methods, and requires all fifteen. They are NOT_RUN until the hosted job runs on a published head.

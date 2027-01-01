# Phase 03 — manual verification guide

**Status: a guide for the Founder to inspect what was delivered. It is not a verification and records none.** Everything is synthetic and internal. Do not point any of this at real documents or real customers.

## A. Without a database (works on any machine with Python)

### A1. The advisory contract
```bash
python3 tests/contracts/stage09_advisory/demo_ip03.py                         # the IP03 example at the advisory boundary
python3 -m unittest discover -s tests/contracts/stage09_advisory -v           # 44 contract tests
```
Read in the demo output: `authority` (all `false` / `NONE`), both documents' `backend_binding` (`UNRESOLVED`, `document_version_id: null`), `packing_slip` as `POLICY_BLOCKED`, the review-required finding with its raw values `"10"` and `"9"`, and `open_decisions`.

Try your own result: `python3 -c "import sys,json; sys.path.insert(0,'packages/contracts'); import stage09_advisory as s; r=s.adapt(json.load(open('YOUR.cmp.json'))); print(r.valid, r.errors)"`. Edit a copy of a fixture to see a rejection (change `schema.version` to `cmp-0.2`, set `independently_verified` to `true`, add an `"approved": true` key).

### A2. The HTTP layer
```bash
python3 -m venv .venv-s09 && .venv-s09/bin/pip install --require-hashes --no-deps --only-binary :all: -r apps/api/requirements.lock
PYTHONPATH=apps/api/src .venv-s09/bin/python -m unittest discover -s tests/integration/stage09_reviewer_reads -v    # 23 tests
cd apps/api && PYTHONPATH=src GLOBIQ_SECRET_KEY=<any 50+ chars> .venv-s09/bin/python manage.py check               # no issues
```
(On Windows use `.venv-s09\Scripts\python`. The repository supports Python 3.12-3.13; the authoring run used 3.14.)

### A3. The readiness tool still describes the new surface
```bash
python3 scripts/stage09_readiness/check_readiness.py --md-out /tmp/readiness.md   # DISC-05 now lists the five review routes
```
`DISC-05` is `NOT_VERIFIED`: routes exist, authorization is not assessed by that tool.

## B. With PostgreSQL (CI, or a machine with Docker)
The route behavior that matters (tenancy, roles, grants, freshness) is exercised only against a real PostgreSQL:
```bash
python3 -m venv /tmp/s09 && /tmp/s09/bin/pip install --require-hashes --no-deps --only-binary :all: -r apps/api/requirements.lock
GLOBIQ_ENV=ci-synthetic /tmp/s09/bin/python tests/integration/postgres/wp_s09_03/run.py --run-id local1
```
In CI this is the job `product-reviewer-reads-s09`. **Until that job is green, treat PostgreSQL verification as not done.** Accept nothing on the strength of the local results alone.

## C. Calling the routes on a running synthetic stack
You need a synthetic organization, a signed-in session, and the grants the existing authority services require; without them every route answers `404`, by design.
```bash
BASE=https://<synthetic-host>
# sign in as in the existing flow (csrf, then /auth/login/), keeping the session cookie in $JAR
curl -s -b $JAR -H 'Accept: application/json' "$BASE/api/v1/comparison-runs/<run-uuid>/revisions/1/detail"
curl -s -b $JAR "$BASE/api/v1/comparison-runs/<run-uuid>/revisions/1/lifecycle-summary"
curl -s -b $JAR "$BASE/api/v1/findings/<finding-uuid>/revisions/1"
curl -s -b $JAR "$BASE/api/v1/trade-cases/<case>/documents/<document>/versions/<version>/metadata"
curl -s -b $JAR "$BASE/api/v1/trade-cases/<case>/version-scope-links?invoice_document=<u>&invoice_version=<u>&packing_document=<u>&packing_version=<u>"
```
What to expect and check:
* The last two routes (metadata and link state) are closed since 2026-12-30: a signed-in caller gets the neutral **404** for every selector, also with a complete grant.
* **200** with exactly the fields in the specification, `Cache-Control: no-store`, `freshness: "CURRENT"`, `current_reliance: "UNKNOWN"`, `disposition: "OPEN"`.
* **404** with `{"error":{"code":"RESOURCE_NOT_AVAILABLE","message":"This item is not available."}}` for *every* denial: another organization's id, a wrong role, an unknown id, a wrong revision, a stale run. Compare the bytes of two different denials: they must be identical.
* **401** for `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS` without a session.
* **403** (`CSRF Failed`) for `POST`, `PUT`, `PATCH`, `DELETE` with a session but no valid CSRF token.
* **405** for `POST`, `PUT`, `PATCH`, `DELETE`, `HEAD`, `OPTIONS` with a session and a valid CSRF token.
* **400** for an extra query parameter, or revision `0`.
* After any number of reads, audit events, receipts, comparison runs and findings must not have changed.

## D. How an authorized reviewer uses the three open routes
1. A **contributor or reviewer** who knows an exact run id and revision (from a prior committed O23 comparison they are entitled to) reads the **detail**: the Backend's own outcome, the lot, the differences, freshness `CURRENT`, reliance `UNKNOWN`.
2. A **viewer** reads only the **lifecycle summary** (no outcome).
3. The finding id from the detail's creation is read as an immutable **open finding** (field `quantity`).
4. The **link state** and the version **metadata** cannot be read over HTTP until their public contracts are approved.
There is no inventory to browse, no field-review screen data, no history, no comment, no decision: those are blocked or not implemented (see the specification, §9). A Stage 08 advisory is **not** returned by any route because none is persisted.

# VS-001 Backend: final closure

**The confirmed Backend gaps are closed in code, checked on a developer machine only. VS-001 is NOT accepted, and hosted CI has NOT run on these commits.** Independent review (GQ-12): NOT_PERFORMED (not required under v1.1). Founder verification and the FLV-7 risk acceptances: not recorded.

Baseline: `2fb7c57d`, where [hosted run 52807445119](https://github.com/globiqq/globiq-platform/actions/runs/52807445119) passed 37 of 37 checks. That result does not cover the commits below. Contract: VS-001 v1.0.2, unchanged. There is no new migration.

## Owner decisions of 2026-12-30

The Founder gave these in the project conversation. They are recorded here for traceability. No approval ledger event was written, and the contract package was not changed.

| # | Decision | What the code does | Still open |
| --- | --- | --- | --- |
| D1 | Deny the link-state route, keep the internal service | `GET /api/v1/version-scope-links` always gives the neutral 404 and calls no service | A registry amendment, if the route is ever wanted |
| D2 | No invented mapping for O14 version metadata | The metadata route always gives the neutral 404. The internal read stays | EP-09: the action for O14, and whether its byte check opens a storage path |
| D3 | Administrative lists belong to EP-03 | No list exists | **AC-EP04-063-16 is unfulfilled** until the formal SynQ and contract scope amendment |
| D4 | Reactivation of a suspended member stays blocked | No command. The approved state machine is unchanged | The owner contract of US-054 |
| D5 | Django's native psycopg pool, no PgBouncer | `psycopg-pool` 3.3.4 pinned by hash. `config/database.py` holds the settings | The maintainer's review of the lock file. A deployment must use `pooled()` |
| D6 | Older internal operations stay internal and synthetic | A closed list of ten names. Each is refused unless the synthetic setting is on, and a new name or route fails a contract test | An owner contract for each before wider use |
| D7 | O01 and O03 stay trusted entry workflows outside the registry | Unchanged: own identity checks and a membership event. No authorization evidence is claimed | Formal contract alignment |

The ten internal names are the authorization port, comparison run qualification, extraction processing, field-review read, link read, reliance qualification (O35), scope review, source read, storage lifecycle and version metadata.

## What changed

| Part | Change |
| --- | --- |
| P1 | An outage after an item was found, and before access is decided, now gives the reply of a missing item: case, upload, commit, comparison reads, and membership role and status changes. A failure of the effect, audit, receipt or commit keeps its 503 |
| P2 | The shared trade, evidence and isolation exercises have a hosted runner in `product-document-intake`. The hosted owner suites gained the missing failure cases below |
| P3 | The closed list of D6 |
| P4 | AC-EP04-065-11 and -12: equal case names, a known identifier inserted by another company, and two companies with readable cases while each one lists |
| P5 | The [follow-up audit](vs-001-go2-audit.md), the [closing record](vs-001-backend-closing.md), the Work Package records and the reviewer read documents were corrected |

### Failure cases for each audited operation

"Local" ran on a private PostgreSQL here. "Hosted only" is written and compiled but **has never run anywhere**, because these suites refuse to run outside hosted CI.

| Operation | Effect, audit, receipt and evidence refused once each | Same key at the same time | Answer lost after the commit |
| --- | --- | --- | --- |
| O02, O04, O05 | Local. No receipt is owed | Not keyed | Local |
| O09 case | Local | Local, also one request a hundred times | Local |
| O12 upload, O13 version | Local | Local | Local |
| O16 extraction request | Hosted only | Hosted only | Hosted only |
| O20 correction, O21 field review | Hosted only | Hosted only | Hosted only |
| O22 link | Hosted only | Hosted only | Hosted only |
| O23 comparison | Hosted only | Existing hosted case | Hosted only |
| O24 recheck | Hosted only | Existing hosted case | Hosted only |
| O31 provenance claim | Hosted only | Existing hosted case | Hosted only |

## Results

Windows 10, Python 3.13.2, PostgreSQL 17.12, synthetic data. CI uses Python 3.12 and PostgreSQL 17.11.

| Check | Class | Result |
| --- | --- | --- |
| Contract tests, `tests/integration/vs001_session` | No database | 70 passed |
| `developer_postgres.py` | Local developer check, private temporary cluster | 403 HTTP checks, 76 exercises, 36 account and migration checks passed |
| `deliberate_defects.py` | Local developer check, copies of the code | 36 of 36 deliberate defects noticed |
| Reviewer route tests | No database | 23 passed |
| Advisory contract tests | No database | 53 passed, 10 skipped |
| Django `check` and `makemigrations --check` | Local | no issue, no missing migration |
| Contract checksums | Repository | 80 of 80 match |
| Hosted product suites | Product evidence | **NOT_RUN** on these commits. They compile, the 29 exercises of the shared runner load, and the runners refuse to run here with BLOCKED_ENV |

Five isolation exercises stay local: preparation and the server log, temporary objects, the restricted owner of the version trigger, and two worker checks. They need an administrator's connection, new login roles, temporary objects or the server log. No hosted role received a stronger right for them.

## Criteria after this work

These replace the open or partial rows of the closing record. No row is product QA or hosted evidence.

| Criterion | State |
| --- | --- |
| AC-EP04-063-01 | Local. The two routes without a registered action are closed, and the internal operations are limited by D6 |
| AC-EP04-063-16 | **Unfulfilled** (D3) |
| AC-EP04-065-03, -18 | Local, on Django's pool: commit, rollback, cancellation, timeout, savepoint, a broken connection and two companies at once |
| AC-EP04-065-11, -12 | Local. The product has no count, sort or search route |
| AC-EP04-065-13 | Hosted at `2fb7c57d`: composite keys refuse foreign references |
| AC-EP04-071-04, -06, -07 | Local for the API. The two older comparison reads and the closed routes were checked without a database |
| AC-EP04-072-01 | Hosted at `2fb7c57d` for the 14 audited actions of 13 operations. O01 and O03 are outside (D7) |
| AC-EP04-072-02, -04 | Local for O02, O04, O05, O09, O12 and O13. Hosted only, so NOT_RUN, for the other seven |

## Before acceptance

1. The audit of these commits, their publication, and hosted CI on the final head. Expect corrections: the new hosted cases have never run.
2. The Founder's dated verification and one FLV-7 risk acceptance for each Work Package.
3. The contract alignment of D1, D2, D3, D4, D6 and D7.
4. Product QA, real browsers, the real proxy and response times.
5. Operations: proof key, isolation provisioning, runtime grants, backup and restore, pool size against the server's connection limit, and an evidence reader with least privilege.
6. The web app maps the closed metadata and link routes to its "denied" state. That belongs to the Frontend.

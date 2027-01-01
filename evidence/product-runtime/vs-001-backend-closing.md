# VS-001 Backend: closing verification of GO 2 (increment 8)

**The Backend implementation of WP-M2-04, WP-M2-05 and WP-M2-06 is complete locally, except for the gaps listed here. VS-001 is NOT accepted.** Hosted CI, product QA, the web app, the Founder's verification and the FLV-7 risk acceptances are separate steps, and none of them is recorded here.

Checked code: `bd871c04`, on top of `e37a8440`. Contract: VS-001 v1.0.2, unchanged. Records: [authorization](wp-m2-04-vs-001-authorization.md), [evidence](wp-m2-05-vs-001-authorization-evidence.md), [tenant isolation](wp-m2-06-vs-001-tenant-isolation.md). GO 1: [session](wp-m2-02-vs-001-session.md), [membership and context](wp-m2-03-vs-001-membership-context.md).

## Later records

This record describes `bd871c04`. For the present state of every open or partial row below, read the [final closure](vs-001-backend-final-closure.md). The head `2fb7c57d` later passed 37 of 37 hosted checks. The commits after it have no hosted result.

## Subsequent checkpoint audit

The [GO 2 follow-up](vs-001-go2-audit.md) updates the findings on protected refusals, verification of receipt operations, hosted assertions and provisioning. The results below record the original increment.

## Results

Windows 10, Python 3.13.2, Django 5.2.19, PostgreSQL 17.12, synthetic data. CI uses Python 3.12 and PostgreSQL 17.11.

| Command | Class | Result |
| --- | --- | --- |
| `python -m unittest discover -s tests/integration/vs001_session` | Contract tests, no database | 62 passed. They include the 472, 258, 590, 4720 and 360 combinations of the contract matrices |
| `python tests/integration/vs001_session/developer_postgres.py` | Local developer check, private temporary cluster | 403 HTTP checks, 62 exercises, 36 account and migration checks passed |
| `python tests/integration/vs001_session/deliberate_defects.py` | Local developer check, copies of the code | 23 of 23 deliberate defects noticed |
| Upgrade of a database that the code of `e37a8440` filled, on a private cluster | Local developer check, by hand, as database administrator | All 9 memberships and the membership events kept, each with a matching version. 403 HTTP checks passed before the upgrade, after it and after a restart. Then an existing admin changed a role and sent an invitation, each with one evidence record |
| `python -m unittest discover -s tests/integration/stage09_reviewer_reads` | Regression, no database | 23 passed |
| `python -m unittest discover -s tests/contracts/stage09_advisory` | Regression, no database | 53 passed, 10 skipped |
| Django `check` and `makemigrations --check` | Local | no issue, no missing migration |
| `tests/harness/run.py` | Reference only | exit 0. One symlink test skipped: this Windows account cannot create symlinks. Product tests NOT_RUN |
| Seven repository checks, with links, secrets and file sizes | Repository | passed |
| `packages/contracts/vs-001/CHECKSUMS.sha256` | Contract integrity | 80 of 80 match |
| SQL of the changed hosted fixture against a stand-in cluster | Local developer check | migrations, reversals and preparation work. No case of a hosted suite ran |
| All hosted `tests/integration/postgres` suites | Product evidence | **NOT_RUN** on this code. The last hosted run, 31 of 31 jobs, was for `e37a8440` and covers none of GO 2 |

## Criteria

"Local" means checked by the tests above. "Partial" names what is missing. No row is product QA.

### US-063, administrative and operational authority

| Criteria AC-EP04-063- | State |
| --- | --- |
| 01, 02, 04 to 07, 10, 11, 12 to 15, 17, 20 | Local |
| 03 | Local for the eligibility answer. The review itself ran in no database here |
| 08 | Local: an unreadable grant is 503 for the context and the case routes |
| 09 | Local, without the containment operation, which does not exist |
| 16 | **Unfulfilled**: no route lists members, invitations or history. The owner's direction is a deferral to EP-03, which needs a formal scope amendment |
| 18 | Server part local: a lost answer adds nothing on a retry. The screen is the web app's |
| 19 | Local for the eligibility answer. No download exists |

### US-065, tenant isolation

| Criteria AC-EP04-065- | State |
| --- | --- |
| 01, 02, 04 to 10, 14 to 17, 20 to 23, 25 | Local. For 20 to 22 the paths are closed, and only that is checked |
| 03, 18 | Partial then: persistent connections only. Now local on Django's native pool |
| 11 | Partial then: a repeated company UUID. Now also equal case names and a repeated case or document UUID |
| 12 | Partial then: joins and counts on the protected tables, and the case list of one company. Now both companies list while both have readable cases |
| 13 | Partial here: invitation and issuer. The composite keys of documents and cases are older and belong to the hosted suites |
| 19 | Server part local. Clearing the screen is the web app's |
| 24 | Not in this scope: no public catalog route exists |

### US-071, denial and safe guidance

| Criteria AC-EP04-071- | State |
| --- | --- |
| 02, 10, 11, 12 | Local |
| 04, 06 | **Open then**, closed since for the API: same 404 bytes for foreign and missing items, but the older routes keep their `{"detail"}` body and their own statuses |
| 07 | **Open then**, closed since for the API: an outage before the lookup is 503. The older routes also answer 503 for an outage during the lookup, where the story asks for the ordinary 404 |
| 01, 03, 05, 08, 09 | Web app |

### US-072, authorization evidence

| Criteria AC-EP04-072- | State |
| --- | --- |
| 01 | Partial then: seven of the fourteen audited actions ran on PostgreSQL. All fourteen ran in hosted CI at `2fb7c57d`. The [evidence record](wp-m2-05-vs-001-authorization-evidence.md) names the others |
| 02, 04 to 08, 10 to 12, 14 to 17 | Local, on operations among those seven |
| 03, 09 | Local with a reader that the test appoints. The product appoints nobody |
| 13 | Local: the earlier result is found with the same key. The written recovery path is in the evidence record |

US-061 and US-047 stay as recorded in GO 1. Their checks ran again and passed.

## Outstanding, in order

1. Hosted CI on the published head. The shared hosted fixture and 17 other suite files changed, so expect to correct some of them.
2. The Founder's verification comment, and one risk acceptance for each Work Package before merge (FLV-3, FLV-7).
3. A key, an administrator step and the new grants in every environment, before the application starts with 0020.
4. Closed since: the reply bodies and the outage during a lookup of the older routes (US-071).
5. The owner contract of US-054 for the reactivation of a suspended member. It stays blocked until then.
6. Approved action names for the operations listed in the authorization record. They are closed or internal and synthetic until then.
7. US-070 for the worker, and product QA with the web app. The pool is chosen and has its exercises.

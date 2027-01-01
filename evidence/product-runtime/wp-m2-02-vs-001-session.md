# WP-M2-02 — VS-001 increment 1: email sign-in and the session

**Status: DRAFT. The product suites are NOT RUN on this change.** Nothing here is a verification, an approval or a risk acceptance. The Founder / Backend Lead records those in a dated PR comment and the ledger (FLV-3, FLV-4). GQ-12 is NOT_PERFORMED (not required under v1.1). VS-001 stays incomplete until every layer is integrated and independently verified.

Branch `feat/vs-001-authenticated-workspace`, on the contract baseline `26fda9b`. Contract: VS-001 v1.0.2, IC-EP01-SESSION v3.1.0. The contract files are unchanged.

## Increment 1 follow-up audit

The import remains unchanged at v1.0.2. Read the following as local developer evidence only. The initial results below are retained for provenance. The two service and route commits form one change. Never check out the intermediate service commit as a working API.

* Run `python -m unittest discover -s tests/integration/vs001_session` in the existing Django environment. 23 tests passed, including the published answers, precedence, form-token rejection, canonical enrollment input and proxy handling.
* Run `python tests/integration/vs001_session/developer_postgres.py` with the same interpreter and PostgreSQL 17 on PATH. A private temporary cluster passed 263 HTTP checks and 36 account, concurrency and migration assertions. The latter are a replacement because the historical script is unavailable. Additional checks passed for a failed SIGN_OUT audit, concurrent sign-out, expiry and preserving a retired address after superseded verification. No migration drift was detected. No real account or persistent database was used. The local role is the cluster owner. This does not prove the hosted runtime grants.
* A temporary Vite 5.4.21 HTTPS proxy with the replacement-header configuration in [the API notes](../../apps/api/SESSION_API.md) exercised CSRF, refusal, login, session, stale CSRF, combined binding refusal, sign-out and the subsequent 401 with Django WSGI. Actual frontend integration, browser enforcement and hosted CI remain outstanding.
* A load-only probe of 31 PostgreSQL runner files and their case imports succeeded when including each runner's path setup, including the shared exercise for B2. All six previously reported failures also loaded against 26fda9b when including the S2 adapter path added by their entry points. No runner environment check was overridden. WP-M2-02 returned BLOCKED_ENV locally. The workflow adds the route suite to product-identity. All affected hosted jobs must run on the same final PR head.
* Migration 0018 was unpublished. Its revised credential table retains a prior verification timestamp while the same owner attempts to reclaim a retired key. The developer launcher uses a separate ignored directory so an earlier local 0018 cluster is never silently reused. Do not apply the changed initial migration over an already-applied copy. Reversal refuses credentials or long event names. Reversal drops counters and bindings. Before any rollback to old code, invalidate all legacy cookies and grants to prevent old code from honoring pre-binding sessions. No operational rollback is authorized here.
* The earlier secret-scan finding in 99c2488 was a generator expression. e2ab0f8 renamed the variable without adding exceptions. Generated values belong only in private local state. The public Git author address was already present on main.

## Initial results

| Check | Class | Result |
| --- | --- | --- |
| `tests/integration/vs001_session` (routes, 128 order cases, invalid examples, waits, proxy source, cookies) | contract test, no database | passed on this machine, 20 tests |
| `live_smoke.py` against `scripts/dev/identity_server.py` | local developer check, real HTTP and PostgreSQL 17 | passed, 263 checks |
| Account services, constraints, races, limits, migration 0018 forward, reverse and populated refusal | local developer check, throwaway PostgreSQL 17 | passed, 36 checks; the script is not in the repository |
| `wp_m2_02/run.py`: 18 identity cases, 6 account cases, migration 0018 proof | product suite, **hosted CI only** | **NOT RUN** |
| Every other suite in `backend-harness.yml` that signs in | product suite, **hosted CI only** | **NOT RUN** |

`backend-harness.yml` starts for a pull request, for a push to `main`, or by hand. A push of this branch alone starts nothing. The hosted results need a Draft PR or a manual run on the final head.

The edited suites were loaded here without running a case. 24 of 30 runners load with their cases. The other 6 (`wp_m3_08`, `wp_m3_09`, `wp_m3_10`, `wp_m3_12`, `wp_m4_01`, `wp_s09_03`) could not be loaded this way, with the same import error on the baseline `26fda9b`.

The commits `eb6d0ec` and `ff5840f` belong together: between them, the old routes call services that no longer exist.

A local developer check is not product evidence. On this machine the product runners stop with `BLOCKED_ENV` by design, and that gate was not bypassed.

Suites that must pass in hosted CI before a merge, because this change edits their sign-in or their migration proof: `wp_m2_02` to `wp_m2_06`, `wp_m3_01` to `wp_m3_12` (with `o22`, `s2`), `wp_m4_01`, `wp_m4_02`, `wp_m4_03`, `wp_m4_06`, `wp_m5_01` to `wp_m5_04`, `wp_m5_06` and `wp_s09_03`. They now enroll synthetic addresses through `wp_m2_02/sign_in_fixture.py`. Before a reversal past 0018 they remove those synthetic credentials, so each older guard is still the one that is proven.

## Acceptance criteria of this increment (37)

"Local" means covered by a check above that passed on this machine. "Hosted" names the product case that must still pass. No criterion is accepted.

| Criteria | Local | Hosted case (NOT RUN) |
| --- | --- | --- |
| AC-001-01, 02, 03, 05 | yes | sign-in, neutral refusals, CSRF, audit failure |
| AC-001-12 | yes | `test_rolling_limits_and_the_wait`, `test_parallel_guesses_cannot_pass_a_limit_together` |
| AC-001-13 | yes | `test_every_sign_in_replaces_the_presented_session` |
| AC-001-14 | service only; no public sign-up route exists | `test_one_pending_identity_until_the_address_is_verified`, `test_parallel_requests_for_one_address_make_one_identity` |
| AC-001-15 | server part; trimming typed spaces is Frontend | contract tests |
| AC-001-16 | service only; "earlier reset intents" do not exist in this slice | `test_a_verified_change_moves_sign_in_and_ends_every_session` |
| AC-001-17 | yes | `test_existing_accounts_move_only_with_a_proven_address` |
| AC-001-18 | server part; the browser part is Frontend and QA | sign-in replacement and sign-out cases |
| AC-010-01, 02, 03, 05, 06, 10, 13, 16 to 20 | server part | sign-out, binding, race and audit failure cases |
| AC-010-07 | yes: the synthetic accounts have no membership | sign-out cases |
| AC-010-09 | **partial**, see AC-011-14 | race cases |
| AC-011-01, 02, 03, 04, 06, 07, 17 | yes | expiry, lock, no-extension and binding cases |
| AC-011-05, AC-011-14 | **partial**, see below | race cases here; the write suites of WP-M3 and later |
| AC-011-10 | server part only | shared-cookie sign-out case |
| AC-011-13 | server part; the routes of VS-001 and one read and one write of the other groups | contract tests |
| AC-011-15 | **not covered**: background jobs are outside VS-001. `extraction_jobs.py` still requires the live session of the requester | none |

### Effect-time work still required for AC-011-05, AC-011-14 and AC-010-09

WP-M2-03 owns the increment 3 membership work. In `membership/services.py`, `create_organization`, `invite`, `accept` and `change_member` call `actor_now` before later bootstrap, organization, invitation or membership waits. Keep the original actor and session digest, preserve lock order, and read the original account, grant, membership and authorization again using the database wall clock after the last lock, after additional waits and before each effect. Deny missing or changed evidence and roll back the entire mutation, audit and any receipt. Use the existing refusal envelope. Do not use transaction start time.

Require PostgreSQL barriers for each command and both orders of sign-out, expiry, revocation and account lock. Cross the deadline during a wait, inject audit failure, test a confirmed rollback retry and an uncertain commit. Prove zero partial effects and no loss of a winning committed effect. Record the ET-01 through ET-06 evidence and hosted run IDs before closing these criteria. This audit implements no increment 3 work.

**Increment 3 update.** The membership commands now do this. See [WP-M2-03](wp-m2-03-vs-001-membership-context.md) for the local results and what hosted CI still has to show. The criteria stay open until then.

### S1 and worker callers

* O23 internal `request_comparison` calls `_request_comparison`. Direct test callers are M3-08 comparison_cases and s2_cases, M4-01 freshness_cases and M4-02 recheck_cases. Inherited S1 helpers also reach M3-12 and M4-03. With no extra rights tuple, S1 previously skipped the check after the sequence lock. It now repeats qualified context including links._session and resolve after that wait and checks again before disclosure inside the transaction. M3-08 covers loss of authority and rollback. Its hosted proof remains outstanding.
* WP-M5-02 enqueue delegates to request_extraction and stores the requester session reference. worker_child calls claim, execute and reconcile. Execution uses read_input and accept. WP-M5-03 receive also calls jobs._qualify. The separate executor principal has no human session. Its scoped grants and the human rights are checked, but the original live requester session is still a mandatory condition. Unbound and future grants now fail closed, with an added M5-02 unbound-session case. This does not close AC-011-15. US-070 and the worker contract owners must define independent continuation and cancellation authority and prove expiry alone neither grants nor terminates execution. Do not drop the current guard or activate a deferred path to claim coverage.

## Where the contract is silent

The implementation chose the following, and none of it changes a contract file: a 405 keeps the framework body; a 401 also carries `WWW-Authenticate: Session`; query parameters on the two reads are ignored; an address that an account gave up stays reserved for that account.

The 405 body is outside the defined operation matrix. Clients must not parse it as a session refusal. The Session challenge adds no alternative login mechanism. Read query values select neither user nor organization. Retired keys cannot transfer to another account, even if a later request for the old address is superseded.

## Known limits

* A source is one exact address. IPv6 clients that change addresses inside one network are counted apart.
* `GLOBIQ_TRUSTED_PROXIES` must be set before the API runs behind a proxy.
* No mail is sent. `provision` and `request_change` return the token to the caller, and no route calls them.
* Old rows of the attempt table go away only when an operator runs `purge-attempts`.
* This change uses migration number 0018. The deferred WP-M5-03 S3c-2 work had planned that number and must take the next free one.

Later: every hosted suite passed at `2fb7c57d` ([run 52807445119](https://github.com/globiqq/globiq-platform/actions/runs/52807445119)). The commits after it have no hosted result yet. See the [final closure](vs-001-backend-final-closure.md).

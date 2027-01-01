# WP-M2-04: trusted context resolver (VS-001, increment 3)

**Status: implemented locally. NOT product evidence yet.** Only the resolver part of WP-M2-04 is in scope. The action registry, the authority evaluator and the safe denial table are GO 2 and are not started. Independent review (GQ-12): NOT_PERFORMED (not required under v1.1). Founder verification and the risk acceptance of FLV-7: not recorded.

Contract: IC-EP04-061 v1.0.0. Code: `apps/api/src/globiq/platform/authorization/trusted_context.py`.

*Later work:* GO 2 is in the [authorization record](wp-m2-04-vs-001-authorization.md). Since then the resolver reads the membership through a narrow database function, still in one statement.

## How it works

* It takes a phase and whether the operation needs a qualified person, and nothing else. It has no route.
* It reads the session, account, membership, organization and Admin Grant in one SQL statement, so one answer never combines two commits.
* `INITIAL` remembers the session, user, organization and membership. `UNDER_LOCK` reads current facts again and answers `ACTOR_CHANGED` if any of the four differs. A new role or revision of the same membership is taken over.
* A database error is `UNKNOWN`, never a missing right. `RESOLVED` is not a permission: each owner still decides.
* It is used by `GET /auth/context/` and by the invite, role, suspend and remove commands. Creating an organization and accepting an invitation start without a membership, so they repeat the session and account check instead. The older `resolve()` and `AuthorizationPort` are unchanged; moving their callers is GO 2.

## Follow-up audit

A failed first resolution leaves no actor to reuse under lock. Repeating INITIAL cannot replace a previously resolved membership. A second valid sign-in for the same user cannot replace the original grant. These cases ran with PostgreSQL, alongside live role and revision changes, actor removal and replacement, concurrent snapshot changes and unavailable authority. Malformed bindings return SESSION_INVALID without reaching a policy or sending a binding. Both the local results and outstanding hosted gates are recorded in the [membership audit](wp-m2-03-vs-001-membership-context.md).

## Criteria of US-061

| Criterion | Local check |
| --- | --- |
| AC-EP04-061-01 | the context is resolved and no resource is read |
| AC-EP04-061-02 | the 7 published invalid inputs are refused; forged addresses and headers select nothing |
| AC-EP04-061-03, -04 | session ended during the wait: denied, no row changed |
| AC-EP04-061-05 | `SESSION_INVALID` inside, 401 outside without a reason |

The local results and the deliberate defects are in the [WP-M2-03 record](wp-m2-03-vs-001-membership-context.md). The hosted `wp_m2_04` suite has one new case, 12 in total: **NOT_RUN**.

## Outstanding gates

* Hosted CI on the final head.
* No operation requires a qualified person yet. Only the answer `PERSON_UNQUALIFIED` is tested.
* Services and background workers have no context here (US-070, open).

Later: every hosted suite passed at `2fb7c57d` ([run 52807445119](https://github.com/globiqq/globiq-platform/actions/runs/52807445119)). The commits after it have no hosted result yet. See the [final closure](vs-001-backend-final-closure.md).

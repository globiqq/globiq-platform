# WP-M2-04: authorization and safe denial (VS-001, increment 5)

**Status: implemented locally. NOT product evidence yet.** Independent review (GQ-12): NOT_PERFORMED (not required under v1.1). Founder verification and the risk acceptance of FLV-7: not recorded.

Contracts: IC-EP04-063, IC-EP04-065 (paths and scopes), IC-EP04-071 and IC-EP05-073. The resolver part is in the [record of increment 3](wp-m2-04-vs-001-trusted-context.md). The results of all checks are in the [closing record](vs-001-backend-closing.md).

## How it works

* `platform/authorization/registry.py` holds the 59 approved actions, the paths of each one and the 24 audit obligations. A contract test compares it with the published tables.
* `eligibility.py` answers the role and grant question. Neither authority replaces the other, an unknown action is refused, and `ELIGIBLE` is not a permission.
* `enforcement.py` binds one owner operation to one action. It resolves the trusted context, asks for eligibility and for a scope on each path, and does all of it again under the owner's lock. A scope is good for its own operation only. Rights, versions, purpose, holds and independence stay with the owner.
* `denial.py` and `http.py` choose the safe answer. `middleware.py` adds `no-store` and `Vary: Cookie` to every private answer, also to early framework errors.

## Changes that a caller can see

1. A refusal for acting on oneself also covers a second account of the same person, when the evidence identifies them.
2. Changing a role, suspending and removing need an ACTIVE target (US-063 rule 12). **A suspended member can no longer be removed**, because no command reactivates one yet.
3. Every route sends `no-store`. An error that no route declares is 500 `{"detail": "Something went wrong."}`, without its cause.
4. Shared protected refusals of the case, document, reviewer and membership routes use the contract's `{"error"}` body. Declared validation and conflict answers stay the owner's. The five `/auth` routes are unchanged.
5. An outage after an item was found, and before access is decided, gives the same 404 as a missing item.
6. The version metadata and link-state routes always answer that 404.

## Operations without an approved action name

Decision qualification, source read, storage seal, scope review, provenance metadata, extraction processing, link read, finding creation (O27) and the field-review read have none. They run on the trusted context and the owner's own guards, and get no scope. `InternalOperation` in `enforcement.py` is the closed list of the internal names that they use. Each name is refused unless the synthetic setting is on. No route reaches one, except that the registered finding read uses a check internally after its own action was checked. A contract test fails when a name, a caller or a route is added.

The creation of a company (O01) and the acceptance of an invitation (O03) are trusted entry workflows outside this registry, by the owner's decision. They keep their own identity checks and membership events.

## Outstanding gates

* Hosted CI passed at `2fb7c57d`. The points 5 and 6 above and the closed list came later: **NOT_RUN** in hosted CI. The [final closure](vs-001-backend-final-closure.md) has the owner's decisions and the results.
* No route lists members, invitations or the membership history, so AC-EP04-063-16 is unfulfilled.
* Screens, hints and the client's request generation belong to the web app.
* Worker authority (US-070) is open and unchanged.

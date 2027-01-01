# WP-M2-05: authorization evidence and transactional audit (VS-001, increment 6)

**Status: implemented locally. NOT product evidence yet.** Independent review (GQ-12): NOT_PERFORMED (not required under v1.1). Founder verification and the risk acceptance of FLV-7: not recorded.

Contract: IC-EP04-072. Results: [closing record](vs-001-backend-closing.md).

## How it works

* An owner operation with an audit obligation writes its effect, its older audit row and one evidence record in the same transaction. It also writes a receipt where its own contract requires one. The membership commands have none.
* The evidence names the exact versions of the policy, the membership and, for trade actions, the rights that the decision used. A missing or different version stops the effect.
* Migration 0019 adds the evidence, the three version tables and the refusal signals. Triggers keep every change of a membership or Admin Grant as a version, and refuse a change or deletion of kept rows.
* A refused try leaves a small signal without the item or company that was asked for. If the signal is lost, the refusal stays the same and the loss is counted and logged.
* `evidence.verify` answers one record to an appointed reader. **Nobody is appointed and it has no route.** A record that does not match its effect is `UNKNOWN`, is reported, and is never repaired.

Fourteen audited actions of 13 owner operations are wired to write evidence. **Seven ran on PostgreSQL locally:** case creation, document upload, version commit, invitation, role change, suspension and removal. The other seven need the hosted suites: provenance amendment, extraction request, correction proposal, comparison request, comparison recheck, field review and link confirmation. The evidence row of all fourteen was asserted in hosted CI at `2fb7c57d`. Company creation (O01) and invitation acceptance (O03) are trusted entry workflows outside the registry. They keep a membership event and claim no authorization evidence. `review.hold.resolve` (O34) has no kept policy on purpose, because its owner contract is held.

## When the answer to a change is lost

A 503 or a broken connection after a change does not say whether it was applied.

1. Do not send the change again as new.
2. For a route with an idempotency key, send the same request with the same `Idempotency-Key` and `Idempotency-Reconcile: true`. It never creates anything.
3. An earlier result means that the change was applied once. "Not found" means only that no committed result is visible now. The first transaction may still be running, so never report it as "not applied" without that check.
4. The membership commands have no key. Read the current state first. An old revision gets 409.

## Operation

* `python manage.py expire_refusal_signals` deletes signals older than 30 days. Run it daily with a maintenance role. The application role cannot do it.
* Watch the log for "Required authorization evidence was not kept", "Authorization evidence does not match its effect" and "A refusal signal was lost".
* Migration 0019 keeps the present state of every existing membership as its first version, so existing members can work right after the upgrade.
* Reversal of 0019 is refused while evidence exists.

## Outstanding gates

* The evidence exercises now have a hosted runner, and the hosted owner suites refuse the evidence row once for each action. Both are **NOT_RUN** in hosted CI. See the [final closure](vs-001-backend-final-closure.md).
* An evidence reader needs an approved appointment and its own route.
* Attribution of a worker's effects stays with US-070. A worker cannot write this record.

# 04 — Cross-Contract Conventions, Trust & Authorization

## Trusted request context (server side, never trusted in body)
Authenticated principal and stable person equivalence if evidenced, current ACTIVE membership, effective OperationalRole, separate AdminGrant, server-resolved Organization, purpose, resource/action identity, source/derivative rights evidence, policy version, request/correlation refs, security locks, authoritative holds. Client-supplied `is_admin`, `role`, `tenant_id`, `rights_checked`, `approver_id`, `verified` do **not** grant privilege.

## Common command envelope — conceptual
```json
{
  "intent_id": "intent-syn-007",
  "idempotency_key": "idem-syn-007",
  "expected_revision": "rev-syn-3",
  "purpose": "DOCUMENT_REVIEW",
  "payload": { "document_version_id": "dv-syn-1" }
}
```
The server must bind the intent to effective identity, organization, resource, operation and a canonical request digest. Same key + different payload: conflict; same key, same canonical payload and scope: return prior outcome or reconcile `UNKNOWN`. Never return someone else's response because keys collide. Exact outer envelope shape is a **candidate**, not a frozen protocol.

## Cross-cutting authorizers
1. `Authenticate` current trusted principal; no offline `role` toggle from FE.
2. `Membership` ACTIVE in effective tenant and no security lock; one ACTIVE org/user MVP; reactivation never restores old admin grant automatically.
3. `Resource` exists in authorized tenant; resolve linked IDs under same rights, no ID enumeration.
4. `Action` allowed by effective operational role + AdminGrant (two independent dimensions).
5. `Source/derivative data rights` explicitly permit the exact operation (read, OCR/provider, review, download, export, disclosure). Rights `UNKNOWN`, expired or revoked ≠ allow.
6. `State/Provenance/Review/Link/Rule` qualifies for the action.
7. `Reliance` effect-time check for holds, revisions, concurrency; background projections may lag.
8. `Response projection` explicit allowlist of approved fields for recipient/purpose. Error text must be tenant-safe.

## Read representations (D1.24/25 accepted)
- Contributor/Reviewer **detail eligibility** conditional on rights; no inherent raw source download or arbitrary evidence dereference.
- Viewer **minimal lifecycle/freshness only** when case existence and derived state themselves pass rights checks; no outcome, finding count, invoice or PL values, supplier names, source version refs, evidence URLs or file snippets.
- `AdminGrant` alone does not inherit operational read or human review authority.
- Public browse and catalog publication need explicit release rights; a record `is_synthetic=true` is necessary but not sufficient to publish unlicensed source derivatives.

## Qualifying decisions vs actual business authority
- `Reviewer` approves versioned field evidence and exact version/scoped link, not bank/customs authenticity.
- `Comparison` only returns rule-qualified outcome for a narrow scope, not universal trade compliance.
- `Finding CLOSED_WITH_REASON` does not rewrite the source comparison outcome.
- Closure actor/business policy and rule version author are **OPEN; no endpoint implementation can silently invent these permissions**.

## Trace expectations
All protected successful effects: state commit + required audit, policy/correlation refs; operational logs redact raw document content, extracted values unless explicitly safe. Observed `PRESENT`, `AMBIGUOUS`, `MISSING`, `UNAVAILABLE` are not equivalent. `UNKNOWN` remote completion is not `FAILED`.

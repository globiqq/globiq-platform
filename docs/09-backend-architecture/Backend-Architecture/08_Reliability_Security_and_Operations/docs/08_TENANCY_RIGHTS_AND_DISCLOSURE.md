# 08 — Tenancy, Rights, Revocation and Projections

## Action eligibility
`permit = authenticated ∧ ACTIVE membership ∧ correct organization ∧ operational capability ∧ resource/action/purpose ∧ version/scope ∧ rights ∧ independence ∧ current qualified state ∧ no authoritative hold`. Not all predicates apply to all actions; explicit per-action policy. Admin Grant without OperationalRole does not inherit trade-document permissions.

## Read vs derive vs disclose
Opening an original PDF, making an AI derivative, exporting it externally, rendering a comparison detail and returning Viewer summary are **different rights-qualified operations**. An allowed input read does not imply a permitted combined summary or recipient disclosure. Derived data inherit relevant source constraints until formally qualified.

## Viewer
Authorized viewer receives only minimal lifecycle/execution and freshness state (when the disclosure itself is permitted). No outcome (`MATCHED` etc), quantities, discrepancy counts, supplier IDs, evidence paths, signed blob URLs or extra unmapped fields. Return a backend-generated allowlist DTO; never serialize rich DTO and remove fields in browser.

## Tenant isolation checks
1. Every protected query uses tenant-scoped identity and resource access rules.
2. Lists, counts, aggregates, search-like filtering, errors, 404/403 behavior and metadata/observability must not reveal other tenants or existence of protected resources.
3. Background workers, reconciler/service accounts and migration scripts must have tenant/operation-limited capability; avoid global bypass tokens.
4. PostgreSQL RLS is optional defense after explicit owner-bypass, connection pooling, worker session and privileged migration testing; never assume it addresses source rights.
5. Cache keys contain permission/tenant/representation boundaries or disable private caching initially; no shared stale authorized detail.

## Revocation events
Membership suspend/remove, rights revoke, maker evidence change, Hold activation and version replacement have **different effects**. For protected operations, authorize at effect time and bind to current state revision. In-flight jobs must recheck at dispatch and commit; no resurrection of an approved Review on Invoice v2. Consider hard download URL revocation window before choosing signed URLs for real confidential files. Emergency recovery still blocked until two distinct qualified operators are named and validated.

## Real pilot exceptions NOT allowed
Cannot enable outside provider, real source, public synthetic release misrepresentation, arbitrary Finding closure or custom comparison rules by changing flags in this design. Founder and actual rights holders must authorize each externally consequential capability.

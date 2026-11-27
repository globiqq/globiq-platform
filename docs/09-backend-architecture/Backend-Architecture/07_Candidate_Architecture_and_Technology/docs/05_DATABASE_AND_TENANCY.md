# 05 — Database & Tenant Isolation Alternatives

## Why relational persistence is the leading candidate
Real invariants require immutable `DocumentVersion`, composite version/scope links, constrained ReviewEvent references, idempotency keys, current/revision checks, audit, and transactional holds. PostgreSQL is a strong candidate because relational constraints and transactions naturally fit this ownership graph. **No schema/index/ORM or DB host is frozen.**

| Candidate | Advantages | Risks | Stage7 |
|---|---|---|---|
| PostgreSQL, shared database, tenant-scoped tables | FK/unique/check/transactions; easy consistent version+review+hold commits; moderate operational burden; later RLS option | Mis-scoped query/joins leak data if only app code protects; noisy neighbors; RLS integration complexity | **Preferred candidate for synthetic MVP** |
| PostgreSQL separate schema per organization | More namespace separation | migrations and connection routing grow with tenants; no guarantee of correct permissions | Defer |
| Dedicated database per organization | Strong isolation option | expensive migrations/operations and tenant lifecycle; premature for synthetic pilot | Defer; reopen for customer/regulatory requirement |
| Document-oriented primary store | Flexible candidate payloads | Harder to enforce cross-entity referential integrity and multi-entity review/hold transactions | Not preferred as *primary domain state*; document JSON fields can coexist in PostgreSQL |
| SQLite | Simple local demo | not the target for multi-user concurrency and deployment, not validated for same guard semantics | Allowed only for non-authoritative local fixtures if tests mirror target DB |

## Layered tenant guard
1. Authenticated identity and ACTIVE organization membership verified each protected operation.
2. Explicit `tenant_id` on scoped records and tenant-bound repository queries.
3. Composite constraints to prevent a version from referencing a case in another tenant (design in Stage11).
4. Permissions compose Role + Resource + Purpose + Rights + Version + Current Hold.
5. PostgreSQL RLS **optional defense-in-depth**, only after testing pooled connections, session variable lifecycle, migrations/owner bypass, background jobs and admin accounts. Never assume RLS alone handles derived fields or rights.
6. Negative tests: change every object ID, list/filter, join and aggregate; assert no cross-tenant disclosure.

## Transactional truth
A protected state transition and mandatory audit should commit coherently. Exactly once *delivery* is not assumed across worker boundaries. Store immutable original/version/checksum and decision lineage with separate current-reliance projections. Use DB concurrency primitives / optimistic revision based on actual conflict cases.

## Data storage decomposition
- **Relational DB:** identities, org membership, document metadata, reviews, links, comparison results, findings, holds, rule versions, audit references, idempotency/job outbox.
- **Private object storage:** encrypted original document bytes and evidence blobs, not publicly served files.
- **AI/Data training/evaluation inputs:** external to user-facing domain DB, with independent processing rights and dataset lineage.

Official: https://www.postgresql.org/docs/current/ddl-rowsecurity.html . Read caveats on table-owner/bypass controls and policy semantics before use.

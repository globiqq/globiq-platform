# 06 — Dependency Direction, Anti-Coupling and Module Fitness

## Guarded responsibility graph
- Frontend → Backend protected application interface; never FE → raw evidence storage/AI production/DB for unauthorized data.
- Case context → DocumentVersions → Candidate Intake → Human Review → Version Linking → Qualified Comparison → Finding Disposition, with explicit authorization and audit at each consequential step.
- Qualification Control provides a **reliance decision** to protected operations and consumes decision references/immutable facts through ports; it does not import or mutate every owner table.
- Authorization/Rights is a shared *mandatory guard*, not a business supermodule entitled to write other domain entities.
- Marketplace Synthetic Catalog is independent of Trade Execution (RJ-02); optional future transfer needs new approved contract.

## Dependency danger: circular Review / Hold
A naïve `Review imports Hold` plus `Hold imports Review ORM` makes a cycle. Resolve by contract inversion:
1. BE-M06 exposes immutable review qualification references; never direct foreign mutation.
2. BE-M10 owns a small **reliance decision interface** using a policy snapshot and owner-supplied references, not direct internal repository references to every module.
3. Protected commands call a guard at effect time and include the relevant version/hold/policy revision; async reconciliation is **not** sole protection.
4. Relationship mapping stored in a dependency index/read projection is secondary to authoritative guard; unknown coverage means no positive reliance claim.
5. Compile-time imports can depend on abstract stable ports from a narrow contracts layer; a `contracts/` package must not become a business-owner shared schema.

## Forbidden patterns
- `comparison_service.update(finding.status)` and `finding_service.update(comparison.outcome)` across owner boundaries.
- `extraction_adapter.set_review_approved(True)` or AI-issued `COMPLIANT`.
- `catalog_card.create_case()` as mandatory path into trade execution.
- `admin_permission == review_permission`, or `ViewerSummary = DetailedResult - blocked_fields`.
- Shared ORM reach-through into another module's tables for writes.
- Global Catch-all `common` that handles unrelated domain decisions.
- Unrestricted cached authorizations for rights-sensitive or revoked resources.

## Code fitness candidates (not run)
- Static import graph: no owner-cycle and no imports from another module's `internal`, `persistence`, `entities` without approved port.
- Persisting state: only owner writes; use test/fixtures to attempt foreign writes.
- No FE direct connection to protected AI endpoints or storage URLs.
- Trade case journey works when sourcing catalog is absent.
- Change and revoke Admin/Review rights during pending operation; effect-time denial.
- A new v2 invalidates freshness without rewriting v1 review/run history.
- No module may re-export raw evidence as unrestricted derivative.

## When to reconsider a boundary
Group or split if observed transaction contention, different data rights, independent scaling resource demands, ownership conflict, retry complexity, or security isolation warrants it. A boundary card alone is NOT proof a microservice is justified.

See dependency edges and prohibitions in `registers/STAGE5_DEPENDENCY_POLICY.csv`.

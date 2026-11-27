# 09 — Comparison Rule Engine, Findings, Synthetic Catalog, Cache & Search

## Rules
**Preferred:** explicit deterministic and versioned comparison rules in well-tested domain code plus approved declarative rule parameters, not a general self-modifying AI/DMN engine. Each `ComparisonRuleVersion`: identity, fields, source type/subtype scope, units/tolerances, exception semantics, evidence source, approver (OPEN), activation state, test fixtures. `UNKNOWN`/unsupported => `NOT_RUN` or `INCONCLUSIVE`, not fake MATCHED.

Rule **publication authority is OPEN**. Under synthetic preview use visibly demo-only rule fixtures; don't activate broadly or claim UCP/ISBP/customs/bank compliance. Version change requires new run on explicit authorized request, not rewrite old output.

## Findings
`Finding` is generated from a qualified comparison and records issue/disposition separately. Closure does not change comparison outcome. **Finding closure role/policy still OPEN; no mutating closure endpoint may be enabled silently.**

## Marketplace
A source-qualified **fictional** catalog version is published by Backend BE-M11 for browse list/detail only; upstream tradeflow aggregation, AI/data production and rights remain with AI/Data and relevant rights holders. Manual demo fixtures must not be claimed as derived real data. Public browse eligibility/derivative rights pending; no Search engine, Elastic/OpenSearch, supplier verification, product order, outreach or real trade offer.

## Cache/search
- No Redis cache by default; DB and pagination first. If read metrics justify it, cache only non-sensitive qualified synthetic catalog representations. Never cache protected document details without rights+role+tenant/purpose and revocation semantics tested.
- No full-text Search service in current MVP.
- No graph DB for decision lineage: parent references/edge tables suffice until real query pressure or topology complexity demands more.
- No event sourcing requirement; append-only decision events + audit + current state projections are sufficient candidate.

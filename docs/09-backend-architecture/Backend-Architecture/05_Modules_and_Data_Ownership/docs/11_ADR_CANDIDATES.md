# 11 — Candidate Architecture Decision Records (not accepted ADRs)

## ADR-S5-01 — Responsibility segmentation for current MVP
- **Status:** RECOMMENDED / NOT FORMALLY APPROVED.
- **Context:** Stage4 36 concepts, D1 human/rights gates, real system not implemented on verified GitHub `main`.
- **Proposed decision:** Logical BE-M01..M12 responsibility blocks grouped under `platform`, `trade_execution`, `sourcing`; keep ownership of protected domain state in backend and upstream dataset/model truth with Ragab AI/Data.
- **Alternatives:** giant CRUD module; 12 independent microservices; modular core with optional AI worker.
- **Rationale:** preserves integrity and small team coordination without unjustified distributed operations.
- **Consequences:** stable interfaces, fitness checks, explicit owner tables, port discipline, protected audit.
- **Reopen:** new source rights, workloads, team capacity, cross-context interactions or failure evidence.

## ADR-S5-02 — Source-of-truth and protected mutation direction
- **Status:** RECOMMENDED / NOT FORMALLY APPROVED.
- **Proposed decision:** One authoritative record owner per logical concept; no direct foreign writes. Business rights/decisions remain with competent humans/external principals; source and derived data rights separately qualified. The owning module enforces effect-time tenant/role/rights/version/hold checks and preserves decision audit.
- **Alternatives:** shared entity models/table writers; gateway-only authorization; event-sourced everything.
- **Why:** prevents hidden self-approvals, stale authorization and schema drift.
- **Tradeoff:** cross-module port/contracts must be carefully designed (Stage6).

## ADR-S5-03 — Lineage/hold ownership and status separation
- **Status:** RECOMMENDED / NOT FORMALLY APPROVED.
- **Proposed decision:** Keep DocumentVersion, ReviewEvent, VersionScopeLink, ComparisonRun, Finding and Hold/Reliance distinct; active holds under BE-M10, historical business outcome under respective owner. Freshness and Reliance separate. No silent retroactive rewrite or auto recheck.
- **Alternatives:** single workflow status; mutate historical result; automatic recompute.
- **Why:** testability, reliable audit and D1.27–D1.30 accepted policy.

## ADR-S5-04 — Sourcing independence
- **Status:** RECOMMENDED / NOT FORMALLY APPROVED.
- **Proposed decision:** Catalog publication is an independent synthetic browse-only responsibility; raw tradeflow transformation remains AI/Data producer responsibility, and Trade Case doesn't require catalog.
- **Why:** avoids accidental verified supplier/business obligation.

## ADR reconciliation
GitHub `ADR-0001 — Monorepo with domain-modular core` is already **Proposed** (not approved). This stage aligns with it but does **not** upgrade its status. Later Stage10 ADR integration must reference the exact version and named accountable approvers. The older SD04 module cards are exploratory context, not approved decisions.

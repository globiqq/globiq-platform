# Governance and source precedence

Globiq records the source, exact version, evidence/decision status, accountable reviewer, change history and downstream technical impact. **Draft or conditional analytical baselines are not automatic implementation authorization.**

## Starting points
- [Source register](source-register.md) — source inventory and current migration status.
- [Migration closeout 2026-11-23](source-migration-closeout-2026-11-23.md) — historical post-migration commit map, hash verification and recorded deviations for Discovery, BA and SD.
- [Post-push verification 2026-11-24](documentation-post-push-verification-2026-11-24.md) — current verified state of all 23 documentation stages, including AI Architecture and MVP Implementation, and the open gates.
- [Backend source-of-truth pins](../10-backend-implementation/source-of-truth/README.md) — pinned Backend sources, recorded decision statuses and the WP-M0-01 approval ledger.
- [Decision status policy](decision-status.md) — proposed vocabulary and approval rules.
- [Architecture decisions](adr/README.md) — ADR index, template, and proposed monorepo decision.
- [Traceability](traceability/README.md) — source → requirement → architecture → tests, preserving unknowns.
- [Ownership model](ownership-model.md) — proposed roles and provisional GitHub admin fallback.

## Timeline and source precedence
The discovery/BA/SD package history includes conditional baselines through 2026-10-25. The AI foundation records later founder direction (2026-11-01 and 2026-11-02) to expand first-delivery document coverage and include a small search slice. Later scope direction must be documented with impact, **not silently substituted into old baselines**.

The [MVP Implementation Roadmap v1.0](../08-mvp-implementation/README.md) (working implementation plan, 2026-11-06) records the latest documented founder direction for the current MVP:

- **Document Intelligence / Document Agent:** starts with Commercial Invoice and Packing List review and comparison, then qualifies additional document families progressively.
- **Marketplace Browse-Only:** synthetic/demo catalog records derived only from permitted trade-data sources.
- **Excluded from the current MVP:** intelligent Search, chatbot/RAG and autonomous Agentic Workflow.

For the current MVP, this **supersedes the November 1–2 limited-search direction**. The earlier direction stays in the timeline and in the original sources unchanged. The sourcing journey (RJ-01) and the trade-execution journey (RJ-02) remain independently usable business journeys.

This is documented direction and a working plan. It is not approval of requirements, architecture, AI models or providers, an implementation or production functionality. The imported AI Architecture is a functional baseline candidate for review. The AI Architecture phase was deferred at the 2026-11-02 intake, and a later documentation upload was imported in stages 17–20.

No customer names, access credentials, raw customer documents or externally restricted evidence should be imported without documented rights. Approval and build/release gates are separate decisions.

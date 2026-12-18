<img src="../.github/assets/header-docs.png" alt="Globiq Documentation Hub" width="100%">

# Globiq documentation hub

Documentation must preserve source precedence, evidence status and traceability. **Do not confuse a conditional analysis baseline, an architecture candidate or a working plan with an approved implementation specification.**

| Directory | Intended content |
| --- | --- |
| [`00-governance/`](00-governance/README.md) | Source register, precedence, change control and future ADRs |
| [`01-product-discovery/`](01-product-discovery/README.md) | Discovery research and conditional handoffs |
| [`02-business-analysis/`](02-business-analysis/README.md) | BA records, requirements and decision provenance |
| [`03-system-design/`](03-system-design/README.md) | SD-00–SD-09, diagrams and design exploration |
| [`04-ai-architecture/`](04-ai-architecture/README.md) | AI foundation, functional baseline candidate, NLP/OCR workstream reports and evaluations |
| `05-contracts/` | Reviewed integration/interface designs |
| `06-quality/` | Quality strategy, acceptance evidence and evaluation plans |
| `07-operations/` | Deployment, monitoring and operational controls |
| [`08-mvp-implementation/`](08-mvp-implementation/README.md) | MVP Implementation Roadmap v1.0 (working plan), role handoffs and release gates |
| [`09-backend-architecture/`](09-backend-architecture/README.md) | Backend Architecture package v0.1 (conditional; not production validated) |
| [`10-backend-implementation/`](10-backend-implementation/README.md) | Backend Implementation Plan v1.0 (accepted as the implementation planning baseline, ledger L-023; amended by A1 and A2); implemented only as a synthetic engineering slice. Status authority: the [approval ledger](10-backend-implementation/source-of-truth/APPROVAL_LEDGER.md). The imported plan files keep their original "as imported" statuses |
| `90-legacy-baselines/` | Historical immutable approved-to-share material |

## Source indexes

| Area | Source index | Migration status |
| --- | --- | --- |
| Product Discovery | [SOURCE_INDEX](01-product-discovery/SOURCE_INDEX.md) | [MIGRATION_STATUS](01-product-discovery/MIGRATION_STATUS.md) |
| Business Analysis | [SOURCE_INDEX](02-business-analysis/SOURCE_INDEX.md) | [MIGRATION_STATUS](02-business-analysis/MIGRATION_STATUS.md) |
| System Design | [SOURCE_INDEX](03-system-design/SOURCE_INDEX.md) | [MIGRATION_STATUS](03-system-design/MIGRATION_STATUS.md) |
| AI Architecture | [SOURCE_INDEX](04-ai-architecture/SOURCE_INDEX.md) | [MIGRATION_STATUS](04-ai-architecture/MIGRATION_STATUS.md) |
| MVP Implementation | [SOURCE_INDEX](08-mvp-implementation/SOURCE_INDEX.md) | [MIGRATION_STATUS](08-mvp-implementation/MIGRATION_STATUS.md) |
| Backend Architecture | [SOURCE_INDEX](09-backend-architecture/SOURCE_INDEX.md) | [MIGRATION_STATUS](09-backend-architecture/MIGRATION_STATUS.md) |
| Backend Implementation Plan | [SOURCE_INDEX](10-backend-implementation/SOURCE_INDEX.md) | [MIGRATION_STATUS](10-backend-implementation/MIGRATION_STATUS.md) |

**Migration status:** the first five documentation areas were imported with their original versions and statuses preserved and merged into `main` through PR #1. Backend Architecture (all 459 original files) was merged into `main` through PR #2 and remains `CONSOLIDATED / CONDITIONAL / NOT PRODUCTION VALIDATED`. The Backend Implementation Plan v1.0 (all 161 original files) was merged into `main` through PR #3 (merge commit `8805d7c`). It is a final planning candidate with founder acceptance pending, and it is not implemented. Its first Work Package, WP-M0-01, adds the [Backend source-of-truth pins](10-backend-implementation/source-of-truth/README.md). See the [source register](00-governance/source-register.md), the historical [migration closeout (2026-11-23)](00-governance/source-migration-closeout-2026-11-23.md) and the [post-push verification record (2026-11-24)](00-governance/documentation-post-push-verification-2026-11-24.md).

An imported file is not an approval. Confidentiality, licensing, engineering readiness and formal approval gates remain open. Prioritize inventory, versions and SHA-256 provenance; never silently overwrite historical decisions.

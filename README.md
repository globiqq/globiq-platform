# Globiq
**AI-Powered Global Trade Platform**

> Connecting Global Trade. Empowering Smarter Decisions.

Globiq is a proposed B2B global-trade platform designed to help exporters, importers, and authorized trade stakeholders discover opportunities, organize trade cases, review trade documents, and make better-informed decisions. AI assists with interpreting information and identifying possible inconsistencies; authorized humans retain responsibility for consequential commercial, banking, customs, and regulatory decisions.

## Project status

**Engineering foundation / documentation baseline — not production-ready.** Source documentation for Product Discovery, Business Analysis, System Design, AI Architecture and the MVP Implementation Roadmap is imported on the draft foundation pull-request branch with its original versions and approval statuses preserved; it is **not merged into `main`**. The architecture and development conventions below are proposals to be reviewed against those sources. No accuracy, customer-validation, deployment, or integration claims are implied by this README.

## Current MVP direction (documented founder direction — working plan)

The latest documented direction is the [MVP Implementation Roadmap v1.0](docs/08-mvp-implementation/README.md) (working implementation plan, 2026-11-06). It guides engineering planning; it is **not** evidence that any capability is implemented, tested, validated with customers, or production-ready.

1. **Document Intelligence / Document Agent (core flow):** the first vertical slice is review and comparison of a **Commercial Invoice and Packing List** inside a private, authorized trade case: AI-extracted field candidates with source evidence, human review, document versioning and linking, qualified comparison and findings. Additional document families (15 targeted families) are **qualified progressively**, per type or subtype; no family is treated as supported until it is qualified.
2. **Marketplace — Browse-Only:** list and detail browsing of clearly labeled **synthetic/demo** supplier and product records derived from permitted trade-data analysis. No real supplier claims.

**Not in the current MVP plan:** Search (intelligent or keyword), chatbot/RAG, and autonomous Agentic Workflow, as well as external bank/customs filing, compliance certification and real supplier transactions.

Implementation is **synthetic-first**: real customer documents and processing by external OCR/LLM providers require separate rights, permissions and approval. The Marketplace and trade-document capabilities are independent; any handoff between them must be explicit and appropriately authorized, and trade-document review must not require prior use of the Marketplace.

## Proposed engineering direction

- **Repository:** one public monorepo, with clear ownership and reviewed changes.
- **Backend:** domain-oriented modular core; logical modules are not automatically independently deployed microservices.
- **AI processing:** replaceable OCR/NLP/extraction adapters, deterministic checks where suitable, source-linked findings, explicit unknown/ambiguous states, and human review.
- **Deployment:** start from the simplest viable topology and evaluate background workers or separate AI processing only when operational evidence justifies them.
- **Controls:** organization/tenant isolation, least-privilege authorization, auditability, data minimization, versioned rules and evidence, and security checks independent of model output.

Technology choices and precise service boundaries are **not yet finalized**.

## Proposed repository layout

The folders below describe the **target scaffold**; they are introduced incrementally and may not exist on the default branch yet.

```text
globiq-platform/
├── apps/            # User-facing applications and core backend
├── services/        # Separately executable workers if justified
├── packages/        # Shared contracts and carefully scoped reusable code
├── infra/           # Local development and deployment configuration
├── tests/           # Integration, E2E, architecture, security, AI evaluation
├── experiments/     # Research code; not production behavior
├── docs/            # Source registers, analysis, decisions, design, runbooks
├── scripts/         # Engineering automation
└── .github/         # Pull request conventions and CI workflows
```

## Documentation governance

Source documents have distinct statuses: **Draft**, **Conditional Baseline**, **Founder Direction**, **Proposed Design**, and **Validated/Approved**. A conditional business-analysis baseline or a design diagram is not automatic permission to implement a policy or launch a pilot. Historical decisions are preserved; subsequent changes use traceable decision records and impact analysis.

Earlier founder direction (November 1–2, 2026) broadened first-delivery document coverage and included a small search slice. For the current MVP, that search slice is superseded by the Browse-Only Marketplace recorded in the MVP roadmap's decision trace. Neither change retroactively rewrites earlier sources: Discovery, Business Analysis, System Design and AI Architecture documents are preserved as imported and may still describe Search or bounded pilots. The imported AI Architecture is a functional baseline **candidate for review**, not a production-approved architecture.

## Engineering workflow

1. Create a short-lived branch from `main` (for example `feat/document-review`, `fix/authorization-check`, or `docs/architecture-decision`).
2. Keep changes focused; include tests and updated documentation as appropriate.
3. Open a pull request. Review domain boundaries, data rights, authorization, and failure behavior.
4. Merge only after required review and available checks; do not interpret an unimplemented or skipped check as passing.
5. Keep secrets, personal information, real customer documents, large model artifacts, and unapproved/licensed datasets out of Git history.

## Safety and scope

AI-produced fields, recommendations, and confidence scores are **candidate information**, not evidence of legal compliance, certificate authenticity, physical inspection, bank acceptance, or customs clearance. Any sensitive action or data transfer must follow an independently enforced authorization path. Synthetic/demo data must be labeled as such.

## Collaboration

This is currently a **public GitHub repository**. Public visibility means committed repository contents are readable by anyone; it does not authorize publishing customer documents, personal data, credentials, confidential notes, or unapproved/licensed datasets. Those remain subject to the privacy, authorization, and data-rights controls described here. Team access, code ownership, branch protections, CI capabilities, and release gates are managed separately and must be verified against the active GitHub settings.

For how to propose changes, see [CONTRIBUTING.md](CONTRIBUTING.md). For vulnerability disclosure, see [SECURITY.md](SECURITY.md). For architecture decisions and source provenance, start at the [Governance hub](docs/00-governance/README.md).

---

**Repository state:** foundation in progress. Source documentation is imported on the draft pull-request branch and is not merged into `main`; see the [documentation hub](docs/README.md). Executable application code and CI/CD are tracked as separate work; their presence is not assumed.

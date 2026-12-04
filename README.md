<div align="center">

<img src=".github/assets/banner.jpg" alt="Globiq, AI-Powered Global Trade Platform: simplifying import/export documentation and trade intelligence" width="100%">

<img src=".github/assets/badge-stage.svg" alt="Stage: engineering foundation">
<img src=".github/assets/badge-production.svg" alt="Production: not ready">
<img src=".github/assets/badge-focus.svg" alt="MVP focus: document intelligence">
<img src=".github/assets/badge-data.svg" alt="Data: synthetic-first">

# Globiq

**AI-Powered Global Trade Platform**

*Connecting Global Trade. Empowering Smarter Decisions.*

[Status](#project-status) &nbsp;•&nbsp;
[MVP direction](#current-mvp-direction) &nbsp;•&nbsp;
[Engineering](#proposed-engineering-direction) &nbsp;•&nbsp;
[Repository](#proposed-repository-layout) &nbsp;•&nbsp;
[Workflow](#engineering-workflow) &nbsp;•&nbsp;
[Documentation](docs/README.md)

</div>

<img src=".github/assets/divider.svg" alt="" width="100%">

Globiq is a proposed B2B global-trade platform designed to help exporters, importers, and authorized trade stakeholders discover opportunities, organize trade cases, review trade documents, and make better-informed decisions. AI assists with interpreting information and identifying possible inconsistencies; authorized humans retain responsibility for consequential commercial, banking, customs, and regulatory decisions.

## Project status

> [!IMPORTANT]
> **Engineering foundation / documentation baseline — not production-ready.**

Source documentation for Product Discovery, Business Analysis, System Design, AI Architecture and the MVP Implementation Roadmap is imported with its original versions and approval statuses preserved and merged into `main` (see the [documentation hub](docs/README.md)). The architecture and development conventions below are proposals to be reviewed against those sources. No accuracy, customer-validation, deployment, or integration claims are implied by this README.

## Current MVP direction

*Documented founder direction — working plan.*

The latest documented direction is the [MVP Implementation Roadmap v1.0](docs/08-mvp-implementation/README.md) (working implementation plan, 2026-11-06). It guides engineering planning; it is **not** evidence that any capability is implemented, tested, validated with customers, or production-ready.

<table>
<tr>
<th width="50%">📄 Document Intelligence<br><sub>Document Agent — core flow</sub></th>
<th width="50%">🌍 Marketplace<br><sub>Browse-Only</sub></th>
</tr>
<tr valign="top">
<td>

The first vertical slice is review and comparison of a **Commercial Invoice and Packing List** inside a private, authorized trade case: AI-extracted field candidates with source evidence, human review, document versioning and linking, qualified comparison and findings.

Additional document families (15 targeted families) are **qualified progressively**, per type or subtype; no family is treated as supported until it is qualified.

</td>
<td>

List and detail browsing of clearly labeled **synthetic/demo** supplier and product records derived from permitted trade-data analysis.

No real supplier claims.

</td>
</tr>
</table>

### Planned core flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#FCF8EC","primaryTextColor":"#701126","primaryBorderColor":"#C4A57E","lineColor":"#7A8F4E","fontFamily":"Georgia, serif"}}}%%
flowchart LR
    A([Private, authorized<br>trade case]) --> B[Commercial Invoice<br>+ Packing List]
    B --> C[AI field candidates<br>with source evidence]
    C --> D{{Human review}}
    D --> E[Versioning<br>and linking]
    E --> F([Qualified comparison<br>and findings])

    classDef burgundy fill:#701126,stroke:#701126,color:#FCF8EC
    classDef olive fill:#4A5A2A,stroke:#4A5A2A,color:#FCF8EC
    classDef beige fill:#C4A57E,stroke:#C4A57E,color:#2B1A10
    class A,F burgundy
    class D olive
    class B,E beige
```

**Not in the current MVP plan:** Search (intelligent or keyword), chatbot/RAG, and autonomous Agentic Workflow, as well as external bank/customs filing, compliance certification and real supplier transactions.

Implementation is **synthetic-first**: real customer documents and processing by external OCR/LLM providers require separate rights, permissions and approval. The Marketplace and trade-document capabilities are independent; any handoff between them must be explicit and appropriately authorized, and trade-document review must not require prior use of the Marketplace.

<img src=".github/assets/divider.svg" alt="" width="100%">

## Proposed engineering direction

| Area | Direction |
| --- | --- |
| **Repository** | One public monorepo, with clear ownership and reviewed changes. |
| **Backend** | Domain-oriented modular core; logical modules are not automatically independently deployed microservices. |
| **AI processing** | Replaceable OCR/NLP/extraction adapters, deterministic checks where suitable, source-linked findings, explicit unknown/ambiguous states, and human review. |
| **Deployment** | Start from the simplest viable topology and evaluate background workers or separate AI processing only when operational evidence justifies them. |
| **Controls** | Organization/tenant isolation, least-privilege authorization, auditability, data minimization, versioned rules and evidence, and security checks independent of model output. |

Technology choices and precise service boundaries are **not yet finalized**.

## Proposed repository layout

The folders below describe the **target scaffold**; they are introduced incrementally and may not exist on the default branch yet.

| Folder | Purpose |
| --- | --- |
| [`apps/`](apps/README.md) | User-facing applications and core backend |
| [`services/`](services/README.md) | Separately executable workers if justified |
| [`packages/`](packages/README.md) | Shared contracts and carefully scoped reusable code |
| [`infra/`](infra/README.md) | Local development and deployment configuration |
| [`tests/`](tests/README.md) | Integration, E2E, architecture, security, AI evaluation |
| [`experiments/`](experiments/README.md) | Research code; not production behavior |
| [`docs/`](docs/README.md) | Source registers, analysis, decisions, design, runbooks |
| [`scripts/`](scripts/README.md) | Engineering automation |
| [`.github/`](.github/COLLABORATION.md) | Pull request conventions and CI workflows |

## Documentation governance

Source documents have distinct statuses: **Draft**, **Conditional Baseline**, **Founder Direction**, **Proposed Design**, and **Validated/Approved**. A conditional business-analysis baseline or a design diagram is not automatic permission to implement a policy or launch a pilot. Historical decisions are preserved; subsequent changes use traceable decision records and impact analysis.

<details>
<summary><b>How earlier founder direction relates to the current MVP</b></summary>
<br>

Earlier founder direction (November 1–2, 2026) broadened first-delivery document coverage and included a small search slice. For the current MVP, that search slice is superseded by the Browse-Only Marketplace recorded in the MVP roadmap's decision trace. Neither change retroactively rewrites earlier sources: Discovery, Business Analysis, System Design and AI Architecture documents are preserved as imported and may still describe Search or bounded pilots. The imported AI Architecture is a functional baseline **candidate for review**, not a production-approved architecture.

</details>

## Engineering workflow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#FCF8EC","primaryTextColor":"#701126","primaryBorderColor":"#C4A57E","lineColor":"#7A8F4E","fontFamily":"Georgia, serif"}}}%%
flowchart LR
    A[Short-lived branch<br>from main] --> B[Focused changes,<br>tests and docs]
    B --> C[Pull request<br>and review]
    C --> D([Merge after required<br>review and checks])

    classDef burgundy fill:#701126,stroke:#701126,color:#FCF8EC
    classDef olive fill:#4A5A2A,stroke:#4A5A2A,color:#FCF8EC
    class D burgundy
    class C olive
```

1. Create a short-lived branch from `main` (for example `feat/document-review`, `fix/authorization-check`, or `docs/architecture-decision`).
2. Keep changes focused; include tests and updated documentation as appropriate.
3. Open a pull request. Review domain boundaries, data rights, authorization, and failure behavior.
4. Merge only after required review and available checks; do not interpret an unimplemented or skipped check as passing.
5. Keep secrets, personal information, real customer documents, large model artifacts, and unapproved/licensed datasets out of Git history.

## Safety and scope

> [!WARNING]
> AI-produced fields, recommendations, and confidence scores are **candidate information**, not evidence of legal compliance, certificate authenticity, physical inspection, bank acceptance, or customs clearance. Any sensitive action or data transfer must follow an independently enforced authorization path. Synthetic/demo data must be labeled as such.

## Collaboration

This is currently a **public GitHub repository**. Public visibility means committed repository contents are readable by anyone; it does not authorize publishing customer documents, personal data, credentials, confidential notes, or unapproved/licensed datasets. Those remain subject to the privacy, authorization, and data-rights controls described here. Team access, code ownership, branch protections, CI capabilities, and release gates are managed separately and must be verified against the active GitHub settings.

| Need | Go to |
| --- | --- |
| 🤝 Propose changes | [CONTRIBUTING.md](CONTRIBUTING.md) |
| 🔒 Report a vulnerability | [SECURITY.md](SECURITY.md) |
| 🏛️ Architecture decisions and source provenance | [Governance hub](docs/00-governance/README.md) |
| 🎨 Brand colors and assets | [Brand guide](.github/BRAND.md) |

<img src=".github/assets/divider.svg" alt="" width="100%">

<div align="center">

<img src=".github/assets/teaser.webp" alt="Arabic teaser: beyond borders, a new story begins. Stay tuned." width="480">

<br><br>

<p dir="rtl"><b>ما وراء الحدود… تبدأ حكاية جديدة.</b></p>

*Beyond borders, a new story begins.*

<br>

<img src=".github/assets/logo.png" alt="Globiq logo: Global Trade. Simplified." width="220">

<sub><b>Repository state:</b> foundation in progress. Source documentation is merged into <code>main</code>; see the <a href="docs/README.md">documentation hub</a>. Executable application code and CI/CD are tracked as separate work; their presence is not assumed.</sub>

</div>

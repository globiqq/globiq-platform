# 18 — Handoff by Engineering Responsibility

| Role | What receives from Stage6 | Expected next review/evidence |
|---|---|---|
| **Founder / Backend** | 41 logical operation registry, rights/role guards, consistency boundaries, API read projections, errors and audit; business authority gates | Decide semantic command scope, coordinate trade rule/close authority, confirm Module owners; Stage7 candidate evaluation |
| **Ragab / AI & Data** | Extraction request/result schemas, exact attempt/version identity, evidence unavailable semantics, catalog release proposal and rights manifest | Produce representative permitted synthetic fixtures, field applicability/processing states, source lineage, provider/consumer contract assertions |
| **Mostafa / Frontend** | User journeys, read projections, status taxonomy, safe errors, viewer lifecycle-only schema | Review UI states, form revision/idempotency flow, client compatibility, no forbidden data keys, accessibility in error/unknown states |
| **Aya / QA** | Contract test register, negative and race scenarios, JSON fixtures, golden-path acceptance oracles | Implement/execute tests against actual code; keep pass/fail evidence separate from static schema QA |
| **Samar / DevOps** | Candidate attempt statuses/observability, secrets, storage-reference boundaries, review/hold audit and release gates | Test reproducible staging, secure secret access, object lease isolation, redacted telemetry, retries and rollback after Stage7 tech choices |

## Named interfaces for cross-role signoff
- `FE–BE`: Founder + Mostafa + Aya review projection/error states.
- `BE–AI`: Founder + Ragab + Aya review extraction/evidence/attempt reconciliation.
- `AI Catalog–BE–FE`: Ragab + Founder + Mostafa + Aya review synthetic labels/source rights.
- `Reliance/Audit`: Founder + Aya + Samar (operability), competent rights authority where applicable.
- `Commercial Rule / Finding Closure`: Founder + qualified trade decision owner; no pretending tech team owns legal/business authority.

## No implication of deployment
Readme/scaffold on GitHub main; architecture and documentation currently conditional. This handoff is a design package. It is not a signed customer pilot or code implementation milestone.

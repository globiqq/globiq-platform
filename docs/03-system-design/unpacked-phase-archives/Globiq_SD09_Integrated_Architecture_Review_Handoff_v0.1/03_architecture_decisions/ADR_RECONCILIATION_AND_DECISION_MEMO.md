# SD09 Architecture Decision & Founder Decision Memo

## What has been agreed
The user explicitly agreed in conversation to use **O2 Modular Monolith as SD04/SD09 exploration baseline**, with **O3 Hybrid** for potentially separable AI/document workers and **O4 Full Microservices** as evolutionary candidate if validated. This is a **planning decision only**.

## What has NOT been agreed
No production solution option SP-A/B/C/D, first commercial segment/lane/jurisdiction, technology stack, cloud provider, dedicated AI service, data store, message queue, actual database/schema/service extraction, SLO/RTO/RPO, operating budget or production architecture approval. SD03 ADR-001 and SD08 ADR-004 remain candidate records (the older ADR wording “not accepted” refers to formal architecture acceptance, not to the user's exploration preference).

## Decision hierarchy
1. **Business**: Founder & competent domain owner choose scope, permissions and commercial interventions under BA09 Lane B requirements.
2. **Architecture**: System Architect + technical role reviewers document ADR and measurable non-compensatory tests for the selected bounded capability.
3. **Security/data**: Competent rights holder and independent reviewer establish rights and oracle; no auto-approval via internal technical docs.
4. **Build authorization**: Separate explicit signed go/no-go; only for individually scoped activities.

## Candidate ADR outcomes
- ADR-001: `EXPLORATION_DIRECTION_NOTED; FORMAL_IMPLEMENTATION_ACCEPTANCE_PENDING`.
- ADR-003: Candidate rights/security seam from SD07 — business legal grants and enforcement tests pending.
- ADR-004: Candidate deployment/operability path from SD08 — no cloud/region or actual SLO decided.

## Decision requests for founder (not blocking Lane A research)
Choose first customer/segment/jurisdiction, RJ track and SP alternative or explicitly maintain a test-only research slice. Nominate real domain/rights/oracle owners; approve budget ceiling only after options with comparable figures exist. Record these outside SD09 as new scoped approvals when ready.

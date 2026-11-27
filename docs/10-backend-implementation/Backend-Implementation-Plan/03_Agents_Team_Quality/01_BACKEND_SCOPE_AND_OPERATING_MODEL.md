# Backend-only operating model

## 1. In scope
Backend Domain-Modular Core and its code, domain security policy enforcement, HTTP/API DTOs and ports, DB/schema/migrations/transactions, versioned Document/Review/Link/Compare/Finding/Hold workflows, idempotency/audit, Backend-owned worker intent/outbox, private storage adapters, synthetic marketplace catalog ingestion/qualification/read APIs, Backend test harness, CI and Backend recovery/telemetry. 12 logical blocks and 41 operations from Stages 5–6 are **not** automatically separate services/endpoints. PostgreSQL and Django/DRF remain candidates, not selections. No product coding until Stage12.4 accepted.

## 2. Integration boundaries only — *not* full FE/AI system implementation
- **Ragab AI/Data:** extraction/evidence candidate contract, source-linked synthetic fixtures, offline model eval summary, marketplace synthetic dataset provenance and data handoff. Backend owns accepted candidate storage, rules, state transitions, disclosure and API effects. No Backend plan to design or train the complete AI model.
- **Mostafa FE:** Backend contract consumer acceptance, minimal Viewer/redaction/status display handshake and compatibility verification; FE page design and UI implementation belong to FE plan.
- **Samar DevOps:** Backend-specific local/staging DB, private storage, CI, secrets, telemetry, recovery. No end-to-end corporate infrastructure/cloud procurement plan.
- **Aya QA:** Backend/product contract, isolation, security, integration and failure oracles and evidence; independent from coding agent.
- **Trade/legal/rightsholders:** out-of-code authority for real data, rule publication, closure, recovery and marketplace source rights; no agent may decide.

## 3. Decision separation
Founder/Backend Lead owns implementation priorities and architecture gates, but founder authoring a high-risk change cannot be its **independent human reviewer**. Require second eligible human (QA + relevant competent reviewer); if unavailable, `REVIEW_BLOCKED`—not a simulated AI 'approval'. Agent review is supplementary only. Technical lead may propose routine library choices within approved envelope; any architecture topology/framework, protected rights, provider egress or license change is escalated.

## 4. Allowed increments
Follow Stage12.1 A–D; Stage12.2 M0–M7 ordering, 53 WPs and 124 main-path dependencies (134 total including 10 policy-gated links). `WP-G-01..09` are authority/rights gates, **not regular feature tasks**. Skeleton or synthetic-only guarded code is permitted only after final plan approval, with default deny and separate release decision. Gate crossing requires signed evidence and rights.

## 5. States
`PLANNED`, `READY`, `IN_PROGRESS`, `IMPLEMENTED_NOT_TESTED`, `TESTED_REFERENCE_ONLY`, `TESTED_PRODUCT`, `REVIEW_PENDING`, `CHANGES_REQUESTED`, `BLOCKED_POLICY`, `BLOCKED_ENV`, `ACCEPTED_TASK`, `CLOSED_WITH_EVIDENCE`. No transitions directly from `IMPLEMENTED`/agent claim to `ACCEPTED`. `ACCEPTED_TASK` != architecture acceptance or external release.

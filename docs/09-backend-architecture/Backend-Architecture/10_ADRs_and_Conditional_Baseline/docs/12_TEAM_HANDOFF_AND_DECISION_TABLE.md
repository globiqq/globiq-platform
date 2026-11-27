# 12 — Cross-functional review and blocking decisions

| Role | Accountable deliverable | Signoff gate |
|---|---|---|
| Founder / Backend | Domain design, authorization, transactions, ports, policy decision trace, framework A/B | Cannot mark ADR accepted without runtime evidence |
| Aya / QA | Trace 80 tests to actual backend; P0 tenant/maker/holds/replay tests, evidence logs | Cannot sign off security with schema-only tests |
| Ragab / AI/Data | Source-bound extraction, synthetic fixtures, field quality, no approval authority | Cannot claim OCR accuracy with mocked result |
| Mostafa / Frontend | Safe viewer/role projections, pending/held/stale/unknown UX, contract evolution | Cannot hide forbidden detail only via UI |
| Samar / DevOps | Isolated PostgreSQL/private storage/job test environment, restore and telemetry drill | Cannot promise RTO/RPO without actual drill |
| Qualified business/rightsholder | Review access confidentiality, rule-publisher/finding-closer authority, data/provider rights | Release blocking until signed |

All names here are *planned team responsibilities from source roadmaps*, not evidence of actual implementation or delegated legal authority.

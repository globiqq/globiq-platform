# 11 — Lifecycle Cost, Sizing and Trade-off Ledger

## Do NOT invent hosting/OCR/API costs or SLA today
No real case volumes, P95 pages, provider quotas, actual hosting bids, OCR success rate, review effort, retry distribution, storage retention, egress country, or approved cloud region are established. Therefore numerical instance sizes, monthly bills, p95 SLO, RPO and RTO are **TBD**.

## Cost components to gather
- Fixed: DB/service subscription, CI, domain/TLS, observability minimum, worker idle costs.
- Variable: cases × versions × pages × OCR/token/unit price × attempts; DB/object storage bytes × retention, requests, egress, cache, mail, backup copies.
- Labor: review minutes × qualified cases, manual correction, false positives, support/incident work, vendor compliance and recovery tests.
- Change cost: schema migrations, cross-service versioning, security review and deployment/rollback overhead.

## Symbolic formulas
`versions_per_day = cases_per_day * document_versions_per_case`
`pages_per_day = versions_per_day * pages_per_version`
`attempts = versions_per_day * attempts_per_version`
`variable_processing_cost = processed_pages * provider_cost_per_page + token_count * provider_cost_per_token + retries * marginal_retry_cost`
`cost_per_qualified_case = (compute + DB + blob + egress + observability + processing + review + support) / successfully_qualified_cases`.

### Comparison without false precision
- **Modular core:** lower service-to-service ops and coordination, potential larger failure domain.
- **Worker:** extra deploy but protects interactive API from CPU/provider stalls.
- **Microservices:** high recurring coordination/monitoring/distributed consistency for unknown gain.
- **Managed DB/object:** higher unit price possibly, lower operations; self-managed may have hidden staff/backups/security burden.
- **External OCR:** variable spend and data rights; local OCR may shift GPU/CPU quality/maintenance burden. Decide from measured quality+cost and permission.

## Measurements required before Stage8/Stage10 freeze
At least synthetic replay profiles LP-01..LP-07: upload size/p95, pages/document, simultaneous reviewers, extraction duration, retries/429/timeout, backlog age, version-race rate, read p95/p99, index plans, backup restore, cost attribution. Numeric acceptance targets to be set by accountable owner using evidence, not invented here.

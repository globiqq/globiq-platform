# 14 — Secure Delivery, Changes, Rollback and Operational Hygiene

## Deployment candidate
Start reproducible smallest viable Synthetic environment. Core API/DB/private file store + optional separate worker process after Stage7 spikes; no Kubernetes/cloud region/managed provider selected. No external production customer data or provider egress until rights qualification.

## Minimum environment boundaries (proposed)
- Local synthetic dev: seeded fictional PDFs/records, no real secrets/customer data in git, independent per-developer credentials.
- Restricted staging: test isolation, synthetic fixtures, protected test identities, deploy gates, backup-restore sandbox, no unapproved external actions.
- Real pilot (BLOCKED): distinct explicit customer consent/rights, retention/geography/provider and reviewer confidentiality decisions, accepted threat/QA/recovery gates.

## Release checkpoints
1. Source/ADR/contract change review and trace to Stage6 logical operation + Stage4 invariant.
2. Dependence/dependency scanning, commit secret checking, test fixture source-right audit.
3. Schema migration dry-run and rollback/forward-fix strategy for immutable references/hold/audit; non-destructive compatibility window.
4. Contract/schema and field-level authorization negative test; adversarial source injection fixture.
5. P0 transaction, concurrency, worker crash and recovery probes; tests must have execution evidence.
6. Deployment with operator visibility, safe rollout and rollback conditions. Rollback must not revert a recorded human decision or erase historical audit.
7. Operational checks: backups current, scoped secrets, dashboards/alerts, incident contacts, cost ceiling `TBD`.

## Risky changes
- **Policy/rights updates:** new accepted rule version + effect-time checks; no silent compatibility grant.
- **AI pipeline update:** distinct pipeline version; existing ReviewEvents not auto-modified; evaluate against synthetic fixture oracle.
- **DB migration:** no in-place rewrite of DocumentVersion history; foreign-key/tenant consistency verified on migration.
- **Worker deployment:** drain/lease strategy and idempotent replay; do not turn in-flight results into approvals.
- **Catalog demo release:** immutable release pointer, qualified rights, reversible to last eligible release; no mixed old/new data.

## Physical readiness
Runbook references and CI design are **not evidence** of existing deployed controls. Cloud/IaC/monitoring vendor, RTO/RPO targets, incident owner rotation and environment baselines remain undecided.

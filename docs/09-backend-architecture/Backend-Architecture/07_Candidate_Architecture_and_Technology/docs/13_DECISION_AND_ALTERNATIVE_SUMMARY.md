# 13 — Decisions, Rejected Alternatives, Confidence, Reopen Criteria

**All Stage7 choices below are RECOMMENDED/CONDITIONAL, not Founder ACCEPTED.** See `registers/TECHNOLOGY_DECISION_MATRIX.csv` and ADR candidates.

| Design issue | Candidate recommendation | Not now | Reopen if |
|---|---|---|---|
| Core topology | Domain-modular monolith with 12 logical responsibility blocks | 12 independent microservices, giant CRUD | multiple teams/capacity/security boundaries empirically justify split |
| Backend language/framework | Django/DRF lead + FastAPI comparison spike | freeze framework immediately | team skill, performance, security test or deployment evidence favors challenger |
| Primary state persistence | PostgreSQL relational | document-only primary state or tenant DB per org | regulatory isolation, query scaling, migration costs show need |
| Tenant isolation | app-layer strict scope, optional tested RLS | RLS as sole security check | verified RLS and pooling controls; customer isolation rules |
| File bytes | private S3-compatible object adapter | public bucket, raw files in audit | rights or revocation needs demand stronger storage controls |
| FE boundary | HTTPS JSON + explicit command/query DTO | direct FE→AI or raw data store | compatible client/transport requirements change |
| Internal modules | explicit in-process ports | RPC for all internal calls | independent deploy necessity |
| OCR/AI | separate worker port, eventual separate process when warranted | heavy OCR on request thread, AI decisions | measurement and rights justify deployment split |
| Durable job | DB outbox/lease spike first | mandatory Kafka/Celery upfront | backlog/reliability evidence warrants broker |
| Auth | secure web session candidate; OIDC if qualified | hand-rolled crypto or role in client | enterprise SSO/MFA and real-pilot security requirements |
| Rule engine | deterministic versioned rules + explicit qualification | generic LLM trade-compliance rule authority | validated rule complexity requires change |
| Viewer data | allowlisted lifecycle-only projection | hide full JSON in CSS | D1 policy change by founder |
| Search/cache | no search service, no generic cache upfront | Elasticsearch/Redis preinstall | actual validated scope & metrics justify |
| Cloud | smallest viable reproducible deployment later | Kubernetes/multi-region now | RTO/RPO, data residency, availability needs |

## Non-compensatory failure
Even best architecture loses candidacy if it leaks cross-tenant data, allows Maker self-approval, reuses stale rights, invents AI source evidence, mutates past ComparisonRun, silently auto re-checks, or deploys real customer documents to unapproved AI provider.

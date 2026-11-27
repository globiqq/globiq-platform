# 11 — Observability, Redaction and Actionable Alerts

## Three signals, three purposes
- **Domain/audit:** who was permitted to take action, exact version, decision and outcome; required, access controlled, privacy-minimal. This is NOT ordinary debug logging.
- **Operational logs:** events for diagnosis (error class, correlation, attempt, non-sensitive state), structured and redacted.
- **Metrics/traces:** service health and latency, throughput, queues, provider status/cost; bounded low-cardinality labels; safe correlation IDs in traces, not original PDF text.

## Proposed telemetry catalog
| ID | Metric / event | Interpretation | Candidate owner |
|---|---|---|---|
| M01 | `http_request_duration` p50/p95/p99 by route template and status class | Frontend user-path responsiveness | Backend/DevOps |
| M02 | `api_authz_denied_count` by generic reason class | Isolation failure/abuse signal; **not** permission bypass proof | Backend/QA |
| M03 | `protected_transition_attempts{outcome}` | Success vs deny/conflict/unknown | Backend |
| M04 | `mandatory_audit_write_failures` | Missing required audit is P0 incident | Backend/DevOps |
| M05 | `hold_guard_denied_count` + `projection_lag` | Holds gating vs async view lag | Backend/QA |
| M06 | `document_upload_bytes/duration/failures` | Quotas, type/size and object throughput | Backend/DevOps |
| M07 | `object_integrity_mismatch_count` | Blob/db/checksum integrity failures | Backend/DevOps |
| M08 | `job_queue_depth`, `oldest_job_age` | Demand > processing capacity and stalled jobs | Ragab/DevOps |
| M09 | `job_lease_expiry`, `job_retry`, `poison_job_count` | Lost work/duplicate/terminal work | Backend/Ragab |
| M10 | `ai_attempt_duration`, `provider_429`, `provider_unknown` | Provider/adapter degradation | Ragab |
| M11 | `ai_candidate_invalid_schema_count` | Schema drift and hostile/invalid output | Ragab/Aya |
| M12 | `compare_not_run`, `compare_inconclusive` | Domain coverage (not errors by themselves) | Backend/Product |
| M13 | `comparison_stale_current` and `reliance_hold_current` counts (internal restricted) | Need for explicit recheck/review | Backend |
| M14 | `catalog_release_publish_failure` | Demo catalog publication integrity | Backend/Ragab |
| M15 | `backup_age`, `restore_drill_age`, `object_restore_mismatch` | Recovery assurance | Samar/Aya |
| M16 | `tenant_cost_class`, `processed_pages`, `qualified_cases`, `human_review_minutes` | Capacity/financial model without fake budgets | Founder/Ragab |

## Alerting design — severity by impact, not invented thresholds
- **Page P0 immediately (policy candidate):** observed unauthorized cross-tenant disclosure; protected mutation committed without mandatory audit; compromised secret with access evidence; authoritative Hold guard bypass; backup restore integrity failed for active protected records.
- **Urgent P1:** sustained inability to process authorized document requests; pending jobs age beyond *approved* threshold; backup integrity validation fails; provider quota unknown; object integrity mismatch.
- **P2 review:** increased inconclusive extraction, duplicate reports without side effects, catalog demo release unavailable, high reject rate from invalid data.
- Numerical alert thresholds, alert fatigue rules, on-call hours and business-impact severity acceptance are `TBD` pending real measured baselines and team capacity.

## Data minimization / cardinality
Allowed candidate dimensions: operation class, environment, non-sensitive tenant surrogate only where access controlled, status/error class, dependency and release revision. Do NOT attach raw user email, invoice numbers, filenames, shipment contents, bearer tokens, full URL query, provider credentials, source evidence snippets or arbitrary customer name to metrics. High-cardinality IDs belong in restricted correlated logs with retention/rights policy, not metric labels.

## Dashboard views
**Core:** authz denies by class, protected transition failures, health p95/p99. **Jobs/AI:** oldest age/lease/429/unknown. **Integrity:** missing blob, hold/projection lag, audit gaps. **Business operations:** fraction of cases qualified vs held/inconclusive without presenting falsely verified claims. **Cost:** units per qualified case, retries and human effort. Vendor choice remains open; OpenTelemetry schema candidate: https://opentelemetry.io/docs/concepts/semantic-conventions/ and https://opentelemetry.io/docs/specs/semconv/url/ .

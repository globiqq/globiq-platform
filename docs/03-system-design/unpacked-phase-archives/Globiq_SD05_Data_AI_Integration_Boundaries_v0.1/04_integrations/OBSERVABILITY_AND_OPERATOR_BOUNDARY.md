# Telemetry / audit without leakage

## Proposed minimum envelope
Correlation ID, event type, logical Module ID, classification label, security decision code, request actor category, time, policy version and effect-outcome category. Avoid logging raw invoices, prompts, API keys, unrestricted full names or cross-organization object IDs; tokenization/masking are subject to rights and threat review.

**Tracing and Baggage:** OpenTelemetry warns that baggage can propagate to external HTTP headers; sensitive baggage should not be sent to unintended resources. Treat tracing as a distinct disclosure operation and restrict propagation.

## Responsibilities
- Security prevention: policy enforcement at data read and effect dispatch, independent from AI and monitoring.
- Audit: scoped who/what/when/decision and source-version linkage for permitted evidence, historical corrections not edits of truth.
- Observability: technical errors, latency, cost, queue backlogs and failure outcomes for system owners; not a universal dataset of customer trade details.
- Incident response: evidence minimization, access reviews, affected scope, investigation trail and secure escalation; SentinelX is an uncommitted vision.

**Open:** retention schedule, permitted monitoring purposes, processor rights, protected telemetry storage, incident roles, legal hold, alert thresholds and disaster recovery objectives.

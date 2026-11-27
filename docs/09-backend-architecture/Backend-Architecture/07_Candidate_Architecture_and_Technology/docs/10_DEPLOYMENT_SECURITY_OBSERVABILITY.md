# 10 — Deployment, Security and Observability Direction

## Deployment candidate
One backend deployable with stateless request serving and relational DB; optional separate worker instance/process with isolated credentials; private object storage; TLS termination; minimal secrets management. Co-locate in one region for first **synthetic** environment pending rights/geography and latency findings. No final AWS/Azure/GCP/VPS choice, no Kubernetes mandate, no invented high availability target.

**Architecture security boundary:** browser untrusted; application trusted only after authentication and server-side permission checks; worker is separately authenticated with scoped job identity; object storage not public; AI provider external and untrusted; raw trade data external to published synthetic catalog.

## Idempotency & transactional outbox
Use committed intent/outbox records to publish jobs after domain transaction; dispatcher retries with idempotent consumer. Record attempt, correlation, policy and input digest. Unknown remote outcomes require reconciliation before retry. No claim of global exactly-once delivery.

## Authorization & recoverability
- Effect-time checks; no Admin Grant inheritance; D1.26–30 maker/triage holds; D1.31 recommended system guard+independent human triage NOT founder-accepted.
- Audit required for protected mutations, integrity/retention/access rules pending rights decision.
- Backups: test relational state + encrypted object bytes + version/event references together; RPO/RTO deferred to Stage8 measurement and founder ops acceptance.

## Observability candidate
Structured correlation IDs through FE→BE→worker (not raw sensitive content). Record per-route p50/p95/p99 request timings, authz denial classes without revealing object IDs publicly, upload rates, job age/queue depth, extraction attempt duration/failures, provider usage, schema drift, stale/held counts with internal access control, storage and cost per qualified case. Trace sampling and PII scrubbing. OpenTelemetry can be evaluated; vendor/vendor bill not chosen.

## CI and secure delivery candidate
- Reproducible container/local setup after framework selection.
- Static contract fixture validation from S06, architecture import-boundary checks for 12 logical modules, P0 tenant/maker-checker/hold/rights tests.
- Dependency scanning, secrets check, migrations dry-run, restore drill, staging/pilot gating.
- Never consider documentation-integrity checks proof of runtime API behavior.

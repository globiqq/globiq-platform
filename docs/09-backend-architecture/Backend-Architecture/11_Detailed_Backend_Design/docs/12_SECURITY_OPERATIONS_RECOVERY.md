# 12 — Security, observability, rollback and recovery design

## Security controls at each edge
- **Browser to core:** secure session transport, CSRF/XSS handling according to chosen auth, rate limiting and body size bounds; authz at object/property level. No FE direct provider credentials, DB or unrestricted object bytes.
- **Core to DB:** least-privileged role, transaction audit consistency; composite tenant FKs and optional RLS after PostgreSQL/pool tests.
- **Core to object store:** private buckets, integrity digest, quarantine, renewal/revocation policy, read purpose and recipient rights. Reconcile DB↔blob mismatch.
- **Core to worker/provider:** scoped one-version attempt, short-lived least rights, no raw prompt logging, prohibited real customer egress until approved.
- **Core to audit:** minimal append-only decision facts; not a dump of Invoice or PII.
- **Catalog boundary:** derivative publishing rights, visible fictional label, no unqualified real supplier claim.

## Operational signals (names candidate, targets OPEN)
`authz_denied_total{action_class}` (no sensitive IDs), `audit_commit_failure_total`, `protected_operation_unknown_total`, `hold_effective_gate_denials_total`, `hold_projection_lag`, `queue_oldest_job_age`, `worker_retry_exhaustion_total`, `object_digest_mismatch_total`, `cross_tenant_access_denied_total`, `api_latency_p95`, `restore_reconciliation_failures_total`, `catalog_qualified_release_age`. Cardinality must avoid raw user/tenant/source identifiers in public metrics.

## Incident response
- Data exposure: cut off access, revoke relevant service credentials, preserve minimal forensic audit, assess downstream recipient/evidence access, no silent deletion of affected claims.
- Audit failure: stop consequential writes or reconcile `UNKNOWN`; no success without authoritative record.
- Provider 429/outage: delay new extraction, maintain permitted historical read; don't fail unrelated trade cases.
- Hold source outage: deny consequential current-reliance outcomes for affected scope; neutral UI response.
- Malicious PDF/AI prompt injection: quarantine source; model output remains untrusted proposal, no command execution or external action.

## Coordinated backup/restore
Backup DB state + private objects + evidence digests + audit+outbox/jobs; restore in isolated environment, reconcile source content, event lineage, current holds and version references; reauthorize before enabling writes. SQLite smoke restore Stage9 != PostgreSQL PITR / object restore proof. Never release a historical `MATCHED` as currently reliable solely because restored DB lacked newest hold data.

## Environment/control readiness
Synthetic-only fixtures; secrets external to repo; migration/staging/CI per framework selection. Required Stage9 closure: framework A/B, real PostgreSQL tenant/RLS, real object ACL/revocation, worker crash, recovery, representative workload and cost. No numeric SLO, RPO/RTO, retention, paging maximum, retry count or incident staffing level asserted without owner signoff.

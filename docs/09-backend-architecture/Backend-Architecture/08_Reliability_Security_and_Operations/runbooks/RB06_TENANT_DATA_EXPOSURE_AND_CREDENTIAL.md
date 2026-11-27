# RB06 — Cross-Tenant Disclosure / Secret Compromise
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
positive IDOR evidence, exposed key, admin misuse or leaked metrics.

## Immediate containment (minimum privilege)
Immediate containment of affected auth surface, revoke/rotate scoped credentials; do not expose customer IDs in public status.

## Diagnosis / Authorized responders
Backend+Samar bound impact and verify active sessions/tokens, logs and raw data egress; QA independent probes.

## Recovery / Reconciliation
Patch object/property guards, invalidate compromised sessions, verify historical audit/response traces where permission allows.

## Independent verification before reopening
QA reruns P0 cross-tenant/Viewer/BOLA/BOPLA tests and verifies new telemetry redaction.

## Stop/Escalate when
Confirmed exposure triggers accountable owner/rights incident procedures and approved notification, not silent closure.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

# RB07 — Relational + Blob + Audit Restore Drill
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
planned drill window or production recovery need with authorized environment.

## Immediate containment (minimum privilege)
Stop potentially unsafe outgoing jobs, isolate restore target, record recovery point/DB+blob identifiers.

## Diagnosis / Authorized responders
Samar restores DB and objects with approved keys; Backend validates referential + digest + hold + intent + audit.

## Recovery / Reconciliation
Reconcile missing blobs/job unknown; do not re-run human approval or external call as compensation.

## Independent verification before reopening
QA validates exact versions and tenant/hold invariants and records measured RPO/RTO vs approved targets if any.

## Stop/Escalate when
Cannot restore both metadata and objects consistently, unknown keys, or privacy/retention restrictions.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

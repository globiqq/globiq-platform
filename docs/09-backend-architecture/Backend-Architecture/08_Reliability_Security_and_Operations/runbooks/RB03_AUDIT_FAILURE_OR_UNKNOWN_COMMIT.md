# RB03 — Mandatory Audit Failure / Unknown DB Commit
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
audit write failure, timeout after state effect, missing correlation/decision ledger.

## Immediate containment (minimum privilege)
Block protected mutations if audit cannot persist; preserve UNKNOWN state to caller and avoid raw data logging.

## Diagnosis / Authorized responders
Backend inspects transaction boundary and committed idempotency record; do not assume timeout means rollback.

## Recovery / Reconciliation
Reconcile command intent against DB authoritative decision+audit; repair under specifically authorized audited procedure, never forge historical event.

## Independent verification before reopening
Aya verifies exactly one protected effect/decision reference and required audit before reopening.

## Stop/Escalate when
Audit lineage missing or mismatch cannot be safely reconstructed.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

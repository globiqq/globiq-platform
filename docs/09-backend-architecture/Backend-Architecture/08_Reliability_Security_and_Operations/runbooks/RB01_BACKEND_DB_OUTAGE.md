# RB01 — Database / Authoritative Policy Unavailable
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
DB connection/transaction errors; audit/Hold/policy source inaccessible.

## Immediate containment (minimum privilege)
Suspend new protected writes and any read not independently authorizable; do not accept cached permission as approval.

## Diagnosis / Authorized responders
Backend checks safe health; DevOps diagnoses DB/read-only mode, connection exhaustion, storage, failover without authorizing shadow DB.

## Recovery / Reconciliation
Confirm DB authoritative revision, idempotency intents, Holds and required audit; no blindly repeated commits.

## Independent verification before reopening
Aya reruns tenant-denial, hold race, idempotency and fresh authorized reads; record observed recovery time only.

## Stop/Escalate when
Persistent DB failure, audit inconsistency, or rights cannot be verified.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

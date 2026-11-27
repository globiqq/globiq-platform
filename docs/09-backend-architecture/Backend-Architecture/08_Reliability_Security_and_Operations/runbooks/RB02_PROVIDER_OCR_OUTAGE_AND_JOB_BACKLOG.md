# RB02 — OCR Worker / Provider Unavailable
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
oldest_job_age, leases expired, errors/429, ambiguous attempt results.

## Immediate containment (minimum privilege)
Continue protected case reads if independently authorized; mark extraction pending/failed/unknown; throttle new expensive jobs.

## Diagnosis / Authorized responders
Ragab inspects adapter and provider quota/rights; DevOps checks worker CPU/leases; never enable real provider for unauthorized source.

## Recovery / Reconciliation
Reconcile outbox and leases, retry only safe idempotent attempts, quarantine poison jobs, hold unknown remote effects.

## Independent verification before reopening
Aya verifies one candidate result per attempt, exact version digest, no approvals, observed queue age.

## Stop/Escalate when
Unknown remote processing, bill spike, stale grant or wrong-version result.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

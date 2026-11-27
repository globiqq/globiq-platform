# RB05 — Private Document Leak or Checksum Failure
**Status:** PROPOSED RUNBOOK / NOT EXECUTED. **Scope:** Synthetic-first MVP; do not bypass data rights.

## Trigger / Detection
unauthorized blob access, guessed object key, hash mismatch/missing PDF.

## Immediate containment (minimum privilege)
Disable exposed path/credentials; block source-dependent reads/extraction; keep other unrelated qualified operations.

## Diagnosis / Authorized responders
Samar isolates storage access, Backend checks tenant+object grants and exact digest; preserve restricted incident evidence.

## Recovery / Reconciliation
Restore correct immutable object from authorized snapshot, rebind *only exact identity*, rotate compromised keys and inspect URL lifetime.

## Independent verification before reopening
Aya verifies unauthorized downloads fail, correct hash and source-rights after recovery.

## Stop/Escalate when
Any suspected customer-data exposure requires competent privacy/rights escalation; cannot claim harmless.

## Record in incident log
`incident_id`, observed UTC time, actor/operator, environment, restricted correlation/intent, impacted scope and uncertainty, hold/revocation, status, executed commands (not secrets), evidence artifact, verification/owner and follow-up. Actual pages, SLO/RTO and escalation rosters remain TBD.

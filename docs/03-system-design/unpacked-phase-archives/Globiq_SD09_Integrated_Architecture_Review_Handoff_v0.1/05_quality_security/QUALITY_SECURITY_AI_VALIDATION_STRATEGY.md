# Quality & Security Test Strategy — conditional execution specification

## Minimum scenario families
- Cross-org object access and derived-data leakage, including summary or embedding outputs.
- Purpose-specific rights: read, extraction, derived use, provider processing, storage/retention, onward recipient disclosure.
- Delegation revoked after job enqueue or after backup restore; effect-time re-authorization.
- Prompt injection: document-controlled text attempts command/tool escalation or exfiltration.
- Ambiguous ACK/timeout/duplicate callback, replay and reconciliation using source-attributed external proof.
- Source revision/supersession and review inconclusive; official/customs/bank result never inferred.
- Administrative closure vs contractual resolution/disputed independent statuses.
- Load and resource isolation O2 vs O3 with measured cost/performance not invented SLO.
- Backup/restore includes documents, rights history, decision ledger, outbox-like event/effect provenance; actual drill required.

## Independent oracle rules
Every executed test needs a fixture authorized for that operation and qualified expected result; a developer expected string is not automatically a business/legal oracle. Invalid/inconclusive cases must be considered along with success. BA09 QF-06 requires dedicated closure for QR-004/014/024 direct acceptance scenarios; no assumption this report supplies approval.

## Triangulated evidence
Trace BA/QR/HC → QAS or source diagram → SD07 threat/test → SD08 reliability/telemetry → independent test result → named approver/date. An empty measured-result field stays `NOT EXECUTED`, never `PASS`.

## First execution backlog
Use `07_gates_release/ACTION_PLAN_AND_APPROVAL_REQUESTS.csv` ACT-04..ACT-09 for test sequencing. Non-compensatory failures in rights, cross-organization isolation or human authority cannot be offset by better performance scores.

# BA-03.7 — Root Cause, Bottleneck & Controllability Attribution

## 1. Causality guardrail

`Observed symptom ≠ immediate mechanism ≠ underlying cause ≠ commercial harm`. Equally, `where time was spent ≠ why time was spent ≠ who could reduce it`. The absence of Globiq is **not** itself a root cause. We have **zero verified frequency, volume, savings, delay attribution or customer baseline** in this release.

## 2. Candidate causal layers

| Layer | RP-01 illustration | Evidence prerequisite |
|---|---|---|
| Symptom | PO quantity 20,000 versus PL 19,500 | Actual versions, scope, units, timestamps |
| Mechanism | Different partial-shipment scopes or outdated document | Version history, packing lot and contractual amendments |
| Underlying process weakness | Revision confirmation not easily retrievable, or unclear approval routing | Actual work observations and decisions at the time |
| Business consequence | Extra labor, delay to authorized next action, possibly avoidable rework | Time log and policy/economic owner review |

A legitimate partial shipment can have **no commercial exception** even if the comparison causes unnecessary review labor. A breach may exist but never be reflected by a simple numeric mismatch. Distinguish origin of discrepancy and duration of investigation.

## 3. Candidate cause catalogue and test design

| ID | Activity | Hypothesized cause | Counterevidence to look for | Influencability |
|---|---|---|---|---|
| BA03-RC-01 | RP01-A02 | Context/lot/PO reference hard to retrieve | Firm obtains exact transaction instantly | Direct/partial |
| BA03-RC-02 | RP01-A03 | Wrong scope, gross/net or units used | Comparability conventions fully understood/applied | Direct/partial |
| BA03-RC-03 | RP01-A04 | Superseded versions or amendment approvals opaque | Latest approved version reliably linked | Direct/partial |
| BA03-RC-04 | RP01-A05 | Unclear contextual materiality rule | Reviewer and rule owner agree with transparent rubric | Partially; domain owned |
| BA03-RC-05 | RP01-A06/A07 | Ownership or disclosure right uncertain | Qualified grants routinely available/no wait | Partially; policy owned |
| BA03-RC-06 | RP01-A08/A09 | Undelivered request, duplicate follow-up or delayed reply | Delivery confirmed promptly, delay unavoidable | Mixed; external dependency |
| BA03-RC-07 | RP01-A10/A11 | Re-review, missing decision packet, approver queues | Approver immediately has sufficient proof | Internal/partial |
| BA03-RC-08 | RP01-A12/A13 | Status truth ambiguity / unjustified re-opening | Outcome consistently supported and recoverable | Direct/partial |

These are analytic hypotheses. Determine *mechanism* with both supporting and contradicting cases and avoid equating repeated anecdote with general prevalence.

## 4. Four influence categories

- **Directly influenceable:** company's review, routing, data retrieval, instructions, authorized task tracking.
- **Partially influenceable:** quality of partner request, correctly targeted exchange, earlier relevant evidence.
- **Externally dependent:** supplier production, independent inspection, competent regulator/bank decision; no claimed shortening without causal evidence.
- **Unattributed:** insufficient timestamp/proof; do not move all 'unknown wait' into a vendor-fixable bucket.

## 5. Timing and critical-path rules

Collect intervals with start/end and source; split **active work**, **internal waiting**, **external waiting**, **rework**, **adoption burden**, and **blocked/prohibited** conditions. Calendar elapsed = last relevant time - first relevant time, **not sum of overlapping intervals**. Two approvers waiting concurrently may affect risk and labor separately without doubling duration. 'Prepared' and 'sent' require distinct proof when material.

## 6. Candidate cause-to-intervention logic

| Observed condition to verify | A Process-only | B Focused tool | C Coordinated model | D Incumbent optimization |
|---|---|---|---|---|
| Old version comparison | Checklists/revision naming | Version comparator | Context/version/evidence continuity | Configure ERP/DMS |
| Authority ambiguity | RACI/clear policy | Issue owner field | Competent routing and record | Existing ERP approvals |
| Missing evidence | Manual evidence checklist | Completeness checker | Evidence requests and scoped follow-up | Broker/service add-on |
| No-response | Communication cadence | Issue reminders | Scoped exchange/traceable follow-up | Improve existing channel |
| Unnecessary case volume | Triage SOP | Detection thresholds **only if validated** | Bounded review & qualified case logic | Current ticketing configuration |

No intervention wins by its apparent feature breadth. Record comparison baselines and whether root cause changes before attributing improved outcome to the intervention.

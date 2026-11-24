# BA-03.3 — RP-01 Candidate AS-IS Walkthrough (Not Observed)

## 1. Synthetic teaching case

- Existing PO lists **20,000 kg**; a supplied Packing List lists **19,500 kg**. No assumption that they refer to the same shipment scope or comparable gross/net unit. No presumption of shortage, breach, falsity, demurrage or customer loss.
- A supplier may explain a partial shipment, issue a correction, claim a prior amendment, not respond, or dispute the importer interpretation.
- Branching begins **before** a confirmed material exception. `BA-03-D03/D04` permit bounded review closure without case, or qualified case where plausible effect/coordination/authority justifies it.

## 2. Candidate activity definitions

| Activity | Business action and minimal input | Hypothetical performer | Outcome / measurable friction | Authority or exception |
|---|---|---|---|---|
| RP01-A01 | Observe signal; identify claim, documents, first-known time/source | Import ops | Scoped signal + provenance | Document != proven business error |
| RP01-A02 | Relate evidence to transaction, PO, shipment split and stage | Import ops | Business context or unknown gap | Never infer unique PO↔shipment |
| RP01-A03 | Compare eligible scope, unit, net/gross and issue date | Qualified reviewer | Comparable / incomparable / uncertainty | Wrong comparator means no material conclusion |
| RP01-A04 | Check version, amendments, previous lots and available verification | Reviewer | Evidence map, conflicts, gaps | Uploaded amendment != approved amendment |
| RP01-A05 | Qualified contextual assessment | Reviewer + competent policy owner if needed | Justified/nonmaterial, potential/material, unknown | BA-01-D04; no universal threshold |
| RP01-A06 | Decide need for follow-up/case vs bounded completion | Process owner/delegate | Review closure or Case qualifier | BA-03-D03/D04; avoid duplicate case |
| RP01-A07 | Check disclosure right, actor grant, sensitive-action approval | Competent rights owner/delegate | Allow/hold/deny or route | BA-02-D02/03/04; preparing != sending |
| RP01-A08 | Prepare and transmit scoped clarification request if permissible | Authorized operator | Prepared/approved/sent independently proven | No forced supplier portal account |
| RP01-A09 | Monitor delivery, response, no-response, retry/escalation | Ops/process owner | Actual exchange evidence and wait | Sent != delivered; no response != acceptance |
| RP01-A10 | Evaluate returned claim, amendment, evidence provenance | Reviewer | Evidence update, dispute, further questions | Counterparty claim != importer acceptance |
| RP01-A11 | Competent business decision on obligation/change/correction | Commercial or relevant domain authority | Authorized scoped decision or defer | Do not conflate edit/approve/verify |
| RP01-A12 | Record review outcome or case disposition accurately | Competent case owner | No issue, corrected, accepted, awaiting, disputed, admin closed | BA-01-D05 preserved |
| RP01-A13 | Reassess/reopen based on material new evidence | Process owner + qualified reviewer | New review/case linkage and history | No retroactive rewriting |

**Nonlinearity:** A03 or A04 can return to A02; A10 returns to A03/04/05; A07 may hold action but permit internal evidence work; A09 can involve concurrent waiting. Not every activity occurs in every case, and operator roles may be combined or outsourced with bounded agency.

## 3. Candidate pathway examples

| Path | Trigger/review insight | Correct disposition |
|---|---|---|
| RP01-PATH-A | Packing List covers agreed partial shipment or different scope | No material issue within review scope; no obligatory case |
| RP01-PATH-B | Real document error, authorized correction obtained and confirmed | Document correction confirmed; case commercial resolution only if evidence and authority support it |
| RP01-PATH-C | Relevant missing amendment/approval; supplier unresponsive | Qualified case open/inconclusive/awaiting, not 'resolved' |
| RP01-PATH-D | Supplier asserts approved revision; importer disputes | Keep both sourced claims and competent dispute path |
| RP01-PATH-E | Request not delivered | Reassess communication; do not count recipient no-response |
| RP01-PATH-F | New evidence arrives after bounded review | Reassessment with prior evidence and time-of-decision preserved |

## 4. Actual AS-IS information gaps

Need original signal discovery method; who performs comparability; authoritative version source; how changes are approved; channels and proof of send/receipt; handling of multiple partial shipments; effort and rework log; whether review-to-case boundary exists in current work at all; observed closing and re-opening practice; time until actual competent action, including pre-case activity.

**Document quality rule:** The walkthrough is an analyst hypothesis, not a validated workflow of an actual S-02 importer. Confirm/contradict each A-ID with authorized real cases. Preserve disconfirming evidence, including cases with extremely efficient incumbent handling.

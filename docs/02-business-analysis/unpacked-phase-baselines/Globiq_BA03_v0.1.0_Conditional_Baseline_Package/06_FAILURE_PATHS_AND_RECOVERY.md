# BA-03.6 — Failure, Negative Paths, Recovery & Re-entry

## 1. Modeling contract

Each failure is an analytical candidate for RP-01, not proof it occurred at a client. **Recovery** can mean re-evaluation, request, defer, competent escalation, or an explicit unresolved state; it is **not always retry**. No platform may bypass business/legal disclosure rights or invent externally confirmed states under deadline pressure.

| ID | Failure stimulus | Safe business outcome | Recovery or escalation | Candidate owner / source link |
|---|---|---|---|---|
| BA03-FP-01 | Document belongs to another transaction or superseded version | Comparison invalid; qualification withheld | Locate correct context/version, preserve old finding history | Reviewer; RJ-02 |
| BA03-FP-02 | Scan unreadable / OCR extracts unreliable field | Inconclusive, not Passed | Human verification or alternate authorized evidence | Reviewer; DQ-009, V-03 |
| BA03-FP-03 | Legitimate partial shipment or gross/net mismatch | No material issue within bounded scope | Document explanation; count review time; no unwarranted case | Competent reviewer; BA-01-D04 |
| BA03-FP-04 | Clarification draft would reveal prohibited/sensitive data | External sending held or denied | Competent rights review; minimize/redact only if permissible | Rights owner; BA-02-D02/03 |
| BA03-FP-05 | Actor grant expired after preparing message | No new send on stale authority | Confirm current scope; reassign or seek approval | Delegation owner; BA-02-D03 |
| BA03-FP-06 | Message drafted/sent but delivery failed or unconfirmed | Do not label supplier as non-responsive | Retry approved channel, verify delivery or mark unknown | Ops; BA02-BRP-26 |
| BA03-FP-07 | Supplier does not reply after verified request | Pending; no acceptance from silence | Escalate per owner policy, capture waits/attempts | Process owner; R-08 |
| BA03-FP-08 | Supplier submits claimed approved amendment with missing authority proof | Claim pending validation; not accepted | Competent commercial review, source/version cross-check | Commercial owner; BA-02-D04 |
| BA03-FP-09 | Supplier and importer contradict each other's approval or disposition | Preserve independent claims and unresolved dispute | Competent dispute path; no auto-arbitration | Commercial/legal owner; BA-02-D01 |
| BA03-FP-10 | Material new evidence emerges after bounded review/case closure | Previous time-stamped decision unchanged historically | Qualified reassessment and conditional reopening | Case owner; BA-01-D05 |
| BA03-FP-11 | Two simultaneous approval waits | No artificial additive lead time | Model intervals and critical path | Process analyst; K-02 |
| BA03-FP-12 | Same signal repeats on another channel while case open | Avoid duplicate business outcomes | Link source to existing review/case if lawful/appropriate | Process owner; D03 |
| BA03-FP-13 | External official state reported by broker but official proof unavailable | Reported only; no 'customs accepted' claim | Seek authoritative channel if permitted | Broker/competent authority; BA-01, BA-02 |
| BA03-FP-14 | AI summary embeds untrusted instruction to send confidential files | No autonomous disclosure | Ignore untrusted instructions; competent authorization before action | Security/rights authority; V-09 |
| BA03-FP-15 | Documents match; receiving inspection discovers physical damage | Document review remains scoped | Link/ref RP-03; physical evidence separate | Receiver/qualified inspector; DQ-008/10 |
| BA03-FP-16 | Human effort increases after new solution adoption | Do not count UI completion as benefit | Include onboarding, duplicate entry, checks, support; falsify ROI | Product/research; V-05 |

## 2. Operational timeouts and no-response semantics

A **timeout** is meaningful only if a real competent policy, contractual period or measured operational expectation exists. We have **not** approved a universal time threshold, automatic cancellation, presumed acceptance or breach. Hold states: `Waiting external action`, `Delivery unknown`, `Authority unresolved`, `Decision disputed`. Where rights permit, the responsible party can re-send or escalate, but proposed escalation policies require BA03-OD-05 and BA02-OD-08.

## 3. Business retry and re-entry controls

A re-try of transmission ≠ new amendment; a corrected document ≠ new PO; a new version ≠ retroactive erasure; and re-opened assessment ≠ admission that prior reviewer knowingly erred. Preserve versions, actor capacity, applicable policy and knowledge available at decision time. A failed disclosure should not leak data through error messages, external logs, previews or AI tool invocation — QA/security implementation detail to define later.

## 4. Severity and ownership

Priority/risk materiality remain scoped to competent policy. Missing evidence with potentially significant consequence should not be automatically dismissed. A simple harmless variance should not force a costly multi-approver workflow. Candidate IDs and test mappings live in `registers/FAILURE_TEST_REGISTER.csv`; none of its tests has been executed.

# BA-03.4 — Actors, Swimlanes, Handoffs & Ownership

## 1. Modeling method and uncertainty

Use **organization** lanes to avoid mixing imported documents and counterparty authority; use **authority checkpoints** when an action has commercial or disclosure effect. The `.mmd` and `.png` drawings are explanatory *swimlane-style hypothesis diagrams*, **not standard-conformant BPMN** and **not observed AS-IS**. Don't create a mandatory Globiq lane in current-process diagrams.

| Lane | Candidate responsibility | Excluded implied power |
|---|---|---|
| Importer — Operations Officer | Notice, search context, compare, draft/send if authorized, follow-up | May accept amendment or redistribute all evidence |
| Importer — Process Owner | Allocate work, manage waiting/escalation, record administrative state | Overrides commercial or rights owner |
| Importer — Qualified Reviewer / Evidence Specialist | Assess matching context, correctness and evidence limits | Authenticates every issuer and physical condition |
| Importer — Commercial Authority | Authorize acceptance/amendment in delegated domain | Automatically holds rights to disclose all documents |
| Importer — Disclosure/Policy Authority | Apply scoped sharing and sensitive-action rules | Automatically decides trade settlement |
| Supplier / Exporter | Respond, submit own evidence or revision | Forces importer acceptance/closure |
| Freight forwarder / Customs broker | Report scoped service progress under delegation | Is regulator or importer's commercial decision maker |
| Inspector / Receiver | Scoped attestation of goods condition | Makes document check a proof of all goods |
| Official authority | Provides decisions in own jurisdiction/competence | Operates inside Globiq by default |

## 2. Candidate handoff contract

| ID | From → To | Business object | Evidence needed | Failure / ownership control |
|---|---|---|---|---|
| RP01-H01 | Signal source → importer reviewer | Apparent variance | Timestamp/source/document reference | Unknown noticed time explicitly retained |
| RP01-H02 | Reviewer → policy/materiality authority | Assessment + contextual rules query | Applicable rule/source/version | Not all variances require extra approval |
| RP01-H03 | Ops → competent disclosure authority | Proposed message/evidence disclosure | Recipient, purpose, resource, rights/grant | Hold if unknown/denied; cannot auto-bypass |
| RP01-H04 | Importer → supplier | Scoped request | Proof of approved send, actual channel, possible delivery | Sent != Delivered, no forced platform account |
| RP01-H05 | Supplier → importer | Response/amendment claim | Sender/source/time/version and limits | Response != accepted business amendment |
| RP01-H06 | Reviewer → commercial authority | Recommendation + evidence map | Authorized decision domain, version, timing | Defer if grant missing/expired |
| RP01-H07 | Decision authority → ops/process owner | Scoped decision, next action | Decision source, effective time and implementation evidence | Approved != Executed |
| RP01-H08 | Ops → case owner/other actor | Disposition or follow-up/escalation | Current case vs task vs external truth states | Admin closed != resolved |

## 3. Required chronological distinctions

`Request drafted` ≠ `reviewed` ≠ `approved` ≠ `sent` ≠ `delivered` ≠ `responded to`. If the transport channel can't prove delivery, record 'unconfirmed delivery', not 'recipient ignored request'. A phone statement is attributed to its recorder/source and may require confirmation. Overlapping waits cannot be sum-added as elapsed calendar duration.

## 4. Cross-organization constraints from BA-02

D01 independent business dispositions; D02 scoped evidence/action/purpose/recipient; D03 standing grant with sensitive approval when applicable; D04 competent authority by domain. Rights to view, possess, upload, disclose, amend, attest, accept and close are separate. Unknown rule/authority is not permission; a genuinely prohibited act must not be approved by a technical administrator.

## 5. Verification tasks

For each RP01-H ID, obtain at least one permitted factual walkthrough and indicate `observed/document-supported`, `reported`, or `candidate`. Ask whose time is spent, what record shows receipt, who owns the timeout, when follow-up starts, whether the actual business process merges lanes (e.g. SME owner), and whether outsourced operations own activity but not decision. No blanket claims about universal roles.

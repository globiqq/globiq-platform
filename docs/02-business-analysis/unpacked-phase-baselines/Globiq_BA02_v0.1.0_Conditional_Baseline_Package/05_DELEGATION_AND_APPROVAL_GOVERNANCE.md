# BA-02.5 — Delegation Lifecycle, Sensitive Actions & Approval Boundaries

## 1. D03 + D04 operating assumption

A routine action may use an existing **policy-bound grant** only if the organization possesses the relevant right, the actor's mandate is valid for that particular action/resource/purpose/recipient, and applicable conditions are met. Otherwise hold or request competent approval; established prohibitions are not waived by an arbitrary managerial click. **Sensitivity arises from context and consequence, not action verbs alone.** The approval domain may be commercial, disclosure, policy, attestation or official external authority.

## 2. Delegation descriptor — analytical, not required form

`Grantor/principal; right or power originally held; grantee/agency; exact actions; resource/transaction/lot scope; recipient/purpose; conditions/limits; effective window; applicable proof; permitted sub-delegation; review/suspension/revocation authority; evidence retention; conflicts and references.`

Do not demand every field for a trivial note. A narrow permission is different from valid commercial agency. `Grantor cannot confer more authority than possessed` is a proposed general governance principle, subject to real contract/legal construction.

## 3. Lifecycle

| Stage | Business obligation | Counterexample |
|---|---|---|
| Establish principal/right | Identify competent owner and legal/organizational source | IT username taken as commercial power |
| Grant | Specify actor, purpose, boundary, decision domain and period | Grant to broker implicitly includes changing price |
| Use | Evaluate entitlement at consequential execution time | Approval when drafted still assumed after revoke |
| Update | Reassess affected pending actions after role, policy or scope change | Changed policy silently applied retroactively |
| Expire/suspend/revoke | Prevent newly unauthorized activity; handle in-flight safely | Old session still sends controlled file |
| Historical record | Keep previous action source and then-effective authority, subject to retention rules | Erasing completed commercial act when access removed |

Revocation **does not necessarily invalidate prior business actions**; determine legal/evidential effect with competent owner. `Current permission` and `historical right at time of action` are distinct.

## 4. Sensitive-action framework

| Evaluation dimension | Indicative trigger, not universal threshold |
|---|---|
| Information sensitivity | Confidential supplier pricing, personal details, regulated material, cross-company derivation |
| Commercial consequence | Change payment/price/quantity/acceptance; assert liability or settlement |
| External effect | Release to counterparty, bank, port or authority; financial notice |
| Authority/legal dependence | Signature/agency, specific right-holder approval, professional attestation |
| Reversibility & scale | Bulk export, irreversible dispatch, many recipients, hard-to-withdraw data |

A `View` of another supplier's rates can be sensitive, while a routine approved reply may not. Policy owner sets applicable case-specific rules and review triggers (`OD-03`); **no numeric thresholds endorsed**.

## 5. Candidate authorization decision table

| Rights basis | Actor grant | Sensitive / approval need | Candidate result | Record |
|---|---|---|---|---|
| Sufficient | Active + within scope | No additional approval required | Allow bounded routine act | Actor/recipient/scope/policy and outcome |
| Sufficient | Active + within scope | Competent approval required | Hold pending separate approval | Approver domain, decision, timing |
| Sufficient | Missing/expired/outside scope | Any | Hold / deny current act, reassign | Grant status and escalation owner |
| Unclear | Any | Any consequential action | Hold and investigate right | Unresolved basis, requested proof |
| Explicitly prohibited | Any | Any | Deny; can't bypass with arbitrary 'override' | Applicable prohibition source |
| Multiple domains | Valid in only one domain | Other domain required | Block affected action pending complete decisions | Separate approvals and scope |
| Conflict between policies | Claim unresolved | Any material effect | Refer to competent owner/qualified specialist | Conflicting sources and effective dates |

`Denied` vs `Pending proof/approval` must be distinguishable; safe internal investigation can continue. One-time approval is **not** a standing grant. Full purpose-specific and multi-domain decisions are not collapsed into a manager/global-admin role.

## 6. No-response, emergency and automation

No-response is a process fact, not a waiver or accepted approval. An urgent deadline alone does not authorize disclosure. Any emergency process requires pre-existing competent policy with defined authority, recording and review; no generic break-glass feature authorized. AI may suggest or prepare a draft under applicable rights, but an untrusted input cannot grant AI permissions or self-approve external actions; scope, human controls and technical tests are open under `OD-10` and `V-09`.

## 7. Decision and experiment dependencies

`OD-01` actual granters, `OD-03` sensitivity owners/rules, `OD-04` rule conflict, `OD-07` revocation, `OD-08` escalation time, `OD-09` provider agency. BA-03 should elicit time/effort cost of approvals; BA-04 specify domain adjudication and policy rules; BA-05/06 translate validated boundaries into testable permission requirements, negative tests and audit evidence. Never call policy approval a proof of security effectiveness.

# BA-04.5 — DC-05 Authorized Next Action & DC-06 Scoped Disclosure

## Founder-approved BA-04-D05

**Action eligibility and disclosure permission are independent business decisions.** Where an action discloses information, both must satisfy applicable right/authority/scope conditions at consequential execution time. Work that may proceed safely within internal rights is not necessarily blocked merely because an external disclosure is held. No permission engine, agent execution or emergency override is approved.

## DC-05 — Authorized Next Action

**Decision question:** ما الإجراء المناسب ومن المخول باختياره وتنفيذه الآن؟  
**Inputs to qualify (not global mandatory form fields):** NA-01 situation; NA-02 goal; NA-03 evidence; NA-04 policy; NA-05 grant; NA-06 dependency; NA-07 sensitivity; NA-08 prior work.  
**Candidate outcomes:** Routine authorized | Needs specific approval | Hold / Reassign | Prohibited | Unknown.  
**Competent owner (proposed, not yet verified):** Competent action-domain authority.  
**Forbidden inference:** اقتراح/موافقة الإجراء لا يعني التنفيذ أو التسوية.  
**Source lineage:** BA-02-D03;BA-02-D04;BR-C-08;BA02-BRP-12. **Open decision:** `BA04-OD-05`.

### Three separate moments

1. **Recommendation:** suggested next action explains context and unresolved evidence.
2. **Authorization:** eligible business actor/competent authority/policy permits that action under correct scope and time; sensitive approval when required.
3. **Execution & proof:** distinguish approved request from actual external send, delivery, recipient response and business resolution. A prepared/approved draft is not delivery proof.

Unknown delegation is a **hold for proof**, not an affirmative prohibition, although it does not permit consequential execution. An applicable prohibition cannot be overridden merely by an approving manager or IT administrator. Emergency urgency can prioritize competent review; it cannot manufacture a legal sharing right.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Internal low-impact review; valid actor grant | Routine authorized work | No authority to approve commercial change |
| Commercial amendment requested, staff lacks delegation | Route to competent owner | No admin override |
| Action prohibited by valid applicable policy | Prohibited | No approval bypass |
| Grant expired after recommendation | Hold; renew/reassign/verify | Prepared != permitted |


### Specific falsification / boundary cases

Expired delegation between approval and send; broker claiming importer approval beyond mandate; unknown policy owner; reusing an authorization for a new transaction; AI recommendation interpreted as self-approved; repeated transmission of prior sensitive packet.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## DC-06 — Scoped Disclosure

**Decision question:** هل تجوز مشاركة هذا المحتوى لهذا المستفيد ولهذا الغرض؟  
**Inputs to qualify (not global mandatory form fields):** D-01 content; D-02 recipient; D-03 purpose; D-04 underlying right; D-05 actor grant; D-06 scope; D-07 approval; D-08 validity; D-09 derivatives; D-10 channel.  
**Candidate outcomes:** Permitted within scope | Needs approval | Hold for rights | Prohibited | Revise scope.  
**Competent owner (proposed, not yet verified):** Rights holder / delegated disclosure authority.  
**Forbidden inference:** الرفع أو الموافقة التجارية لا يمنحان حق المشاركة.  
**Source lineage:** BA-02-D02;BA-02-D03;BR-C-13. **Open decision:** `BA04-OD-06`.

### Two independent authority checks

**Underlying disclosure entitlement:** does organization possess a suitable right to disclose the *named content* to *that recipient* for *that purpose* under applicable restrictions? **Actor authority:** may this person, delegated actor or service exercise that right now? A scoped standing grant may authorize routine work but does not waive a conflicting source restriction, enable case-wide access or allow access to derived confidential AI summaries by default.

### Material safeguards to analyze

Receiver identity and representation; source content and derivatives; recipient purpose; policy version and duration; redaction rights; revocation effect; downloaded external copies; actual delivery evidence. **A redacted copy is not automatically shareable**, and no system can promise deletion of all files already exported outside its control. Technical `View`/`Upload` != legal right to publish.

### Candidate decision cases

| Case condition / evidence | Candidate assessment | What must NOT be inferred |
| --- | --- | --- |
| Company right verified + recipient/purpose scoped + valid delegate | Permitted within conditions | No case-wide grant |
| Uploader can view; company sharing right unknown | Hold proof of right | Uploader != rights holder |
| Full sensitive attachment includes unrelated prices | Revise/request scope review | Redaction does not automatically make lawful |
| Derived AI summary carries restricted confidential content | Reassess derivative rights | Generated text not public by default |


### Specific falsification / boundary cases

A user owns a copy but not publishing rights; wrong external firm receives invite; two companies have different contractual rights; AI summary includes another supplier's price; revocation occurs between draft and send; formal message authority differs from information sharing right.

**Rule status:** Model candidate only. A customer-specific policy owner must validate exact criteria and effective scope; `Undetermined` is meaningful, not default false or approved.


## Combined gate examples

| Action eligibility | Disclosure eligibility | Result / scope |
| --- | --- | --- |
| Authorized internal review | No outside disclosure | Proceed within lawful use/access |
| Authorized supplier clarification | Disclosure right and grant verified | May send within named purpose and scope |
| Authorized supplier clarification | Disclosure unknown | Hold outgoing data; legitimate internal review continues |
| Commercial acceptance valid | Sensitive attachment restricted | Acceptance and sharing assessed separately |
| Action prohibited | Disclosure technically possible | No consequential action; technical access not consent |
| Recommendation from AI | AI has no agent mandate | Human/competent control; no automatic external send |


## BA-02 reuse versus BA-04 detail

`BA02-BRP-02/05/12/13/19..25/27/28` remain the candidate source family for grant lifecycle and delegated authority. `BA02-BRP-03/08/09/10/16/17/18` remain source for evidence rights/derivatives. BA-04 models decision questions and negative tests, **not a new competing company authority policy**. See `BA04-OD-05/06/07/11`.

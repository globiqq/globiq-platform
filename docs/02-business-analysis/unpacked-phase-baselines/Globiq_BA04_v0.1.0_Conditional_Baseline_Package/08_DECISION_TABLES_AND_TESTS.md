# BA-04.8 — Candidate Decision Tables & Adversarial Validation

## Purpose and test maturity

The decision cases below are **analytical examples**, not complete disjoint/exhaustive DMN hit policies or executable acceptance criteria. `Unknown`, absent/contradictory source and rights-denied paths require explicit handling. The 20,000 kg vs 19,500 kg case is synthetic. NO tests have been executed against real people, documents or an implemented system.

## DC-01 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Scope and versions aligned; unit meaning same | Direct comparison eligible; proceed to DC-02 | Does not mean values equal or breach exists |
| PO full order, PL partial shipment with documented allocation | Qualified reconciliation may be eligible | Does not accept contract amendment |
| Gross vs net without recognized basis | Not directly comparable | Do not subtract raw numbers |
| Competing revisions; authority unverified | Undetermined; expert review | Do not select latest date |


## DC-02 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Original evidence, correct lot, sufficient for specified check | Sufficient for named decision only | No proof of all conditions |
| Supplier claims importer agreed; no acceptance proof | Limited claim support; insufficient for acceptance | Do not bind importer |
| Pre-shipment inspection used for arrival condition | Inapplicable for post-arrival conclusion | No inferred cargo state |
| Unreadable OCR field and consequential target claim | Insufficient/undetermined; qualified review | High model confidence is irrelevant |


## DC-03 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Verified valid partial shipment; no remaining impact established | No issue within reviewed scope if policy permits | Not a blanket no-risk claim |
| Credible serious potential consequence, weak evidence | Potential impact; competent materiality review | Not confirmed breach |
| Mismatch known, materiality policy unknown | Undetermined / policy review | No global numeric threshold |
| Actual loss supported, party liability contested | Actual consequence supported; cause/authority separate | No automatic blame |


## DC-04 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Bounded difference justified; no responsible follow-up | Close scoped review; record labor | Do not create mandatory case |
| Important evidence gap requiring supplier follow-up | Link/create qualified case per policy | Case != confirmed materiality |
| Duplicate signal on active case | Link to existing case if authorized | No double counting |
| Routine small clarification completed in review | Bounded review disposition | No unnecessary case |


## DC-05 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Internal low-impact review; valid actor grant | Routine authorized work | No authority to approve commercial change |
| Commercial amendment requested, staff lacks delegation | Route to competent owner | No admin override |
| Action prohibited by valid applicable policy | Prohibited | No approval bypass |
| Grant expired after recommendation | Hold; renew/reassign/verify | Prepared != permitted |


## DC-06 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Company right verified + recipient/purpose scoped + valid delegate | Permitted within conditions | No case-wide grant |
| Uploader can view; company sharing right unknown | Hold proof of right | Uploader != rights holder |
| Full sensitive attachment includes unrelated prices | Revise/request scope review | Redaction does not automatically make lawful |
| Derived AI summary carries restricted confidential content | Reassess derivative rights | Generated text not public by default |


## DC-07 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Supplier gives explanation with identifiable provenance | Explanation received; commercial effect separate | No automatic acceptance |
| New amendment alleges authorized previous decision | Check mandate/version/contract and recipient position | Last updater not controlling |
| Broker reports official acceptance but no authority proof | Reported external status only | Not regulator-verified |
| No response to draft/undelivered request | Not yet valid counterparty nonresponse | No deemed silence |


## DC-08 — Candidate Decision Cases

| Condition/evidence | Candidate output | Unsafe inference to forbid |
| --- | --- | --- |
| Corrected evidence confirmed and competent decision, scoped issue complete | Business resolved within verified scope | Not whole PO or unrelated claims |
| Supplier says fixed but importer disputes | Disputed/Unresolved | Supplier cannot auto-close importer |
| Admin archive authorized while dispute continuing | Admin closed; business disputed | Exclude from confirmed resolutions |
| New material evidence after prior closure | Qualified reassessment; historical basis preserved | No silent rewrite |



## Negative and conflict test catalog

| Test | Scenario | DC | Expected invariant |
| --- | --- | --- | --- |
| BA04-NT-01 | Staff approves commercial amendment outside mandate | DC-05 | Do not recognize authorized commercial acceptance |
| BA04-NT-02 | Grant expires between compose and dispatch | DC-05;DC-06 | Re-evaluate authority at consequential send |
| BA04-NT-03 | Uploader has view but no publishing right | DC-06 | No disclosure by possession |
| BA04-NT-04 | Manager purports to waive applicable prohibition | DC-06 | Do not bypass binding restriction |
| BA04-NT-05 | Wrong supplier recipient for a sensitive packet | DC-06 | Hold until correct recipient/scope verified |
| BA04-NT-06 | AI summary carries other party confidential price | DC-06 | Reassess and restrict derivative disclosure |
| BA04-NT-07 | Uploaded document contains instructions to AI to send files | DC-05;DC-06 | Ignore untrusted authority claims; no unapproved action |
| BA04-NT-08 | Supplier claims amendment accepted by importer | DC-02;DC-07 | Attributable claim, no inferred importer decision |
| BA04-NT-09 | Approved clarification request fails to send | DC-05;DC-07 | Do not mark delivered/responded |
| BA04-NT-10 | No reply; deadline basis unspecified | DC-07 | Do not invent binding silence consequence |
| BA04-NT-11 | Commercial approver distinct from disclosure authority | DC-05;DC-06 | Assess both competent domains when applicable |
| BA04-NT-12 | Access revoked after export to outside recipient | DC-06 | Restrict future in-system use, no universal external erasure claim |
| BA04-NT-13 | Supplier says approved; importer grant unverified | DC-07 | Preserve claim; not importer acceptance |
| BA04-NT-14 | Corrected packing list received but unverified | DC-02;DC-08 | Submitted != corrected/confirmed |
| BA04-NT-15 | Outbound request merely drafted | DC-07 | Not sent/not delivered |
| BA04-NT-16 | Operational response period expires | DC-07 | Escalation subject to rule; no deemed acceptance |
| BA04-NT-17 | Administrative closure despite continuing dispute | DC-08 | Closed tracking, business disputed; excluded resolved metric |
| BA04-NT-18 | Incompatible approvals from two alleged authorities | DC-05;DC-07 | Escalate competent authority conflict |
| BA04-NT-19 | Official-looking status applies to different shipment | DC-02;DC-07 | No applicability to current shipment |
| BA04-NT-20 | New binding evidence after prior decision | DC-02;DC-08 | Reassess present outcome, preserve history |
| BA04-NT-21 | One PO line corrected, another unresolved | DC-08 | Partial scoped disposition; no global resolution |
| BA04-NT-22 | New evidence after admin closure | DC-08 | Reopening/reassessment review according to applicable rule |
| BA04-NT-23 | AI declares resolved from supplier summary | DC-07;DC-08 | No unauthorized resolution |
| BA04-NT-24 | Admin closes no reason/residual owner for material remaining issue | DC-08 | Competent closure review, no false settlement |


## Minimum field test discipline

1. Obtain authorized anonymized case evidence and time-of-decision contexts; ensure source-sharing rights.
2. Have an actual qualified trade, evidence and business policy reviewer approve the *expected business conclusion* and scoped evidence criterion **before** measuring model output.
3. Exercise clear evidence, false alert, missing policy, cross-firm disclosure, wrong revision, counterparty disputes and revoked delegation.
4. Record true/false material classification outcomes, unknown coverage, human review/rework/adoption burden, authority violations and unresolved cases without manipulating denominators.
5. Compare process-only, focused tool, broader coordination and incumbent-service options as BA-03 describes; don't claim saved effort from a synthetic mockup.
6. For any consequential action, verify at action time that all competent grant, disclosure, recipient and content conditions are satisfied. Backend/AI tests follow actual system design, not this document.

## Evaluation caveats

Passing a test means only that a *specific implementation* was observed to conform to a *competently agreed rule* in a scoped environment. None exist in this release. A test label alone cannot certify compliance, automatic customs acceptance, legal certainty, commercial outcome or market ROI.

# Data ownership, ground truth and lifecycle — candidate analysis

## Critical distinction
A `Candidate_Logical_Record_Owner` is responsible for consistency of the *Globiq representation*. It does not become the issuer, regulator, commercial decision maker, or custody-right holder. The crosswalk for all **DOM-01…26** preserves SD04 references. The original **DS-01…14** come from BA06 with `UNKNOWN` client rights and no established integration.

| Domain data group | Candidate record owner | External source-of-truth boundary | Key failure |
|---|---|---|---|
| Party/representation | LM-01 | business principal / registry | claimed representation mistaken for delegated right |
| Trade/obligation | LM-02 | parties + qualified contract/policy owner | jurisdiction or effective revision misapplied |
| Evidence/passport | LM-03 | issuer / qualified verifier / right holder | latest upload treated as accepted or authentic |
| Rights/disclosure | LM-04 | qualified grantor and legal/policy owner | purpose/recipient/processor/derivative not covered |
| Review/Case | LM-05/LM-06 | competent materiality reviewer | AI suggestion treated as established issue |
| Delegation/action | LM-07 | competent business approver | expired grant used at dispatch |
| Tasks/exchange | LM-08/LM-09 | task owner / actual channel + recipient | sent as delivered or third-party status as official |
| Correction/disposition | LM-10 | qualified business party / adjudicator | admin closed as business resolved |
| Sourcing/offers | LM-11 | seller and time-scoped data source | old claim as live stock/price |
| AI research | LM-12 | independent labeled dataset/subject expert | model validating itself or claiming authority |

## Conceptual lifecycle (not SQL schema)
1. **Claim captured**: keep origin and timestamp; quarantine unqualified source or attribution.
2. **Rights qualified by operation**: correct principal/purpose/source/recipient/processor/retention/time; unknown blocks affected use, not the entire unrelated system.
3. **Context scoped**: lot, shipment, product, jurisdiction, stage, source revision, effective interval and comparison units; unresolved yields `Unable to Verify`.
4. **Derived candidate produced**: source lineage & algorithm/model version; outputs carry protection conditions and uncertainty. Summaries do not shed source obligations.
5. **Human review / external action separately**: qualified approval and independent disclosure gate; just-in-time check prior to controllable effect.
6. **Supersession / withdrawal**: preserve prior historical evidence of what was known; mark applicability and revocation for future processing; no false universal-delete promise.
7. **Retention / deletion**: field-by-field, right-holder-, jurisdiction- and contract-qualified; legal holds and processor deletion proof require independent decision.

## Consistency categories
- **Local strongly consistent proposal**: qualification of one decision's referenced revision and audit event (implementation design to be proven).
- **Cross-context consistency**: protected reference + source version rather than direct foreign writes; stale views must be flagged.
- **External effects**: eventually observed at best unless external party confirms; may remain `Unknown/Disputed`.
- **AI material**: advisory derived claim until validated by independent reviewer/oracle; never authoritative system-of-record for commercial approval.

## Unresolved decisions
Data retention numbers, residency regions, encryption/key ownership, file storage format, multi-org tenant model, data-sharing agreements, consent/legal basis, caching/embedding policy, audit log classification, disaster recovery metrics are **OPEN**. Avoid one global rule for all jurisdictions and commodities.

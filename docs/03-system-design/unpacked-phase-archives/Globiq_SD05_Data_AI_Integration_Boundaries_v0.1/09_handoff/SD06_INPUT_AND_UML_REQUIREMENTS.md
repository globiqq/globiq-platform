# SD05 → SD06 Behavioral UML entry

**Inherited:** SD00 planned 45 diagram program, SD01 QAS, SD02 RJ-01/02 boundaries, SD03 O2 exploration/O3 conditional, SD04 LM-01…12 and IC-01…26; BA09 HC-01…12, BA06 NT-01…24.

## What SD06 should model (examples; count from SD00 catalog remains source of truth)
1. **Sequence:** scoped evidence read/revision qualification, AI extraction proposal + independent review, pre-effect authority+rights check, external effect ambiguous timeout/reconciliation.
2. **Activity:** business rule and source applicability, version supersession, rights change request, task escalation without sending, AI vs deterministic evaluation (different scenarios from sequence).
3. **State:** evidence verification status vs exchange status vs commercial disposition (do not conflate).
4. **Use Cases:** standalone RJ-02 not depending on RJ-01; separate authorized/reviewer roles and optional external party.
5. **Class (conceptual):** origin/issuer/uploader/right-holder, version/lot, RightsQualification, ScopedReview, ExternalClaim and independent authorization.
6. **Flow:** tenant/recipient rights, data lineage, provider claim attribution, exception recovery, monitoring minimization.

## Required metadata per SD06 diagram
Stable ID (SD00 plan crossref); authoritative BA source ID; diagram question; actors/owners; source scope (RJ01 or RJ02); conditional vs approved status; happy/alternate/unknown/timeout/revocation paths; forbidden inference; negative NT and QAS; code file `.puml`/`.mmd`; renderer QA evidence; reviewer signoff.

**No forced duplicate flows:** the same scenario should not be reproduced as Sequence and Activity simply to reach targets. Ask what unique question each diagram answers.

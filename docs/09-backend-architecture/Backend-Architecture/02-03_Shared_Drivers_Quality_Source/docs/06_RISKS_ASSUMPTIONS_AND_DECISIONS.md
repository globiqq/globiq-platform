# 06 — Risks, fact/assumption/unknown, and decisions

## Facts directly supported
- Latest MVP roadmap selects Document Intelligence Invoice↔Packing List and separate synthetic browse-only catalog; no Search; explicit human checks.
- D1 pack records founder-accepted policy decisions DEC-01..DEC-30 and **recommended** engineering decisions beyond them.
- GitHub `main` at recorded tree SHA has README-only app/web/worker scaffolds and documentation-integrity Python scripts; not a runnable API on this branch.
- SD01 includes 12 upstream research-wide drivers and 30 proposed QAS and explicitly unset service targets. Those documents predate current selected MVP, so do not auto-accept historical scope.
- SD09 audit says documentation prepared and build readiness BLOCKED by inherited gates.

## Assumptions used only for synthetic design
- No third-party or real customer document is processed without source and processor qualification.
- Core document storage, role decisions and audit would be trusted backend responsibilities once implemented.
- Workload measurement may begin on synthetic Invoice/Packing List fixtures, without claiming external customer value.
- Background worker isolation remains a candidate, not a committed process or broker.

## Unknowns with owners
- Which branch or local workspace holds any running Backend/Frontend code? **Founder/Backend, Mostafa**. Main alone doesn't prove none exists elsewhere.
- Actual document/page distributions, upload frequencies, active tenant counts, peak concurrence and provider limits? **Founder/Ragab/Samar**.
- Qualifying rights of real invoice uploads and external AI providers? **Competent rights owner**.
- Who can certify exact business comparison rule and independent AI ground truth? **Domain SME/Aya**.
- Who are two independent actual human recovery approvers? **Founder/Security**.
- Whether organization-wide Reviewer can access all *real customer* cases? **Founder/rights owner**.
- Retention, privacy, hosting region, availability, RPO/RTO and budget? **Founder/rights owner/Samar**.

## Decision dispositions for this stage
**No additional founder business decision was taken.** Ten dispositions in `registers/BE_STAGE_DECISIONS.csv` are `RECOMMENDED`, `OBSERVED`, `DEFERRED` or `CARRIED_ACCEPTED_SCOPE`, not a newly signed ADR. Prior D1 30 accepted policies remain unchanged.

## Risk register
| ID | Topic | Gate/class | Owner |
|---|---|---|---|
| RK-01 | Production rights & processor suitability not qualified | BLOCKER_REAL_DATA | Founder + competent Rights Owner |
| RK-02 | Real customer case confidentiality not decided | BLOCKER_REAL_DATA | Founder/Product + Rights Owner |
| RK-03 | Last-admin emergency two-human authority not staffed | BLOCKER_RECOVERY | Founder + Security |
| RK-04 | No backend/web application on main as inspected | IMPLEMENTATION_DEPENDENCY | Backend + Mostafa |
| RK-05 | No approved numeric performance/workload target | EVIDENCE_GAP | Founder + Samar |
| RK-06 | No independent AI/domain dataset oracle | EVIDENCE_GAP | Ragab + Aya + Domain SME |
| RK-07 | Cross-version/lot mapping ambiguity | SAFETY | Backend + Aya |
| RK-08 | Async revocation/hold propagation delay | SAFETY | Backend + Samar + Aya |
| RK-09 | Doc source can contain malicious prompts/active content | SECURITY | Ragab + Backend + Security |
| RK-10 | Marketplace trade-derived synthetic catalog rights unavailable | BLOCKER_CATALOG_DERIVATION | Ragab + Rights Owner |
| RK-11 | SD09 inherited build gates remain unresolved | GOVERNANCE | Founder + Aya |
| RK-12 | No measured recovery/availability budgets | OPERABILITY | Founder + Samar |

## Business-policy stop points (defer until consequential)
1. Before using actual customer documents: case-level confidentiality, source/data processor and geographic/contract rights.
2. Before advertising last-admin recovery: actual separate verifiers and proof of organization authority.
3. Before exposing external share/export or legally significant finding closure: competent business/rights approval.
All other nonconsequential technology decisions can proceed as candidate design after repo/measurement evidence without repeated founder interrupts.

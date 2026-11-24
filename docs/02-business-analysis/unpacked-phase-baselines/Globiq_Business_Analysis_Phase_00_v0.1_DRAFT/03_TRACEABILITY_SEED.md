# BA-00.3 — Discovery → BA Traceability Seed

**Status:** **Candidate research/analysis links, not approved requirements.**  
**Inputs:** `10_CONDITIONAL_HANDOFF.md`, `02_CUSTOMERS_JOURNEYS.md`, `03_EVIDENCE_LEDGER.md`, `04_OPPORTUNITIES_MARKET.md`, `05_DECISION_LOG.md`, `06_ASSUMPTION_REGISTER.md`, `07_RISK_REGISTER.md`, `09_VALIDATION_BACKLOG.md`.  
**Rule:** Evidence links are a **research trail**, not a claim that the listed source proves the feature, savings, or product acceptance. Some links are conceptual/indirect. Every consequential requirement will need a separately authored ID after analysis.

## 1. Problem → opportunity → journey crosswalk

| Discovery problem cluster | Candidate response areas | Reference journey | Confidence boundary |
|---|---|---|---|
| P-01 Partner discovery & trust | O-03, plus O-06 conditional guidance | RJ-01 | E-06 asks about fraud; E-11 seeks managed sourcing; neither proves a SaaS network or a reliable live supplier catalog. |
| P-02 Commercial decision complexity | O-04, part O-03 | RJ-01; commercial steps also touch RJ-02 | Need actual comparable quotes/cost sources; no approved landed-cost coverage. |
| P-03 Document & shipment assurance | O-01, O-05 | RJ-02 | E-04/E-10 are reported cases and INT-01 a single informal story. Cross-document error prevalence and model performance unmeasured. |
| P-04 Multi-party coordination | O-02, O-05 | RJ-02; optional RFQ collaboration in RJ-01 | Event owners, update rights, adoption, access and net benefits are not established. |

Two entry paths remain separate. Candidate business rules for RJ-01 should not create shipment-document obligations at search/RFQ stage; standalone RJ-02 must not require RJ-01 history.

## 2. Candidate BA question map

| Discovery ID | Proposed BA interpretation / needed decision | Journey | Risks | Status |
|---|---|---|---|---|
| `BR-P-01` | Define document-review vs issuer-authenticity vs external-acceptance vs physical condition vs commercial approval; actor/authority and state boundaries | RJ-02 | R-03;R-06 | Candidate |
| `BR-P-02` | What evidence at which stage by lane/commodity/contract? Missing vs not-applicable vs unable-to-verify; status and jurisdiction rules | RJ-01;RJ-02 | R-23 | Candidate |
| `BR-P-03` | Who owns data/permissions and approves sharing, revoke, expiry, invitations and recipient changes? | RJ-01;RJ-02 | R-01;R-04;R-24 | Candidate |
| `BR-P-04` | What event starts/stops a task; who owns it; what is the externally unknown state; what if notifications fail? | RJ-02 | R-08;R-25 | Candidate |
| `BR-P-05` | Provenance/time/source, inclusions/exclusions and differing currencies, units, Incoterms, data rights and lack of quotes | RJ-01 | R-05;R-15;R-18 | Candidate |
| `BR-P-06` | Who may amend what, approval quorum, effective version, simultaneous edits, rollback and dispute? | RJ-01;RJ-02 | R-07;R-16;R-17 | Candidate |
| `BR-P-07` | Issuer/uploader/inspector/receiver separation; lot/time/scope, risk-based requirement, cost/right to verify, post-arrival change | RJ-02 | R-06;R-21 | Candidate |
| `BR-P-08` | What can one actor complete legally and usefully? External read-only evidence, invited participation vs unaffiliated; incentives | RJ-01;RJ-02 | R-10;R-25 | Candidate |
| `BR-P-09` | Least privilege, cross-tenant block, approval-only acts, untrusted documents, logging without leaking sensitive content | RJ-01;RJ-02 | R-01;R-02;R-07 | Candidate |
| `BR-P-10` | Define unknown/inconclusive/stale and reviewer action; sanctions false-positive process; presentation and audit policy | RJ-01;RJ-02 | R-05;R-26 | Candidate |

The full machine-readable matrix `03_TRACEABILITY_SEED.csv` contains all supporting DQ/H/E/O links, validation refs and named work packages. Keep the distinction between **source-supporting-context** and **factually observed customer outcomes**.

## 3. Significant prospective analysis threads

### T-A — New trading relationship, explainable search and quotation

`P-01/P-02 → O-03/O-04 → RJ-01 → BR-P-05 + BR-P-10 → H-03/H-04/H-05/H-07/H-08/H-49/H-50/H-51/H-52 → R-05/R-10/R-13/R-15/R-18/R-26 → V-02 / FE-03`.

**Next BA outputs:** Need hierarchy; supplier-claim and RFQ information dictionary; comparability decision table (quantity, unit, currency, MOQ, Incoterm, effective dates, quantity verified vs claimed); out-of-date/incomplete/no results/possible duplicate/sponsored listing scenarios; human procurement authority; source-use rights register. **Never score missing data as known.**

### T-B — Already active deal, documents and physical reality

`P-03/P-04 → O-01/O-02/O-05 → RJ-02 → BR-P-01/02/04/06/07/08 → H-13…H-18/H-22…H-27/H-32…H-37/H-53/54/H-60/64…68 → R-03/04/06/07/08/16/17/21/23/24/25 → V-01/03/04/05/06 / FE-01/02/04/05`.

**Next BA outputs:** Deal-context ownership; evidence/issuer/uploader/lot/time vocabulary; stage-specific document inventory by actual context; discrepancy and amendment decision tables; review vs actual goods condition vs external acceptance state views; exception/approval and recipient models; manual/no-partner-account alternatives. No universal clearance-complete state without evidence.

### T-X — Security, rule currency, costs and business viability

`DQ-005/07/09/10 + O-06 → BR-P-03/09/10 → H-39…H-47/H-55…H-59/H-69…H-74 → R-01/02/09/12/20/24/27/28 → V-07/08/09/10 / FE-06/07`.

**Next BA outputs:** actor-data-rights matrix, sensitive actions list, delegated authority decisions, source/expiry/permission policy, economic buyer map, measurement plan, revenue/cost alternative matrix. No self-authorized AI or legal confirmation.

## 4. Traceability completeness vs truth

- **Seed coverage:** 10/10 `BR-P` questions mapped, `RJ-01` and `RJ-02` covered, all six O opportunity IDs represented directly or in crosswalk. This is *mapping coverage*, not requirements completeness.
- **Not yet produced:** full source pinpoint links, real-user approval of business processes, complete decision/rule table, verified NFR numeric thresholds, representative data or commercial validation.
- **Promotion gate:** an item moves to an actual BR/StR/FR/NFR only after statement, rule boundaries, authority, rationale, exceptions, verifiability and owner are identified; confidence/status remains explicit. Some candidate questions will be split, merged or rejected.
- **Anti-orphan checks:** every significant approved requirement must link back to a need/approved policy/constraint; every approved core need must have a response/deferred rationale; changes propagate to rules, models and tests.

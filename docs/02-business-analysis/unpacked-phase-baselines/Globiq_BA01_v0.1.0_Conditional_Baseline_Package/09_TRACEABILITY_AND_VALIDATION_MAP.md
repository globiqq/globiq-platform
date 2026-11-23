# BA-01.9 — Evidence → Need → Capability → Objective → Validation Traceability

## 1. Traceability semantics

The attached `09_TRACEABILITY_REGISTER.csv` is the filterable base. Every reference below is to a **Discovery record or a founder analytical decision**, not a statement that the underlying business hypothesis is validated. A decision approves a research/analysis choice, not the customer market outcome. Many-to-many links are intentional; verify source definitions before promotion to requirement.

`Discovery Source + Evidence Limit → Problem / Opportunity → Business Need → Capability → Business Objective / Metric → Validation → Risk / Pending Authority`.

## 2. Primary business threads

| BA thread | Source / evidence status | Need | Capabilities | Outcomes / Validation |
|---|---|---|---|---|
| T-01 Business context | P-03, RJ-02; R-16/17; founder BA-01-D03 | BN-01 | BC-01 + BC-02 | BO-02/03; SC-01/02; V-01/03 |
| T-02 Evidence provenance | DQ-008/09/10, BR-P-01/07; single case reports ≠ verified truth | BN-02 | BC-02 | BO-03/05; SC-03/04/07; V-03/04 |
| T-03 Material exception | P-03, H-54; founder BA-01-D04 | BN-03 | BC-01/02/03 and cross-cutting policy | BO-03/04; SC-01/02/10; V-03 |
| T-04 Authority | DQ-005, BR-P-06/09, BA-01-D04 | BN-04 | BC-04 + BC-05 | BO-02/05; SC-05/06/08; V-01/09 |
| T-05 Resolution | P-04, O-02, H-22/24/25, BA-01-D05 | BN-05/06 | BC-05/06 | BO-01/02/04/05; SC-05/06/12; V-01/05 |
| T-06 Independent value | DQ-007, H-64, R-09 | BN-07 | BC-07, supported by BC-01...06 | BO-01/06; SC-09; V-05/07/08 |
| T-07 Optional collaboration | DQ-007, H-65, R-01/04/24 | BN-08 | BC-08 + BC-04/06 | BO-05/06; V-06/09 |
| T-08 Outcome economics | O-01/02, BM-01/02, R-09/14 | BN-05/07 | BC-09 cross-cutting | BO-01/06; V-01/05/07/08 |
| T-09 Physical/external truth | DQ-008/10, BR-P-01/07, R-03/06/21/22/25 | BN-02/03/06 | BC-02/03/06 | BO-03/05; SC-03/04/11; V-04 |
| T-10 Prior strategic scope | DQ-004/005/006/012/013 | All bounded by context | Scope guardrails | V-10 + gate review; no MVP |

## 3. Coverage and orphan detection rules

- Every BN has at least one source hypothesis/decision, at least one BC, a proposed BO and a validation path. Numeric success thresholds are all TBD pending metric owner approval.
- Every core BC is connected to at least one BN and at least one risk of misuse; BC-09 is a measurement enabler, not a standalone end-user need.
- No external source or community event is cited as validated case prevalence or WTP.
- No approved BA-01 direction is promoted to functional requirement or production policy without explicit future review.
- BA-02/04/05 authors should extend the CSV with confirmed policy owner, requirement IDs and acceptance cases rather than silently modifying foundational meaning.

## 4. Example chain with truth boundaries

`E-10 [one reported CargoX/Nafeza issue, cause not verified] → P-04 [coordination problem hypothesis] → H-22/H-25 [unvalidated] → BN-05 [candidate] → BC-05 [candidate capability] → BO-02 [target outcome, no numeric baseline] → V-01/V-05 [pending] → R-08/R-25 [external no-response/status unavailability]`.

A favorable founder decision on BC-05 does not transform E-10 into measured market prevalence. If V-05 shows negative net benefit, change BN/BC/value priority by formal impact analysis.

## 5. Rules and test relationship

`BA-01-D04 → BR-C-01/02/19 → SC-01/02/10 → BA-04 qualified decision tables → BA-05 testable requirements`.  
`BA-01-D05 → BR-C-09/10/11/20 → SC-05/06 → BA-04 separate case/task lifecycles → BO-02 and K-03 denominator control`.

**Remaining blockers:** buyer actual authority, rule source/precedence, legal/regulatory applicability, accessible evidence, signed privacy/data rights, AI accuracy, external update authority, numerical targets, commercial price and scope.

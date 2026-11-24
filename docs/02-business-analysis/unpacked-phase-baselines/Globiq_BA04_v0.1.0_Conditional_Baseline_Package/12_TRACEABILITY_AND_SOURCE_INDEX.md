# BA-04.12 — Controlled Source Index, Rule Lineage & Verification Limits

## Source-control statement

The actual source files below were inspected from the project working environment. The SHA-256 checksums make them locatable and protect against accidental file substitution, **not** a certification that their anecdotes are factual or available for lawful production use. Discovery `DQ-013` provisional acceptance is as recorded in BA-01; older BA-00 and original project proposal are not silently made authoritative over Discovery/BA-01/02/03. Founder's D01..D06 discussion on 2026-10-22 is a direct source of scope decisions, not a client mandate.

| Source ID | File | SHA-256 prefix | Caution |
| --- | --- | --- | --- |
| SRC-BA01-RULES | 07_CANDIDATE_BUSINESS_RULES_AND_DECISIONS.md | c036a31d23ee | Prior conditional analytical source; NOT field verification |
| SRC-BA01-CASE | 06_BUSINESS_CONCEPTS_AND_SCENARIOS.md | 08c37d703ba5 | Prior conditional analytical source; NOT field verification |
| SRC-BA01-VAL | 04_VALUE_PROPOSITION_OBJECTIVES_AND_METRICS.md | 013ce49b6fce | Prior conditional analytical source; NOT field verification |
| SRC-BA02-RULES | 08_CANDIDATE_BUSINESS_RULES.md | 8198fec765e2 | Prior conditional analytical source; NOT field verification |
| SRC-BA02-OWN | 09_DECISION_AND_DEPENDENCY_REGISTER.md | 4c39d7227f38 | Prior conditional analytical source; NOT field verification |
| SRC-BA02-DELEG | 05_DELEGATION_AND_APPROVAL_GOVERNANCE.md | 630af22f7923 | Prior conditional analytical source; NOT field verification |
| SRC-BA02-EVID | 04_EVIDENCE_RIGHTS_AND_SHARING.md | 962282bc9181 | Prior conditional analytical source; NOT field verification |
| SRC-BA03-PROC | 03_RP01_CANDIDATE_ASIS_WALKTHROUGH.md | 8a589d21f792 | Prior conditional analytical source; NOT field verification |
| SRC-BA03-STATE | 05_QUALIFICATION_DECISIONS_AND_STATES.md | 67fd8a344a81 | Prior conditional analytical source; NOT field verification |
| SRC-BA03-FAIL | 06_FAILURE_PATHS_AND_RECOVERY.md | 28f8ac120592 | Prior conditional analytical source; NOT field verification |
| SRC-BA03-OPEN | 11_DECISIONS_OPEN_ITEMS_AND_RISKS.md | 47107f1bba8f | Prior conditional analytical source; NOT field verification |
| SRC-BA03-VAL | 08_ASIS_VALIDATION_PROTOCOL.md | cd9d7fa96edf | Prior conditional analytical source; NOT field verification |
| SRC-BA03-MET | 10_MEASUREMENT_AND_VALUE_INTEGRITY.md | acf8ae3da175 | Prior conditional analytical source; NOT field verification |
| SRC-BA03-TRACE | 12_TRACEABILITY_AND_COVERAGE.md | a972e4748aa3 | Prior conditional analytical source; NOT field verification |
| SRC-DISC-JOURNEY | _review_02_CUSTOMERS_JOURNEYS.md | 0377b9925aa9 | Prior conditional analytical source; NOT field verification |
| SRC-DISC-EVIDENCE | _review_03_EVIDENCE_LEDGER.md | b17eea8635ec | Prior conditional analytical source; NOT field verification |
| SRC-DISC-VALIDATION | _review_09_VALIDATION_BACKLOG.md | c4ed442bed73 | Prior conditional analytical source; NOT field verification |
| SRC-BA-SKILL | Business-Analysis-Skill.md | 0313c8e16cef | Prior conditional analytical source; NOT field verification |


## Lineage map of all rule families

| Target | Trace linkage | Control |
| --- | --- | --- |
| RF-01/DC-01 | BA-01 BR-C-01/03/04/15 → BA-03 DP-01 → BA-04 RC-01…06 | Competent document/trade owner required |
| RF-02/DC-02 | BR-C-02/03/06/11; BA02-BRP-09/10 → RC-07…14 | Evidence sufficiency decision-specific |
| RF-03/DC-03 | BA-01-D04; BA03-DP-03 → RC-15…19 | Materiality owner required |
| RF-04/DC-04 | BA-03-D03/D04; BA03-CQ-01..06 → RC-20…24 | Open case rule remains unapproved |
| RF-05/DC-05 | BA-02-D03/D04; BRP delegation → RC-25…29 | Live grant unproved |
| RF-06/DC-06 | BA-02-D02; BR-C-13; BA02-BRP-08/16 → RC-30…34 | Disclosure right independent |
| RF-07/DC-07 | BA-02-D01; BR-C-12/14 → RC-35…39 | Claim not automatic legal effect |
| RF-08/DC-08 | BA-01-D05; BA-04-D06; BR-C-20 → RC-40…45 | Admin close not resolution |


## Row-level trace schema

`registers/TRACEABILITY_REGISTER.csv` contains each upstream ID to candidate rule or open dependency, decision-domain ID and linked negative-test pointer. Semicolon-delimited source groups represent cited upstream concepts, not proof that exact candidate wording appears verbatim in a source. `RULE_NORMALIZATION_MAP.csv` records semantic overlap with intact original IDs. References such as `BA04-RC-30` point to an **author-considered candidate formulation**, not a client-approved policy.

## Claims outside the present evidence boundary

- No direct observed real importer RP-01 events or measured prevalence/frequency/bottleneck impact.
- No competent acceptance of client policies, legal precedence, operational timeouts, cargo/inspection validity or external government effect.
- No buyer WTP, cost-savings, chosen TO-BE A/B/C/D or MVP.
- No validated ML extractor, threshold, authorization engine, security verification, inspection provider or independent issuer attestation.
- No proof that source licensing and privacy allow production sharing of specific trade documents.

## Evidence/decision change procedure

New evidence creates a new scoped source record with owner and legal access basis, identifies exact impacted RC/DC/OD/test, captures previous vs new policy and date, and requests competent signoff before altering executable requirements. Do not rewrite prior founder choices or decisions historically. See `10_RULE_OWNERSHIP_AND_CHANGE_CONTROL.md`.

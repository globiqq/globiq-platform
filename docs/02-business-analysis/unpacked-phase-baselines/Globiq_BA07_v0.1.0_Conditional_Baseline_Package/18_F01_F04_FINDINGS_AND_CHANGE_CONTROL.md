# BA07-07 — Controlled Findings F-01…F-04 and Change Impact

> **CONTROL — FOUNDER-APPROVED CONDITIONAL ANALYTICAL BASELINE.** BA-07-D01…D06 and BA07-07 analytical sign-off authorize controlled documentation only. No winner, selected TO-BE, MVP, roadmap, build backlog, technology, architecture, AI model, new client rights, numerical targets, paid demand, passed test or consequential autonomous action. V-01…10, G-03, BA05-OD-30, QR-004/014/024, buyer/WTP, data rights and inherited gates remain open.

| Finding | Source observation | BA-07 mitigation | Not-closed item |
| --- | --- | --- | --- |
| F-01 | NT-13, NT-14, NT-17 appear in NT register but have no direct BA-06 master TR link | Add BA-07 supplemental links to GT-01/HOC-01, cite original source; propose future BA-06 patch, do not mutate prior baseline | CARRIED-FORWARD MITIGATION; ORIGINAL BA-06 STILL UNCHANGED |
| F-02 | QR-004, QR-014, QR-024 lack direct candidate verification scenario | Map to rights, standalone, derivative-report tests as candidate coverage; retain missing direct AC and unexecuted status | CARRIED-FORWARD; NOT CLOSED |
| F-03 | V-04 and V-10 not prominently represented in prior BA-07 cross-links | Add direct V-04/10 mapping to tests, packages, rights and segment relevance | RESOLVED IN BA-07 DOCUMENTATION; FIELD VALIDATION OPEN |
| F-04 | Evidence verdicts, P0..P4 research stages and delivery authorizations previously vulnerable to conflation | Normalize three independent state columns and keep C+ variant/RJ-01 track types distinct | RESOLVED AS DOCUMENT MODEL; NO TECH STATE MACHINE |


## F-01: inherited BA-06 gap, explicit lineage
The BA-06 `NEGATIVE_TEST_REGISTER.csv` contains NT-13/14/17, but its master trace has no direct references to those test IDs. The source BA-06 *already* contains relevant GT-01 and HOC-01 mappings in individual test records. BA-07 adds **SUPPLEMENTAL** `NT-13 → GT-01`, `NT-14 → GT-01`, `NT-17 → HOC-01`, labels them as cross-phase improvement and recommends a separate BA-06 patch/version after change review. Original BA-06 remains unchanged, and the 875 old links are not retroactively described as fully complete.

## F-02: inherited BA-05 acceptance debt
QR-004 (Rights Protected), QR-014 (Standalone Adoption), QR-024 (Rights-aware Reporting) each lack direct verified acceptance scenario coverage in BA-05. BA-07 FT, EQ, V-05 and rights references are **candidate research leads only**; direct coverage and competent oracle approval remain BA-08/BA-05 controlled follow-ups.

## F-03: previously underrepresented V-04 and V-10
`VALIDATION_BACKLOG_MAP.csv` explicitly includes inspection report issuer verification/source claims via FT-08/11 and V-04, and first lane/segment constraints via V-10 for RJ-01 and RJ-02 packages. Documentation cross-link is addressed; research remains entirely open.

## F-04: state normalization
State dimensions `Evidence_Verdict`, `Research_Stage`, `Delivery_Decision` kept independent in `STATE_TERMINOLOGY_REGISTER.csv`. C+ is a *variant*, SP-RJ01 a *separate research track*, while A/B/C/D are actual alternatives on RP-01. P4 does not imply Scope Approval.

## Controlled correction rule
Never silently rewrite an inherited conditional baseline. Record defect, source ID/hash, affected link, suggested change, owner and impact; issue scoped patch to the origin baseline only after corresponding approval. Treat qualitative gaps as open; do not inflate test coverage or pass counts.

# Candidate Architectural Drivers — extracted from BA; not selected technical solutions

These are **design questions/drivers**, not evidence that a particular architecture, NFR target, or implementation is approved.

| ID | Design pressure | Anchor | Evaluation question | Open dependency |
|---|---|---|---|---|
| AD-01 | Cross-organization isolation and data rights | HC-05; QR-004; QR-024; UP-006/021 | Can one party view only authorized evidence and derived results even after revocation? | G06-02; BA05-OD-07/13 |
| AD-02 | Independent authority | HC-04; FR-011/012; QR-009/015 | Can we distinguish assignee, grantor, approver and effective/time-bound delegation? | BA05-OD-31; G04-05 |
| AD-03 | Multiple statuses not one shipment boolean | HC-06/07; FR-014/015/021/023/027 | Are sent, delivered, responded, corrected, verified, closed and resolved independent facts? | QF-02/03/07 |
| AD-04 | Historical provenance/version applicability | HC-01/02; FR-001…005; QR-001/002/006 | Can a decision be reconstructed using then-effective evidence and agreement versions? | G-03; G06-02 |
| AD-05 | Fallible/hostile unstructured inputs | HC-10; NT-07/08/19 | Does prompt injection or empty/unreadable upload fail safely without external action? | G06-03/04/05 |
| AD-06 | Deterministic logic vs AI | AO-01…10; NT-13/14/17 | Can AI be compared against process-only/rules baseline using independent, entitled Ground Truth? | G06-02/03/04 |
| AD-07 | Partial failure and uncertain external effects | HC-06; FR-014/015; UP-018 | Does a lost acknowledgement avoid falsely marking externally accepted status? | QF-02/03; CP-01/02 |
| AD-08 | Standalone value without partner adoption | HC-09; QR-014; V-05/06 | Does internal review remain helpful where outside parties decline portal access? | G05-03; V-05/06 |
| AD-09 | Throughput and human burden vs alerts | HC-08; FR-008/018; QR-007/016 | Does review reduce full human effort including false positives and partner workload? | V-08; G05-04 |
| AD-10 | Geography/contract specificity | Discovery RJ-02; G04-03 | Can decision logic be scoped to jurisdiction, agreement, product and effective policy? | G04-03/04 |
| AD-11 | RJ01 independence + fresh matching sources | HC-11; V-02/10 | Does discovery work without requiring execution and vice versa? | V-02; V-10 |
| AD-12 | Physical vs documentary truth | Discovery RJ-02; V-04 | Can inspection evidence be attributed without pretending upload proves physical condition? | V-04 |

**Needed next:** convert these into quality attribute scenarios: stimulus, environment, response, measure, evidence baseline, owner and test method. Do not insert numeric SLA without a grounded performance constraint or explicit design hypothesis.

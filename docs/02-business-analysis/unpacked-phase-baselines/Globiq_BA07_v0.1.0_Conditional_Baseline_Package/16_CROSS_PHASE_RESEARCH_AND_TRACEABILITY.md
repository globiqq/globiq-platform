# BA07 — Cross-phase Lineage, Coverage & Validation Register

> **CONTROL — FOUNDER-APPROVED CONDITIONAL ANALYTICAL BASELINE.** BA-07-D01…D06 and BA07-07 analytical sign-off authorize controlled documentation only. No winner, selected TO-BE, MVP, roadmap, build backlog, technology, architecture, AI model, new client rights, numerical targets, paid demand, passed test or consequential autonomous action. V-01…10, G-03, BA05-OD-30, QR-004/014/024, buyer/WTP, data rights and inherited gates remain open.

## 1. Inherited source chain
`Discovery V-01…10 → BA-01 BN/BC/K-01…10 → BA-02 Rights/Delegation → BA-03 RP-01 and A/B/C/D → BA-04 DC-01…08 → BA-05 80 candidate STQ/FR/QR → BA-06 IR/DS/DQ/AO/NT → BA-07 candidate alternatives/value/research packages.`

This is an analytical lineage—not evidence that original customers accepted every intermediate conclusion.

## 2. Detailed requirement mapping
- Original BA-05 **80 statement IDs** are intact, with their original `Normalization_Group`; 59 statements carry an N-group with inherited BA-05 Alternative Fit; **21 QR have source group `cross-cutting decision guardrail` without an inherited N-group fit**. BA-07 adds supplemental contextual rows for those QR, explicitly not presented as source fit. The full 80 × A/B/C/D is 320 candidate comparisons, with distinct provenance.
- `REQUIREMENT_PACKAGE_COVERAGE_REGISTER.csv` records per-statement candidate contextual approach; no mandatory software implementation is implied for A.
- `TRACEABILITY_REGISTER.csv` connects: six founder decisions; EF and TB to four alternatives; all 80 requirements to packages and canonical N groups; BC-01…09 to the four alternatives; AO-01…10 to relevant studies; FT/VE/DEP/validation to their antecedents; four review findings and explicit supplemental BA-06 links.
- Link status is **ANALYTICAL CANDIDATE — NOT VALIDATED** unless a specific founder method is separately marked approved.

## 3. Discovery backlog coverage V-01…10
| ID | Question | Affected BA07 links | Status |
| --- | --- | --- | --- |
| V-01 | Actual problem, work, role and baseline | RP-01;SP-A;SP-B;SP-C;SP-D;K-01 | FIELD PENDING |
| V-02 | Better supplier discovery | SP-RJ01;AO-08 | FIELD/DATA PENDING |
| V-03 | Document AI correctness | SP-B;SP-C;AO-01;AO-02 | TEST PENDING |
| V-04 | Inspection evidence authenticity/scope | FT-08;FT-11;SP-A;SP-B;SP-C;SP-D | RESEARCH/FIELD PENDING |
| V-05 | Standalone value | SP-B;SP-C;SP-C+;BC-08;K-08 | FIELD PENDING |
| V-06 | Incremental collaboration value | SP-C+;BC-08 | FIELD PENDING |
| V-07 | Buyer and WTP | VE-07;VE-08;TB-04 | FIELD PENDING |
| V-08 | Unit economics | K-10;VE-09;SP-C | TEST PENDING |
| V-09 | Agent safety and usefulness | AO-09;AO-10;G06-05 | TEST PENDING |
| V-10 | First lane/segment | SP-RJ01;SP-A;SP-B;SP-C;SP-D | OPEN |


**F-03 correction:** `V-04` explicitly links inspection evidence to FT-08/11 and A/B/C/D where relevant. `V-10` explicitly links lane/segment choice to SP-RJ01 and RP-01 options; neither has been executed.

## 4. F-01 BA-06 supplemental traces (not back-edit)
| BA-06 Test | BA-07 supplemental reference | Status |
|---|---|---|
| NT-13 | GT-01 — test split / leakage prevention | BA-06 original unchanged; future controlled patch suggested |
| NT-14 | GT-01 — independent non-circular oracle | BA-06 original unchanged; future controlled patch suggested |
| NT-17 | HOC-01 — reviewer comprehension | BA-06 original unchanged; future controlled patch suggested |

## 5. F-02 BA-05 missing direct scenario coverage
| ID | Original gap | BA-07 research lead | Closure boundary |
| --- | --- | --- | --- |
| QR-004 | Evidence rights protected | DC-06;G06-02;FT-06;EQ-02 | Candidate test leads only; direct acceptance oracle remains absent |
| QR-014 | Standalone adoption | V-05;SP-C;FT-07 | Candidate standalone study only; direct AC remains absent |
| QR-024 | Rights-aware reporting | DC-06;G06-02;FT-06;NT-09 | Candidate rights-of-derived-output testing; direct AC remains absent |


These are **research/test leads**, not direct BA-05 AC passes. BA-08 must audit original verification coverage and decide whether to issue controlled updated scenarios.

## 6. Source indexing and lineage verification
Every trace row identifies a source reference or controlled founder decision. Source SHA-256 register pins original inputs. Invalid and unresolvable references detected at release must be logged, not auto-corrected to plausible IDs.

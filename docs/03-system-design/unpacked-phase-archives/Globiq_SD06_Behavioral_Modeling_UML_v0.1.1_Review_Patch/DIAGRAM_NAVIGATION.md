# Globiq SD-06 — Diagram Navigation & Review Index

> Source of truth = per-diagram `.md` explainer + corresponding editable `.puml` / `.mmd` source. The single handbook is **compiled** and should not be manually edited.

**Status:** Exploratory / Candidate · **Selected business alternative:** none · **Build:** not authorized.

## Diagram inventory
- **Sequence:** 15
- **Activity:** 15
- **UseCase:** 2
- **State:** 3
- **Class:** 1
- **SystemFlow:** 7
- **DataFlow:** 1
- **AIFlow:** 1

## Layers and one-click diagram + explainer

### SEQUENCE · Cross-party timing

- **UML-SQ-01** — Register existing trade context (RJ-02) · [Sequence source](03_diagrams/sequence/UML-SQ-01.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-01.md) · `HC-01;FR-001;RJ-02`
- **UML-SQ-02** — Register document revision and supersession · [Sequence source](03_diagrams/sequence/UML-SQ-02.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-02.md) · `HC-01;HC-02;FR-003;QR-006`
- **UML-SQ-03** — Scoped evidence read with rights check · [Sequence source](03_diagrams/sequence/UML-SQ-03.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-03.md) · `HC-05;QR-004;UP-006`
- **UML-SQ-04** — Optional AI extraction with uncertainty · [Sequence source](03_diagrams/sequence/UML-SQ-04.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-04.md) · `HC-02;AO-01;NT-07;G06-04`
- **UML-SQ-05** — Review observation to candidate case · [Sequence source](03_diagrams/sequence/UML-SQ-05.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-05.md) · `HC-03;FR-006;FR-009;AC-011`
- **UML-SQ-06** — Time-scoped delegated action confirmation · [Sequence source](03_diagrams/sequence/UML-SQ-06.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-06.md) · `HC-04;FR-011;FR-012;QR-015`
- **UML-SQ-07** — Notification send and transport evidence · [Sequence source](03_diagrams/sequence/UML-SQ-07.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-07.md) · `HC-06;FR-014;QF-02`
- **UML-SQ-08** — External response as attributed claim · [Sequence source](03_diagrams/sequence/UML-SQ-08.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-08.md) · `HC-06;FR-015;QF-03`
- **UML-SQ-09** — Correction submission and independent verification · [Sequence source](03_diagrams/sequence/UML-SQ-09.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-09.md) · `HC-07;FR-021;FR-023`
- **UML-SQ-10** — Administrative closure with remaining obligations · [Sequence source](03_diagrams/sequence/UML-SQ-10.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-10.md) · `HC-07;FR-025;FR-027;AC-032`
- **UML-SQ-11** — AI versus deterministic baseline evaluation · [Sequence source](03_diagrams/sequence/UML-SQ-11.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-11.md) · `HC-10;G06-02;G06-03;NT-13;NT-14`
- **UML-SQ-12** — Buyer need to evidence-labelled candidates (RJ-01) · [Sequence source](03_diagrams/sequence/UML-SQ-12.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-12.md) · `HC-11;RJ-01;V-02`
- **UML-SQ-13** — RFQ offer exchange with human selection · [Sequence source](03_diagrams/sequence/UML-SQ-13.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-13.md) · `RJ-01;V-02`
- **UML-SQ-14** — Revocation between queue and effect · [Sequence source](03_diagrams/sequence/UML-SQ-14.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-14.md) · `HC-04;HC-05;QR-015;UP-021`
- **UML-SQ-15** — Inspection report attribution & scope · [Sequence source](03_diagrams/sequence/UML-SQ-15.puml) · [Detailed flow explanation](04_explainers/sequence/UML-SQ-15.md) · `RJ-02;V-04;HC-02`

### ACTIVITY · Decision and process logic

- **UML-AC-01** — SP-A process-only comparator · [Activity source](03_diagrams/activity/UML-AC-01.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-01.md) · `SP-A;V-01;G-03`
- **UML-AC-02** — SP-B bounded review option gates · [Activity source](03_diagrams/activity/UML-AC-02.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-02.md) · `SP-B;HC-03;V-03`
- **UML-AC-03** — SP-C coordinated case viability · [Activity source](03_diagrams/activity/UML-AC-03.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-03.md) · `SP-C;HC-09;V-05`
- **UML-AC-04** — SP-C+ optional collaborator eligibility · [Activity source](03_diagrams/activity/UML-AC-04.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-04.md) · `SP-C+;HC-09;QR-014;V-06`
- **UML-AC-05** — SP-D incumbent/managed alternative · [Activity source](03_diagrams/activity/UML-AC-05.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-05.md) · `SP-D;V-01;V-07`
- **UML-AC-06** — Direct comparison versus reconciliation · [Activity source](03_diagrams/activity/UML-AC-06.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-06.md) · `FR-002;HC-02;AC-003`
- **UML-AC-07** — Evidence sufficiency & authenticity unknown · [Activity source](03_diagrams/activity/UML-AC-07.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-07.md) · `FR-004;FR-005;QR-003`
- **UML-AC-08** — Materiality and owner-policy fallback · [Activity source](03_diagrams/activity/UML-AC-08.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-08.md) · `HC-03;G04-03;FR-009`
- **UML-AC-09** — Independent action versus disclosure eligibility · [Activity source](03_diagrams/activity/UML-AC-09.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-09.md) · `HC-05;QR-004;QR-010;QR-024`
- **UML-AC-10** — Pending deadline and escalation qualification · [Activity source](03_diagrams/activity/UML-AC-10.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-10.md) · `FR-016;HC-06;UP-018`
- **UML-AC-11** — Competing positions reconciliation · [Activity source](03_diagrams/activity/UML-AC-11.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-11.md) · `FR-017;FR-024;HC-07`
- **UML-AC-12** — Risk-based inspection decision tree · [Activity source](03_diagrams/activity/UML-AC-12.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-12.md) · `RJ-02;V-04`
- **UML-AC-13** — Offer cost known/estimated/missing · [Activity source](03_diagrams/activity/UML-AC-13.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-13.md) · `RJ-01;V-02`
- **UML-AC-14** — Independent test and oracle eligibility · [Activity source](03_diagrams/activity/UML-AC-14.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-14.md) · `HC-10;G06-02;G06-03;G06-04;FT-12`
- **UML-AC-15** — Source / policy version impact assessment · [Activity source](03_diagrams/activity/UML-AC-15.puml) · [Detailed flow explanation](04_explainers/activity/UML-AC-15.md) · `BA09-06;QF-01;CP-01;CP-04`

### UML SUPPORT + SYSTEM/DATA/AI FLOWS

- **UML-UC-01** — RJ-01 goal boundaries · [UseCase source](03_diagrams/usecase/UML-UC-01.puml) · [Detailed flow explanation](04_explainers/usecase/UML-UC-01.md) · `RJ-01;HC-11;V-02`
- **UML-UC-02** — RJ-02 existing trade goals · [UseCase source](03_diagrams/usecase/UML-UC-02.puml) · [Detailed flow explanation](04_explainers/usecase/UML-UC-02.md) · `RJ-02;HC-01;HC-04`
- **UML-ST-01** — Review observation state distinctions · [State source](03_diagrams/state/UML-ST-01.puml) · [Detailed flow explanation](04_explainers/state/UML-ST-01.md) · `HC-03;FR-005;QR-012`
- **UML-ST-02** — External exchange observation status · [State source](03_diagrams/state/UML-ST-02.puml) · [Detailed flow explanation](04_explainers/state/UML-ST-02.md) · `HC-06;FR-014;FR-015;QF-02`
- **UML-ST-03** — Independent correction, case and business axes · [State source](03_diagrams/state/UML-ST-03.puml) · [Detailed flow explanation](04_explainers/state/UML-ST-03.md) · `HC-07;FR-021;FR-023;FR-027`
- **UML-CL-01** — Conceptual domain vocabulary · [Class source](03_diagrams/class/UML-CL-01.puml) · [Detailed flow explanation](04_explainers/class/UML-CL-01.md) · `BA09-06;HC-01;HC-05`
- **SYS-FL-01** — Conceptual context and trust boundaries · [SystemFlow source](03_diagrams/systemflow/SYS-FL-01.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-01.md) · `HC-05;HC-11;BA09-06`
- **SYS-FL-02** — Action versus disclosure independence · [SystemFlow source](03_diagrams/systemflow/SYS-FL-02.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-02.md) · `HC-04;HC-05;QR-004`
- **SYS-FL-03** — SP-A/B/C/D alternative comparison · [SystemFlow source](03_diagrams/systemflow/SYS-FL-03.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-03.md) · `SP-A;SP-B;SP-C;SP-D`
- **SYS-FL-04** — Independent RJ-01 and RJ-02 · [SystemFlow source](03_diagrams/systemflow/SYS-FL-04.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-04.md) · `RJ-01;RJ-02`
- **SYS-FL-05** — Data rights and source lineage · [DataFlow source](03_diagrams/dataflow/SYS-FL-05.mmd) · [Detailed flow explanation](04_explainers/dataflow/SYS-FL-05.md) · `HC-10;IR-001;DS-01;G06-02`
- **SYS-FL-06** — AI versus deterministic research boundary · [AIFlow source](03_diagrams/aiflow/SYS-FL-06.mmd) · [Detailed flow explanation](04_explainers/aiflow/SYS-FL-06.md) · `HC-10;G06-03;G06-04;NT-13`
- **SYS-FL-07** — Multi-axis status truth map · [SystemFlow source](03_diagrams/systemflow/SYS-FL-07.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-07.md) · `HC-06;HC-07;QR-019`
- **SYS-FL-08** — Diagram / ADR promotion gates · [SystemFlow source](03_diagrams/systemflow/SYS-FL-08.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-08.md) · `BA09-06;TB-01;TB-04`
- **SYS-FL-09** — External unknown and recovery · [SystemFlow source](03_diagrams/systemflow/SYS-FL-09.mmd) · [Detailed flow explanation](04_explainers/systemflow/SYS-FL-09.md) · `HC-06;UP-018;QF-03`

## Suggested diagram review order (architectural narrative)

1. Start at SYS-FL-01 / UML-UC-02 / UML-CL-01 (system, user goals, domain).
2. Move to SYS-FL-04 then UML-SQ-01 and UML-SQ-12 (independent journeys).
3. Review source and rights: UML-SQ-02, UML-SQ-03, UML-AC-07, UML-AC-09, SYS-FL-05.
4. Review case dynamics: UML-SQ-05, UML-SQ-06, UML-SQ-09/10, UML-ST-01/03.
5. Review communication failure: UML-SQ-07/08/14, UML-ST-02, SYS-FL-09.
6. Review AI boundary: UML-SQ-04/11, UML-AC-14, SYS-FL-06.
7. Check business intervention alternatives AC-01…05 and option flow; finish with governance AC-15 / SYS-FL-08.

The 15 Sequence and 15 Activity topics have **no one-for-one duplicated scenario**. Cross-views complement each other while answering distinct questions; see `02_catalog/DIAGRAM_RELATIONSHIPS.csv`.

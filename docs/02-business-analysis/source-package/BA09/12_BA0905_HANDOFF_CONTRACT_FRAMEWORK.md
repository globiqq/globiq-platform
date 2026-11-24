# BA09-05 — Business-to-System-Design Handoff Contracts (HC-01…12)
> **CONTROLLED CONDITIONAL BA-09.** User delegated continuation, final document compilation and release after QA on 2026-10-25. BA-09-D01…D07 are **analytical methods adopted under delegation**, NOT individually founder-voted decisions. BA-01…08 original conditional baselines are UNCHANGED. No customer-validated AS-IS, chosen A/B/C/D, approved TO-BE/MVP, rights, source access, test execution, signed oracles, AI model or architecture/build authorization. All source-stage open decisions, V-01…10, BA07 F-01, BA08 QF-01…11 and CP-01…04 retain their status.

## Two-lane handoff
**Lane A — Conditional Knowledge + Exploration:** receive provenance and invariants; compare conceptual approaches/UML hypotheticals, estimate feasibility and surface unresolved dependencies. **Lane B — Committed Architecture/Build:** unavailable without selected approved scope, confirmed business policies and rights where applicable, justified design choice and separate owner/build authorization.

## Required contract fields
Handoff ID; business concern; source IDs/versions; original/source status; applicability and alternative scope; business invariant; conditional assumptions; authority/rights; relevant tests/oracle and negative paths; QF/CP links; explicit open gates; permitted exploratory studies; forbidden inference; role owner; return-to-BA trigger; approval provenance. This is a **handoff template**, not product database schema.

## Contracts and blockers (all roles have rows)
| Handoff_ID | Concern | Source_Anchors | Verification_Anchors | Inherited_Blockers |
| --- | --- | --- | --- | --- |
| HC-01 | Trade document identity & context | BN-01;DC-01;STQ-001;FR-001;IR-001 | AC-001;AC-002;UP-001;UP-002 | G-03;V-01;BA05-OD-01 |
| HC-02 | Revision, comparative evidence and uncertainty | BN-02;DC-02;FR-002;FR-003;QR-003 | AC-003;AC-005;AC-006;NT-07 | G06-02;G06-03;QR-004 |
| HC-03 | Materiality, exception and case qualification | BN-03;DC-03;FR-006;FR-009;QR-012 | AC-008;AC-011;AC-012;NT-05 | G04-03;G04-04 |
| HC-04 | Delegation and authorized action | BN-04;DC-04;DC-05;FR-011;FR-012 | AC-014;AC-016;NT-17 | BA05-OD-31;G04-05 |
| HC-05 | Rights-protected source and disclosure | BN-02;DC-06;QR-004;FR-013;QR-024 | AC-015;AC-020;UP-006;UP-021 | QR-004;QR-024;G06-02 |
| HC-06 | Exchange and external claims | STQ-014;STQ-015;FR-014;FR-015;DC-07 | AC-017;AC-018;AC-019;UP-018 | QF-02;QF-03;CP-01;CP-02 |
| HC-07 | Resolution, correction and closure | BN-05;BN-06;DC-08;FR-023;FR-027 | AC-023;AC-026;AC-027;AC-032;AC-033 | QF-07;CP-03 |
| HC-08 | Full-burden operations and commercial value | BN-07;K-01;K-03;K-09;K-10;FR-008;QR-016 | AC-010;AC-033;FT-12 | V-05;G05-04;QF-01 |
| HC-09 | Standalone adoption & optional collaboration | BN-08;QR-014;SP-C;SP-C+ | V-05;V-06;FT-07 | QR-014;G05-03 |
| HC-10 | AI source qualification and ground truth | AO-01;AO-10;GT-01;DS-01;IR-001 | NT-13;NT-14;NT-17;FT-12 | G06-02;G06-03;G06-04;G06-05 |
| HC-11 | Supplier discovery separate from execution | SP-RJ01;RJ-01;V-02 | NT-15;FT-10 | V-02;V-10 |
| HC-12 | Cross-organization audit and monitoring | QR-024;NT-16;NT-19;AO-07 | AC-020;UP-021 | G04-05;G06-02 |

## Full role-specific delivery
`BA09_ROLE_SPECIFIC_HANDOFF_CONTRACTS.csv` has 108 rows (12 concerns × 9 recipient roles); `BA09_DESIGN_DEPENDENCY_AND_BLOCKER_MAP.csv` has 32 scoped candidate issue edges. Role-specific explanations MUST accompany source citations. No recipient may use an HB contract as signed permission from a client organization.

## Reopen trigger
Actual interview or validated client process differs from RP-01; rights/authority source superseded; model/agent result fails independent oracle; new linked variant changes net value; scope selected; negative test indicates harm; or policy requires review. Record controlled trace through affected BA01…08 knowledge and System Design explorations.

# BA-02.10 — Traceability and Evidence Coverage

## 1. Controlled provenance chain

`Provisional Discovery source/question/risk → BA-01 conditional BN/BC/BO/rule → BA-02 approved analytical D01..04 → BA02-BRP candidate / OD open → Test scenario and readiness gate → eventual owner signoff.` The order intentionally distinguishes founder scope authorization from independent legal and customer validation. Machine-usable links reside in `registers/TRACEABILITY_REGISTER.csv`.

## 2. Main continuity threads

| Thread | Inherited evidence and business value | BA-02 handling | Destination |
|---|---|---|---|
| T-01: Accountable work | RJ-02; H-22/24/25; BN-04/05; BC-04/05; BO-01/02/05 | ST-01/02, `D01/D04`, `BRP-01/02/06/25`, OD-01/04/08 | BA-03/04, V-01/V-05 |
| T-02: Provenance & goods scope | DQ-008/09/10; BR-P-01/07; BN-02; BC-02; BO-03 | `D02`, `BRP-04/09/16`, TS-02/14, OD-02 | BA-04/06; V-04 |
| T-03: Cross-firm rights | BR-P-03/08; R-01/04/20/24; BN-08; BC-08 | `D01/D02`, `BRP-03/08/10/18`, TS-01/05, OD-02/05/06 | BA-06/Security; V-06/V-09 |
| T-04: Authority | BA-01-D04, BR-C-01/08/11/13; BN-04; BC-04 | `D03/D04`, `BRP-12/19/20/22/23/25`, TS-03/04/16 | BA-04/05; G-02/03 |
| T-05: Resolution truth | BA-01-D05, BR-C-09/10/20; BN-06; BC-06 | `D01/D04`, `BRP-06/14/15/26`, TS-07/08 | BA-03/04/QA |
| T-06: Solo vs multi-party economic value | H-64/65; BN-07/08; BC-07/08; BO-01/06 | `D01/D02/D03`, BRP-07; TS-11/15; OD-11 | Product/Commercial V-05/06 |
| T-07: Safe AI actions | BR-P-09, R-01/02/07; BC-02/04 | `D03/D04`, `BRP-27`, TS-12, OD-10 | BA-06/AI/Security V-09 |
| T-08: Buying authority | S-02, BA-01 stakeholder analysis, R-09; BO-06 | ST-13, OD-12 | Commercial V-07 |

## 3. Rule/source quality constraints

- `SRC-DISC-R` lists **risks**, not their mitigations being successfully deployed.
- `SRC-DISC-A` lists **hypotheses**, not proof of actual workflow volumes, budgets, data rights or Agent safety.
- E-04 and E-10 are **reported cases**, not authenticated root causes; do not infer that certain third-party systems failed generally.
- Founder decisions D01..04 support analytical direction only. No source proves a legal hierarchy, a universal company's delegation, customer willingness to pay, or a tested permission system.

## 4. Coverage and gaps

The register has rows for **all 28 BA02-BRP candidates**, **all 12 BA02-OD open decisions**, and **all four D decisions**, connected to BA-01 concepts and test/gate references where applicable. It does not claim exhaustive FR/NFR coverage, complete many-to-many influence mapping, or execution of tests. Missing actual client approval is a **visible open state** in the register rather than a fabricated evidence link. Orphan-ID and source-reference scans described in QA file.

## 5. Future trace updates

On converting a candidate rule to approved organizational policy: attach source document identifier, signer capacity, scope/jurisdiction/commodity/contract, version/effective date, counterexamples and tests, then update BA-03/04/05/06 impacts and resulting release. On falsified solo/collaboration value, revisit BA-01 Value Anchor and BA-02 model before selecting infrastructure.

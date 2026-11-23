# BA08-03 — Bidirectional traceability and cross-phase coverage audit

> **CONDITIONAL CONTROL.** Founder + AI Engineer approved BA-08-D01…D05 and BA08-07 analytical review for document release only. No client-validated requirements, executed acceptance tests, approved client oracles, source modifications to BA-05/06/07, selected TO-BE/MVP/architecture/models, or Build Authorization. All inherited gates/rights/V-01…10 remain open. Proposed corrections are not applied.

## Direct coverage recomputed from BA-05 source

| Class | Count | Direct AC | Direct Track A |
|---|---|---|---|
| STQ | 28 | 0 | 0 |
| FR | 28 | 28 | 26 |
| QR | 24 | 21 | 19 |
| TOTAL | 80 | 49 | 45 |


- The source has **95** AC → Requirement associations, no reference to a nonexistent requirement, with the corresponding BA-05 master trace links identical at the checked relationship level.
- Original BA-05 253, BA-06 875, BA-07 711 links are each preserved read-only; BA08 view has **1839** inherited edges. Do not treat multi-valued To_ID text as verified atomic edges.
- Composite `To_ID` for 24 QR group links remains verbatim. Normalization can be proposed only after checking domain applicability on each component, with original historical link intact.
- `FR-014` primary need should be reviewed against `STQ-015/DC-07`; original `STQ-014/DC-06` may still matter as a disclosure constraint.
- `UP-001…034` were present as BA-05 source records but lacked direct UP-ID edges in BA-05 master trace. New BA08 UP→AC/NT candidate links are explicit supplement, not inherited evidence.
- `NT-13/14/17` absent from BA-06 master trace; BA-07 provides supplemental GT-01/GT-01/HOC-01 links, without a BA-06 source patch.

## Limits on 'covered'

Direct links, semantic completeness, Oracle approval, test execution and customer validation are **different statuses**. Any report that treats 49 direct-covered requirements as validated or QR-004/014/024 as closed violates the audit.

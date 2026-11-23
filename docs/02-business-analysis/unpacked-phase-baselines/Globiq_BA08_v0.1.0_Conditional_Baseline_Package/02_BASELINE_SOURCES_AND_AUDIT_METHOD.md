# BA08-01 — Controlled sources, independent audit scope and method

> **CONDITIONAL CONTROL.** Founder + AI Engineer approved BA-08-D01…D05 and BA08-07 analytical review for document release only. No client-validated requirements, executed acceptance tests, approved client oracles, source modifications to BA-05/06/07, selected TO-BE/MVP/architecture/models, or Build Authorization. All inherited gates/rights/V-01…10 remain open. Proposed corrections are not applied.

## Source precedence and provenance

All analysis derives from original founder-approved **BA05/06/07 conditional ZIP archives** listed by exact filename and SHA256 in `CONTROLLED_SOURCE_REGISTER.csv`; these were read without edits. BA-05 registers include `UNKNOWN_CONFLICT_REGISTER.csv` and `VERIFICATION_GAP_REGISTER.csv`; absence from a separately unpacked working folder is not a release defect.

| Baseline | Exact records interrogated | Trace rows |
|---|---|---:|
| BA-05 | REQUIREMENT, STQ, FR, QR, ACCEPTANCE_SCENARIO, UNKNOWN_CONFLICT, VERIFICATION_GAP, TRACEABILITY, OPEN_DECISION, READINESS_GATE | 253 |
| BA-06 | NEGATIVE_TEST, TRACEABILITY, OPEN_DECISION, READINESS_GATE | 875 |
| BA-07 | FALSIFICATION_TEST, TRACEABILITY, INHERITED_GATE, BA07_OPEN_DECISION, FINDING_AND_CHANGE_IMPACT | 711 |

## Evaluation boundaries

**Structural** means present/unique IDs, fields, links and referential targets where the selected relationship model permits. **Semantic** means whether a link or acceptance oracle actually supports the claim; syntax alone cannot prove this. **Business validation** means actual client and competent-owner evidence; none can be inferred from synthetic desk work.

Track A evaluates behavior/correctness/safety within qualified context. Track B evaluates actual customer need, adoption and economic value; a Track B-only link does not serve as universal Track A behavior proof. Stakeholder requirements may be verified by walkthrough/owner confirmation rather than requiring synthetic direct AC for each STQ.

## Source completeness and limitations

No full original-source patch in BA05/06/07; inherited rows copied verbatim as normalized columns but *not semantically certified*. BA08 supplement links are independent. No independent external research or client interviews performed. Historical sign-offs from founder control analytical method and document release only.

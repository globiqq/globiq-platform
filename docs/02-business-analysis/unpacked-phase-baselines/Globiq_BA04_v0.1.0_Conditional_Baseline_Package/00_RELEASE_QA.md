# BA-04 | Release QA — v0.1.0-CB

**Release date:** 2026-10-22 (Africa/Cairo) · **Checks completed for this local package:** source-file presence/checksums; schema/ID counts; status controls; DOCX rendering and sample page contact-sheet review; accessibility audit; archive CRC and payload hashes.

## Recorded controlled content

| Register | Rows | Check |
|---|---:|---|
| `CONFLICT_REGISTER.csv` | 10 | CSV parsed; IDs validated where relevant |
| `DECISION_MODEL_REGISTER.csv` | 8 | CSV parsed; IDs validated where relevant |
| `DECISION_TABLE_REGISTER.csv` | 32 | CSV parsed; IDs validated where relevant |
| `FOUNDER_DECISION_REGISTER.csv` | 6 | CSV parsed; IDs validated where relevant |
| `NEGATIVE_TEST_REGISTER.csv` | 24 | CSV parsed; IDs validated where relevant |
| `OPEN_DECISION_REGISTER.csv` | 12 | CSV parsed; IDs validated where relevant |
| `READINESS_GATE_REGISTER.csv` | 6 | CSV parsed; IDs validated where relevant |
| `RULE_NORMALIZATION_MAP.csv` | 35 | CSV parsed; IDs validated where relevant |
| `RULE_PRINCIPLE_REGISTER.csv` | 45 | CSV parsed; IDs validated where relevant |
| `SOURCE_HASHES.csv` | 18 | CSV parsed; IDs validated where relevant |
| `TRACEABILITY_REGISTER.csv` | 125 | CSV parsed; IDs validated where relevant |


**Uniqueness:** `BA04-RC-01..45` is complete, sequential and unique; each candidate has trace to one decision family and a named decision-table case. All 35 canonical normalization keys preserve their members; a semantic link is NOT approval to merge jurisdiction-specific rules. **24 negative tests remain NOT EXECUTED**; **32 decision-table examples are candidates**, not exhaustive verified policies. Open Decisions: **12**, all `OPEN`. Conflicts: **10**; all pending competent review. Founder analytical decisions: **6**.

## Source integrity

`SOURCE_HASHES.csv` lists **18 inspected upstream files**, SHA-256-checked against bytes available at release time; file hashes are not a proof of underlying real-world truth, legal competence or data sharing rights. The original BA-01, BA-02, BA-03 and Discovery evidence limitations remain unchanged. `TRACEABILITY_REGISTER.csv` has **125 rows**: these are links from sources to candidate interpretations and requirements for further validation, not independent empirical observations.

## Word layout / accessibility

- `Globiq_BA04_Complete_Baseline.docx`: **66 pages** rendered to PNGs with the canonical DOCX renderer; mixed Arabic/English, rule tables and four embedded diagrams inspected visually. A duplicate blank page at the start was corrected. Diagram alternate descriptions added.
- `Globiq_BA04_Executive_Brief_AR.docx`: **3 portrait pages** rendered, Arabic text and decision table visually checked.
- Automated DOCX accessibility check reports **0 high / 0 medium / 0 low findings** on current files (limited to supported checks; not a full accessibility/legal certification).
- Diagram `.dot` source plus `.svg` and `.png` supplied; these are conceptual drawings only, not deployable BPMN/DMN.
- DOCX core author and last modifier controlled as `Globiq` (not host username). Image fonts are not redistributed.

## Coverage and nonclaims

- DC-01..08 and RF-01..08 covered, with important distinctions: comparison vs sufficiency vs materiality vs case; authorization vs disclosure; external claim vs legally competent effect; disposition vs admin closure.
- Candidate policy source gaps, actual delegated authority, customer-specific materiality, live rights, research AS-IS, actual savings, WTP, TO-BE selection, G-03 and automated actions remain **OPEN/NOT PASSED**. This QA does not certify regulator acceptance, contractual validity, customer policy, system security, implementation correctness or market viability.
- No actual customer cases, numerical operational thresholds, benchmark savings or contract-law priority order were invented.

## Release check

The zip was constructed with the complete folder tree. Every packaged file must match the provided `RELEASE_FILE_MANIFEST.sha256`; the ZIP CRC/testzip was checked by the release script after creation. `RELEASE_FILE_MANIFEST.sha256` excludes itself by construction and excludes the ZIP container.

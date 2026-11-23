# BA09-03 — Master Bidirectional Traceability and Source Integrity
> **CONTROLLED CONDITIONAL BA-09.** User delegated continuation, final document compilation and release after QA on 2026-10-25. BA-09-D01…D07 are **analytical methods adopted under delegation**, NOT individually founder-voted decisions. BA-01…08 original conditional baselines are UNCHANGED. No customer-validated AS-IS, chosen A/B/C/D, approved TO-BE/MVP, rights, source access, test execution, signed oracles, AI model or architecture/build authorization. All source-stage open decisions, V-01…10, BA07 F-01, BA08 QF-01…11 and CP-01…04 retain their status.

## Registry design
Each inherited original row is preserved verbatim in `Raw_Record_JSON`, plus source phase/member, original ID, left/right text, and relation label. The ledger has 2160 rows: 2069 originals and 91 BA08 supplemental records (88 proposed; 3 BA07-verified mappings only). These are **source trace records**, not 2160 certified atomic causal links.

## Coverage by phase
| Origin | Original_Rows | Meaning |
| --- | --- | --- |
| BA-01 | 12 | Original register rows; may include composite or multi-anchor fields |
| BA-02 | 44 | Original register rows; may include composite or multi-anchor fields |
| BA-03 | 49 | Original register rows; may include composite or multi-anchor fields |
| BA-04 | 125 | Original register rows; may include composite or multi-anchor fields |
| BA-05 | 253 | Original register rows; may include composite or multi-anchor fields |
| BA-06 | 875 | Original register rows; may include composite or multi-anchor fields |
| BA-07 | 711 | Original register rows; may include composite or multi-anchor fields |

## Mirroring rule
`BA08/CROSS_PHASE_TRACEABILITY_UNMODIFIED.csv` contains 1839 BA05/06/07 copies. They are an auditable mirror of 253+875+711, not extra unique links. BA09 canonical source ledger preserves original records once each and the 91 supplemental rows separately.

## Bidirectional audit procedure
**Forward**: candidate BN/BC or scoped client-need claim → actor/process/decision → STQ/FR/QR → IR/DS/AO and optional scope → AC/UP/NT/FT → qualified Oracle → gate. **Reverse**: receiving requirement/test/AI proposal → closest original need, authority, rights and evidence → original source/version → prohibitions → open dependency. Every link is typed and may remain proposed, missing, indirect or semantically ambiguous.

## Composite and ambiguous edges
- BA-05 QR-to-Decision targets may contain semicolon-separated lists. Preserve original cell; candidate decomposition cannot certify each destination.
- BA-01/02/03 trace records have broader context/source fields rather than a uniform atomic From→To type. Their left/right text is a navigation alias only, with full row JSON retained.
- UP-001…034 path IDs are present in source documentation; BA05 Master Trace did not directly map their IDs. BA08 supplemental UP→AC/NT candidate mappings remain pending semantic/oracle review.
- NT-13, NT-14 and NT-17 were present in BA06 negative test register but missing direct BA06 master trace, with BA07 supplemental mapping to GT-01/GT-01/HOC-01 respectively. No retroactive BA06 patch.

## Verification gaps
QR-004/014/024 missing direct AC; FR-008/018 and QR-007/016 have Track B-only direct coverage. Neither indicates an executed failure. 95 BA05 AC-to-requirement links previously matched source AC register (BA08 audit); no client Oracle signed.

## How recipients should use
Designers can locate all original records and proposed links, but cannot claim each imported edge is semantically valid without review. For a consequential design feature, require precise applicability, rights, independent oracle and a distinct authorized build decision.

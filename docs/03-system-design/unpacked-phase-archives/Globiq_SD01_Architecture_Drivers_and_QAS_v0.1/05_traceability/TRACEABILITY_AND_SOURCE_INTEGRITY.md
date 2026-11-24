# Trace and source integrity rules

## Canonical chain
`Original BA-01..08 archived BA ID + status -> BA09 HC/index (+ inherited QF) -> SD01 candidate AD -> 6-part QAS -> negative/falsification refs -> open gates / oracle -> candidate SD02 diagram -> SD03 ADR proposal -> future scoped decision`.

## Scope of automation
`ALL_80_REQUIREMENTS_TO_DRIVER_MAP.csv` includes **exact source wording** for 28 STQ, 28 FR and 24 QR from the BA09 BA05 crosswalk and adds **proposed** many-to-many links to 12 ADs. STQ links are coarse research mappings by source cluster; **not semantically approved downstream BA trace**. QAS references exist 1:1 for QR-001..024 only. Do not claim 80 tests or 80 adopted architectural imperatives.

`QAS_NEGATIVE_TEST_CROSSWALK.csv` reuses exactly named BA06 NT and BA07 FT tests. All original tests unexecuted; references are new proposed relevance mappings, not results.

## Frozen-vs-new distinction
- No original BA05 requirement rewritten. BA09 `QF-02` (FR-014 semantic anchor), `QF-03` (FR-015 wording), `QF-07` (FR-027 outcome ambiguity), `QF-04/05` (QR group/source normalization) and `QF-06` acceptance design gaps are **still open**.
- If a case contradicts BA source text, report an issue and defer decision to competent business owner; do not silently use standard software assumptions to rewrite it.
- `QAS-25..30` are not derivations of accepted QR text and must not appear as such. They only expose practical engineering unknowns and what needs collection.
- No real external integration or live source is assumed by source references.

## Original references without copying bulk source archives
`Globiq_Final_Business_Analysis_BA00-BA09_Complete_Package.zip/BA09/{12,14,16,17,20}`;
`BA09/registers/{BA09_REQUIREMENT_DESIGN_CROSSWALK.csv,BA09_QUALITY_FINDING_CARRY_FORWARD.csv,BA09_CONSOLIDATED_OPEN_DECISION_REGISTER.csv,BA09_INHERITED_READINESS_GATE_REGISTER.csv}`;
source baseline `BA05/registers/{FR_REGISTER,QR_REGISTER,STQ_REGISTER}.csv`, `BA06/registers/NEGATIVE_TEST_REGISTER.csv`, `BA07/registers/FALSIFICATION_TEST_REGISTER.csv` (originals preserved in user BA package).

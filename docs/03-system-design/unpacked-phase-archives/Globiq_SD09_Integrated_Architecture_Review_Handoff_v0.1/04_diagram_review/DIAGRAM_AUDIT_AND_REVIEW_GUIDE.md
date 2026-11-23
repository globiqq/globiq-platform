# 45 Diagrams — Review Protocol and Handoff

## Authoritative candidate release
Use `Globiq_SD06_Behavioral_Modeling_UML_v0.1.1_Review_Patch` instead of SD06 v0.1. Same 45 IDs; 15 Sequence, 15 Activity, 3 State, 2 Use Case, 1 Conceptual Class and 9 System/Data/AI flows. 36 `.puml` and 9 `.mmd`. All 45 have an individual explainer plus the aggregated Handbook.

## Evidence actually obtained
Static pairing, unique IDs, SD00 catalog trace, patch 26/19 counts, no source hash mismatches. These checks do **not** establish parser validity or human semantic approval.

## Reviewer workflow (per diagram)
- Inspect source anchored BA statement and applicability, actors, preconditions and purpose-specific rights.
- Execute parser/render and compare shape/arrows/branches against source. Save SVG, renderer version, visual review initials/date.
- Walk through positive, negative, revocation, inconclusive and timeout cases with an independent competent domain oracle.
- Compare across views: Sequence↔State (temporal transitions), Activity↔Use Case (no duplicate or overclaimed process), Class↔Domain (concept only, not persistence).
- Record contradictions as `NEW FINDING`, assign proposed owner and track source-change impact; DO NOT silently update BA09.
- Release diagram to build only with **additional** selected scope + authorized rights + test evidence + ADR approval. Render is necessary but not sufficient.

## Canonical reference review order
1. System context + RJ-01/RJ-02 independence (`SYS-FL-04`, Use Cases).
2. Evidence versions, rights, action authority and disclosure (`UML-SQ-02/03/06`, `SYS-FL-02/05`).
3. AI & review findings (`UML-SQ-04/05`, `SYS-FL-06`).
4. External effects and unknown states (`UML-SQ-07/08/14`, `SYS-FL-09`).
5. Case disposition and 3 State views (`UML-ST-*`).
6. Alternative comparators, process validity and Class diagram.

## Environment issues
The current audit did not obtain PlantUML JAR or Mermaid CLI; renderer checks were therefore **NOT EXECUTED**. Use SD06 `07_tools/render_qa.sh` with recorded tool provenance; do not mark visual gate passed until all 45 are reviewed.

## Docs consistency correction
`SD06_REVIEW_SUMMARY_AR.md` contains prose saying 20 unmodified diagrams; review log/JSON record 19. Fix via separate doc-only patch and preserve provenance.

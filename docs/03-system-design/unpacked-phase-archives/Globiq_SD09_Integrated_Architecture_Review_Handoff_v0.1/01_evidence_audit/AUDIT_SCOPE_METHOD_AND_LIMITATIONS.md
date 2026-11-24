# Source Inventory, Audit Sampling & Method

## Evidence hierarchy
1. Original controlled BA09 + underlying unchanged BA01..08 and Discovery constraints.
2. SD00 plan and subsequent SD01..SD08 *candidate* artifacts; use **SD06 v0.1.1 patched release**, retain v0.1 as historic.
3. Independent static comparison performed here; findings are not retroactive changes to earlier baselines.

## Checks actually run
- SHA-256 hashes read and recalculated for every entry listed in phase manifest, with file existence confirmed.
- All original 45 SD00 Diagram IDs compared to current SD06 catalog IDs, plus both file paths checked.
- SD06 review patch count confirmed directly from review log and remediation records.
- All 80 BA09 requirement IDs matched to SD01/SD04/SD05 mapping registers; source build-status remains unchanged.
- SD04/SD05 26 interaction IDs and caller/provider endpoints compared.
- SD07 threat IDs vs test IDs (24) and SD06 diagram links checked.
- QAS SD01/SD08 counts compared; this **does not** prove one-to-one semantic match unless additionally reviewed.

## Explicit non-tests
No PlantUML/Mermaid parser, raster render or visual signoff; no actual codebase, APIs, cloud infra, database migrations, AI evaluation datasets, IAM, restoration or threat mitigation execution supplied. This is not an independent deployment penetration test.

## Version non-supersession
Upstream files and prior ZIPs remain unchanged. SD09 records defects/change proposals as issues instead of applying cross-phase silent fixes. It also distinguishes direct BA anchors from inferred or indirect semantic coverage in `BA80_CROSS_PHASE_TRACEABILITY.csv`.

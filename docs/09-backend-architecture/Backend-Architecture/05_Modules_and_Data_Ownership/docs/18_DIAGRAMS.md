# 18 — Visual Diagrams / Mermaid (logical, not runtime topology)

## 1. Responsibilities and trust/control seams
```mermaid
flowchart TD
  FE[Mostafa Frontend] --> API[Trusted Backend Interface]
  API --> ID[BE-M01 Identity/Membership]
  API --> CASE[BE-M03 Trade Case]
  API --> CAT[BE-M11 Synthetic Catalog]
  ID --> AUTH[BE-M02 Authorization/Rights]
  CASE --> DOC[BE-M04 Document/Evidence Versions]
  DOC --> EXT[BE-M05 Candidate Intake]
  EXT -. permitted candidate task .-> AI[Ragab AI/Data - OCR/Extraction]
  AI -. proposal only .-> EXT
  EXT --> REV[BE-M06 Human Review]
  REV --> LINK[BE-M07 Version Scope Link]
  LINK --> CMP[BE-M08 Comparison]
  CMP --> FIND[BE-M09 Findings/Disposition]
  QUAL[BE-M10 Holds/Reliance] -. effect-time guard .-> REV
  QUAL -. effect-time guard .-> LINK
  QUAL -. effect-time guard .-> CMP
  AUTH -. source and derivative permission .-> DOC
  AUTH -. rights check .-> EXT
  AUTH -. read protection .-> API
  AI -. qualified fictional catalog proposal .-> CAT
  AUD[BE-M12 Decision Audit] -. protected audit .-> API
```

**Caution:** Mermaid edges indicate *semantic dependencies*, not direct imports, mandatory synchronous calls, physical DB foreign keys, networking, or microservice deployments. A qualification read port breaks cycles between Review and Hold; audit is a cross-cutting contractual requirement.

## 2. Key protected decision history
```mermaid
flowchart LR
  DV[DocumentVersion v1] --> FC[AI FieldCandidate]
  FC --> RE[Independent ReviewEvent]
  RE --> LK[VersionScopeLink]
  LK --> CR[Immutable ComparisonRun]
  CR --> FI[Finding]
  FI --> FD[DispositionEvent]
  DV -. new v2: not inherited .-> DV2[DocumentVersion v2]
  DV2 -. dependent run freshness .-> ST[STALE]
  PE[Late Maker Evidence] --> HQ[Qualification Hold]
  HQ -. current reliance only .-> CR
```

## 3. Pure domain lifecycle vs current reliance
```mermaid
flowchart LR
 R[Historical comparison outcome] --> O[MATCHED or POTENTIAL_DISCREPANCY or NOT_RUN/INCONCLUSIVE]
 R --> F[Freshness: CURRENT / STALE]
 R --> Q[Reliance: QUALIFIED / HELD / UNKNOWN]
 R --> D[Finding disposition separate]
```

## 4. Independent catalogue path
```mermaid
flowchart LR
 TRADE[Qualified trade-route sources] --> AI[Ragab AI/Data Transform]
 AI --> SNAP[Versioned fictional catalog proposal]
 SNAP --> GATE[BE-M11 Rights/Schema/Lineage Gate]
 GATE --> BROWSE[Read-only List + Detail]
 CASE[Trade Case] --- NONE[No mandatory catalog prerequisite]
```

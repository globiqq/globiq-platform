# 02 — Interaction Architecture (Technology Neutral)

## System boundary
```mermaid
flowchart LR
  FE[Frontend — Mostafa] -->|authenticated commands and queries| BE[Backend authoritative core — Founder]
  BE -->|scoped extraction request when permitted| AI[AI/Data extraction — Ragab]
  AI -->|candidate values and evidence only| BE
  AI -->|rights-tagged synthetic catalog release proposal| BE
  BE -->|qualified demo catalog list/detail| FE
  QA[Aya QA] -.->|contract, threat and journey tests| BE
  OPS[Samar DevOps] -.->|runtime controls, secrets and telemetry| BE
  BE -->|protected object access after rights check| STORE[(Controlled evidence reference)]
```
FE must not bypass BE to protected AI/data or unrestricted blob URLs. AI doesn't mutate human approvals, confirmed links, comparison outcomes, claims of verified suppliers, or eligibility.

## Cross-module golden path
```mermaid
flowchart LR
  M01[Identity M01] --> M02[Authorization M02]
  M03[Trade Case M03] --> M04[Doc Versions M04]
  M04 --> M05[Candidate Intake M05]
  M05 --> M06[Human Review M06]
  M06 --> M07[Scoped Link M07]
  M07 --> M08[Comparison M08]
  M08 --> M09[Findings M09]
  M10[Hold/Reliance M10] -.->|required effect-time decision| M06
  M10 -.->|required effect-time decision| M07
  M10 -.->|required effect-time decision| M08
  M12[Audit M12] -.->|committed with protected effects| M06
  M11[Catalog M11] -.->|independent from case flow| M03
```
Arrows depict *semantic dependencies*, not mandatory deployments or direct ORM imports. M11 and M03 have no required runtime link. All protected operations also require M01/M02 checks.

## 16 seam → operation trace
| Seam | Meaning | Contract operations |
|---|---|---|
| `S01` | CreateCase eligibility | `CreateTradeCase; GetCase` |
| `S02` | Attach immutable version | `InitiateDocumentUpload; CommitDocumentVersion` |
| `S03` | Request permitted extraction | `RequestExtraction; GetExtractionAttempt` |
| `S04` | Return candidates and evidence | `SubmitExtractionResult` |
| `S05` | Approve reviewed fields | `ProposeFieldCorrection; ConfirmFieldReview` |
| `S06` | Confirm exact version-scope link | `ConfirmVersionScopeLink` |
| `S07` | Run qualified comparison | `RequestComparison; RequestExplicitRecheck` |
| `S08` | Record findings | `RecordFindingFromRun; GetFinding` |
| `S09` | Close finding with reason | `ProposeFindingDisposition; RecordFindingDisposition [GATE]` |
| `S10` | Submit maker amendment and triage | `SubmitProvenanceAmendment; RecordTriageAssessment` |
| `S11` | Protective hold/current reliance | `ActivateProtectiveHold; ResolveQualificationHold; EvaluateCurrentReliance` |
| `S12` | Qualified synthetic release import | `SubmitSyntheticCatalogRelease; QualifyAndPublishCatalogRelease` |
| `S13` | Rights-filtered projections | `GetCase; ListCases; GetDocumentVersion; GetComparisonDetail; GetComparisonLifecycleSummary; BrowseCatalog; GetCatalogItem` |
| `S14` | Mandatory decision audit | `RecordRequiredAuditInProtectedEffect` |
| `S15` | Secure recovery authority | `ProposeRecoveryPlan; VerifyRecoveryPlan; ApproveAndExecuteRecoveryPlan [GATE]` |
| `S16` | New version effects on freshness | `RecordNewVersion; AssessComparisonFreshness` |

## Contract kinds
- `COMMAND`: authorized request for state change; never imply success before committed authoritative result.
- `QUERY`: recipient/purpose/resource-specific projection; separate authorization from command access.
- `PROPOSAL`: untrusted AI/Data candidate requiring validation/qualification, not mutation of approved business truth.
- `DECISION`: qualified allow/deny/hold/unknown assessment; human decision with qualified authority or proven deterministic guard.
- `FACT`: immutable historical occurrence which can trigger derived updates, not retroactively edited.
- `DERIVATION`: current freshness/reliance projected from qualified exact dependencies; may change without rewriting historical outcomes.

## Scope pressure
Stage5 reported 12 responsibility blocks, 33 responsibilities and 16 seams. Stage6 operation count is higher because *distinct read/write/action/authority* become separate contracts. It does not mean 41 endpoints or 41 microservices.

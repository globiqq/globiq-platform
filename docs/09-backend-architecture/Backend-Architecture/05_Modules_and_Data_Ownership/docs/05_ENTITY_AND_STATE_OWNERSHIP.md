# 05 — Stage4-to-Stage5 Entity/State Ownership

**Rule:** one canonical *internal record* owner per Stage4 concept; this is not a claim to own real-world source truth. See machine-readable `registers/STAGE5_ENTITY_OWNERSHIP.csv`.

| Stage4 Concept | Canonical record owner | Key qualification |
|---|---|---|
| `User` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `Organization` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `Membership` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `AdminGrant` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `Invitation` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `RecoveryCase` | `BE-M01` | Logical candidate — exact aggregates/DB rows TBD |
| `BusinessPartyRef` | `BE-M03` | Claimed reference; real party identity/authority is external |
| `TradeCase` | `BE-M03` | Logical candidate — exact aggregates/DB rows TBD |
| `ContextScopeRef` | `BE-M03` | Logical candidate — exact aggregates/DB rows TBD |
| `Document` | `BE-M04` | Logical candidate — exact aggregates/DB rows TBD |
| `DocumentVersion` | `BE-M04` | Backend owns immutable version reference, not real issuer authenticity |
| `DocumentFamilyProfile` | `BE-M05` | Logical candidate — exact aggregates/DB rows TBD |
| `EvidenceArtifact` | `BE-M04` | Logical candidate — exact aggregates/DB rows TBD |
| `EvidenceLocator` | `BE-M04` | Logical candidate — exact aggregates/DB rows TBD |
| `SourceRightsDecision` | `BE-M02` | Backend stores qualification; competent external rights holder/policy authority grants actual rights |
| `MakerContribution` | `BE-M04` | Backend stores maker claim and observed uploader; BE-M06 owns qualification assessment |
| `ProvenanceAmendment` | `BE-M04` | Amendment submission owned here; assessment/hold owners BE-M06/BE-M10 |
| `QualificationHold` | `BE-M10` | Logical candidate — exact aggregates/DB rows TBD |
| `ExtractionAttempt` | `BE-M05` | Logical candidate — exact aggregates/DB rows TBD |
| `FieldCandidate` | `BE-M05` | Logical candidate — exact aggregates/DB rows TBD |
| `FieldCorrectionProposal` | `BE-M06` | Logical candidate — exact aggregates/DB rows TBD |
| `ReviewEvent` | `BE-M06` | Logical candidate — exact aggregates/DB rows TBD |
| `LinkSuggestion` | `BE-M07` | Logical candidate — exact aggregates/DB rows TBD |
| `VersionScopeLink` | `BE-M07` | Logical candidate — exact aggregates/DB rows TBD |
| `ComparisonRuleVersion` | `BE-M08` | Logical candidate — exact aggregates/DB rows TBD |
| `ComparisonRequest` | `BE-M08` | Logical candidate — exact aggregates/DB rows TBD |
| `ComparisonRun` | `BE-M08` | Logical candidate — exact aggregates/DB rows TBD |
| `ComparisonReliance` | `BE-M10` | Current guard owned BE-M10; BE-M08 can compute/read freshness independently |
| `Finding` | `BE-M09` | Logical candidate — exact aggregates/DB rows TBD |
| `FindingDispositionEvent` | `BE-M09` | Logical candidate — exact aggregates/DB rows TBD |
| `AuditDecisionRecord` | `BE-M12` | Audit preserves authority trace, not domain state |
| `TradeFlowDatasetVersion` | `EXT-AI-DATA` | AI/Data upstream canonical producer; Backend must not silently become data owner |
| `TradeFlowObservation` | `EXT-AI-DATA` | AI/Data upstream producer; Backend only validates release lineage |
| `SyntheticCatalogRelease` | `BE-M11` | Backend publication snapshot after source/derivative permission; not fake live offers |
| `FictionalSupplierCard` | `BE-M11` | Logical candidate — exact aggregates/DB rows TBD |
| `FictionalProductCard` | `BE-M11` | Logical candidate — exact aggregates/DB rows TBD |

## Cross-owner state rules
1. BE-M04 owns version/source facts. BE-M05 cannot overwrite source bytes; BE-M06 records a new ReviewEvent rather than editing candidate/source history.
2. BE-M06 owns human review and maker qualification assessment; BE-M07 may only consume qualified references and must own the independent link confirmation itself.
3. BE-M08 owns immutable run outcome and freshness derivation; BE-M09 owns Finding dispositions but must not update run outcomes.
4. BE-M10 owns authoritative Holds/current reliance restrictions; historical ReviewEvents, Links and ComparisonRuns continue under their own record owners. Derived read projections may lag; effect-time reliance must be consulted.
5. BE-M02 owns record of policy/rights qualification checks, **not** the rights. Source/recipient/purpose must be independently qualified.
6. EXT-AI-DATA owns dataset lineage/tradeflow observations; BE-M11 owns only published synthetic catalog releases (validated and approved), read-only list/detail serving.
7. BE-M12 owns minimal audit evidence; it is not a second database of all raw trade documents.
8. DocumentFamilyProfile is a **profile/catalog revision** owned BE-M05 for validation, but the qualified business/domain authority to approve per-family fields/rules is not presumed.

## No double-writer rule
For an entity row, exactly one module has legal application-layer write authority. Other modules interact by owned command/query ports, passing versions, scope and rights context. Shared database access, if chosen later, is not unrestricted shared schema mutation.

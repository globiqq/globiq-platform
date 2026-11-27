# 03 — Logical entity catalog

**Level:** Logical candidates only; `id` names are identifiers for thinking, not finalized columns.

| Concept | Identity | Owner / origin | Current status |
|---|---|---|---|
| `User` | `user_id` | Backend identity boundary | Accepted concept |
| `Organization` | `organization_id` | Backend | Accepted concept |
| `Membership` | `membership_id` | Backend | Accepted policy; detailed lifecycle candidate |
| `AdminGrant` | `admin_grant_id` | Backend | Accepted concept |
| `Invitation` | `invitation_id` | Backend | Candidate lifecycle |
| `RecoveryCase` | `recovery_case_id` | Backend | Candidate structure |
| `BusinessPartyRef` | `party_ref_id` | Backend stores claim; real owner external | Candidate; no global registry |
| `TradeCase` | `trade_case_id` | Backend | MVP concept |
| `ContextScopeRef` | `scope_ref_id` | Backend | Candidate value/ref |
| `Document` | `document_id` | Backend | MVP concept |
| `DocumentVersion` | `document_version_id` | Backend | Accepted semantics |
| `DocumentFamilyProfile` | `family_profile_id + revision` | Backend tracks; qualified domain owner decides | Candidate profile |
| `EvidenceArtifact` | `evidence_id` | Backend references; source issuer external | Candidate model |
| `EvidenceLocator` | `locator_ref or value` | AI proposes; Backend validates | Candidate nested value |
| `SourceRightsDecision` | `rights_decision_id + policy rev` | Backend records; competent rights owner qualifies | Candidate, rights not granted |
| `MakerContribution` | `contribution_id` | Backend | Accepted policy, candidate representation |
| `ProvenanceAmendment` | `amendment_id` | Backend | Candidate model |
| `QualificationHold` | `hold_id` | Backend | Accepted policy, candidate object |
| `ExtractionAttempt` | `extraction_attempt_id` | Backend orchestrates; AI/Data proposes | Candidate model |
| `FieldCandidate` | `candidate_id` | AI proposes; Backend stores | MVP concept |
| `FieldCorrectionProposal` | `correction_proposal_id` | Backend | Candidate optional record |
| `ReviewEvent` | `review_event_id` | Backend | Accepted semantics |
| `LinkSuggestion` | `link_suggestion_id` | AI or user proposes; Backend stores | Candidate optional |
| `VersionScopeLink` | `link_id` | Backend | Accepted semantics |
| `ComparisonRuleVersion` | `rule_id + rule_version` | Backend policy; domain review needed | Candidate |
| `ComparisonRequest` | `request_id` | Backend | Candidate |
| `ComparisonRun` | `comparison_run_id` | Backend | Accepted concept |
| `ComparisonReliance` | `reliance_assessment_id/revision` | Backend | Candidate derived status |
| `Finding` | `finding_id` | Backend | Accepted semantics |
| `FindingDispositionEvent` | `disposition_event_id` | Backend | Candidate |
| `AuditDecisionRecord` | `audit_ref_id` | Backend | Candidate, not event sourcing choice |
| `TradeFlowDatasetVersion` | `dataset_version_id` | AI/Data prepares; Backend validates release | Candidate |
| `TradeFlowObservation` | `observation_id` | AI/Data prepares | Candidate |
| `SyntheticCatalogRelease` | `catalog_release_id` | AI/Data produces; Backend publishes gated | Candidate |
| `FictionalSupplierCard` | `supplier_card_id` | AI/Data | Candidate |
| `FictionalProductCard` | `product_card_id` | AI/Data | Candidate |

## Aggregate / transaction candidates (not selected DB aggregates)
1. **Membership/access:** organization membership state, role, admin grant and required audit must guard one effective operation together. Role status and grant are distinct.
2. **Document version intake:** new immutable `DocumentVersion` + uploader maker attribution + source/evidence reference + required audit. Slow OCR is not part of a long-running DB transaction.
3. **Review:** effect-time authorization + qualified Maker Set revision + field/version evidence + append-only ReviewEvent + required audit.
4. **Version-link:** exact pair, scope, authorized independent link confirmer, qualified dependent reviews, audit and a version/revision guard.
5. **Comparison request/run:** exact input snapshot + rights/policy/rule qualification + idempotent request intent + result/history, with explicit re-check.
6. **Provenance/Hold:** amendment + severity/protection decision + authoritative current reliance hold + audit; derived projections may reconcile later without opening a permission gap.
7. **Catalog release:** reproducible source/version and fictional cards qualified as one release snapshot, then served read-only.

**Not decided:** one ORM class per concept, physical FK choices, aggregate sizes, storage engines, database isolation levels, tenant database policy and generated-ID format.

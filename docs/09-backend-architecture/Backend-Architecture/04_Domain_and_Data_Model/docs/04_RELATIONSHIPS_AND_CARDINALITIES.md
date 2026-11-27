# 04 — Relationships & cardinality candidates

**Interpretation:** only fixed values inherited from accepted D1/MVP are marked `Accepted`; trade-wide cardinalities are **not** guessed from SD02 explorations.

| From | To | Cardinality | Semantics / constraints | Status |
|---|---|---|---|---|
| `User` | `Membership` | 0..N over time | At most one ACTIVE organization per user in current MVP | Accepted D1 |
| `Organization` | `Membership` | 0..N | A membership belongs to exactly one Organization | Accepted D1 |
| `Membership` | `AdminGrant` | 0..N historical; at most active validity per grant policy | Grant separate from operational role | Accepted D1 |
| `Organization` | `TradeCase` | 0..N | Private tenant boundary | MVP candidate |
| `TradeCase` | `Document` | 0..N | One logical Document linked to one Case in MVP; do not infer cross-case sharing | Candidate |
| `Document` | `DocumentVersion` | 1..N after first upload | Each version exactly one Document; source immutable | Accepted semantics |
| `DocumentVersion` | `MakerContribution` | 1..N at least uploader | Each contribution version-scoped, person identity linked via qualified evidence | D1 accepted |
| `DocumentVersion` | `EvidenceArtifact` | 1..N refs if source stored | Version ties to source evidence and content fingerprint | Candidate |
| `DocumentVersion` | `ExtractionAttempt` | 0..N | Attempt refers to exact version/adapter | Candidate |
| `ExtractionAttempt` | `FieldCandidate` | 0..N | Candidate typed, state and evidence; never reviewer approval | Accepted semantics |
| `DocumentVersion` | `ReviewEvent` | 0..N | Review event for exact version/field set with independent checker | Accepted semantics |
| `ReviewEvent` | `EvidenceArtifact` | 0..N references | Decision stores what evidence/coverage was reviewed | Candidate |
| `TradeCase` | `VersionScopeLink` | 0..N | Same case and two exact versions but same case alone insufficient | Accepted semantics |
| `VersionScopeLink` | `DocumentVersion` | exactly 2 for initial Invoice↔PL link | Ordered typed endpoints, same case, scoped lot/lines | MVP slice constraint |
| `VersionScopeLink` | `ReviewEvent` | 1..N qualified support refs | Records dependent reviewer decisions for two versions | Candidate |
| `TradeCase` | `ComparisonRequest` | 0..N | Explicit request by Contributor/Reviewer | Accepted policy |
| `ComparisonRequest` | `ComparisonRun` | 0..1 logically for one idempotent intent | Separate retry key vs fresh intent | Candidate |
| `ComparisonRun` | `VersionScopeLink` | exactly 1 confirmed link per first-slice comparison | Includes exact link version/revision and rule snapshot | MVP slice candidate |
| `ComparisonRun` | `ComparisonRuleVersion` | 1..N rules, scope qualified | Only actual applied rule versions listed | Candidate |
| `ComparisonRun` | `Finding` | 0..N | Finding tied to exact run and field/scope | Accepted semantics |
| `Finding` | `FindingDispositionEvent` | 0..N | Closure requires reason/actor/rights per forthcoming policy | Candidate |
| `DocumentVersion` | `ProvenanceAmendment` | 0..N | Amendments change assessment, not document bytes | Accepted D1 |
| `ProvenanceAmendment` | `QualificationHold` | 0..N | Hold decision based on materiality/system guards, not submit alone | Accepted D1 |
| `QualificationHold` | `ReviewEvent/VersionScopeLink/ComparisonRun` | 0..N dependent references | Dependency graph, not blanket Case shutdown | Candidate |
| `TradeFlowDatasetVersion` | `TradeFlowObservation` | 0..N | Country→product→country lineage with period and rights | Candidate |
| `SyntheticCatalogRelease` | `FictionalSupplierCard` | 0..N | Cards synthetic and release-scoped | Candidate |
| `SyntheticCatalogRelease` | `FictionalProductCard` | 0..N | Product cards fictional/release-scoped; may point to supplier card | Candidate |
| `SyntheticCatalogRelease` | `TradeFlowDatasetVersion` | 1..N source refs candidate | Source lineage with separated invented values | Candidate |
| `TradeCase` | `SyntheticCatalogRelease` | NONE required | RJ-02 independent from RJ-01; optional future explicit transfer only | Accepted scope |

## Critical caution on one-to-many shipment relations
- BA09/SD02 deliberately left PurchaseOrder ↔ Shipment ↔ Lot multiplicity unresolved. A shipment ID can be **scope reference** within link without inventing a Global Shipment table.
- First-slice VersionScopeLink connects one specific Invoice version to one specific PackingList version. This is **a slice constraint**, not a claim all real trade relationships are exactly 1:1. Future partial/multi-document coverage requires explicit business evidence and upgraded mapping type.
- Buyer/Supplier name on a scanned document is a field claim. It must not auto-create a verified `BusinessParty`, commercial obligation or global supplier account.
- Document bound to one TradeCase is a **recommended MVP simplification**, not original BA cardinality; re-evaluate for case reuse and differentiated data rights before implementation.
- `Finding` closure is about a specific finding, not trade-case legal resolution or shipment acceptance.

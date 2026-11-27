# 02 — Conceptual domain map and ubiquitous language

**Level: CONCEPTUAL.** Nothing in this file commits a table, service, deployment, field ID, ORM class or universal trade-party cardinality.

## Business distinction map

```mermaid
flowchart TD
  Party[Business Party / claimed real-world actor] --> Claim[Representation / obligation claim]
  Organization[Globiq Organization workspace] --> Membership[Platform Membership]
  User[Globiq User] --> Membership
  Organization --> Case[Private Trade Case]
  Case --> Doc[Document / evidence source]
  Doc --> Rev[Immutable Document Version]
  Rev --> Candidate[AI Field Candidate]
  Rev --> Review[Independent Human Review]
  Review --> Link[Confirmed Version & Scope Link]
  Rev --> Link
  Link --> Compare[Qualified Comparison]
  Compare --> Finding[Finding and disposition]
  Rights[Operation-specific rights] -.qualifies.-> Review
  Rights -.qualifies.-> Compare
  Source[External issuer / source] -.claim provenance.-> Rev
  Flow[Permitted Trade Flow Study] --> Catalog[Synthetic Catalog Release]
  Catalog --> Fictional[Fictional Supplier/Product Cards]
  Catalog -.no mandatory linkage.-> Case
```

## Non-synonymous concepts
| Term | Meaning | Must NOT imply |
|---|---|---|
| `User` | Account/person used to enter Globiq | Commercial party or current admin role |
| `Membership` | Time/state-bound link between User and Organization | Person uniqueness across all accounts or supplier's legal authority |
| `Organization` | Private workspace/tenant boundary | Legal ownership of all uploaded source rights |
| `BusinessParty` | Buyer/Supplier/Issuer/etc as represented in transaction claim | Platform login or verified real-world entity |
| `RepresentationClaim` | Person/entity acts for a party, based on evidence | Valid grant for all commercial decisions |
| `TradeCase` | Internal context for documentary work | Verified purchase order, actual shipment, legal relationship |
| `Document` | Logical identity of a trade document within current case | One original source universally shared across cases |
| `DocumentVersion` | Specific immutable uploaded source revision | Latest means effective, genuine or reviewed |
| `EvidenceArtifact/Locator` | Traceable material and exact reference, or explicit unavailable marker | Authentic, usable or disclosure-permitted without independent checks |
| `FieldCandidate` | AI proposed typed value/state with provenance | Accepted field or commercial truth |
| `ReviewEvent` | Version-scoped qualified human decision/field correction | Approval of shipment, bank or customs acceptance |
| `VersionScopeLink` | Two exact document-version refs and shipment/lot/line mapping | Same Case or PO guarantees comparability |
| `ComparisonRun` | One bounded execution of qualified deterministic rule(s) | Exhaustive compliance verification |
| `Finding` | Discrepancy/observation requiring separate disposition | Proven breach or automatic resolution |
| `Freshness` | Relevance to current versions/link/rule | Rights/reviewer independence still valid |
| `Reliance` | Whether current use of decision is qualified or HELD | Replacement for historical fact |
| `RightsQualification` | Per action/resource/purpose/recipient/derivative policy decision | One global `can_read` Boolean for all future actions |
| `CatalogRelease` | Versioned synthetic browse dataset | Real offers or supplier verification |

## Existing trade reality vs MVP
- The BA09/SD02 trade context allows one-to-many shipments, partial deliveries, external parties, obligations and disputed outcomes. **Those cardinalities are explicitly NOT frozen.**
- MVP focuses on source document review and exact-version/scope comparison; use **scoped references** to shipment/lot/line rather than designing global freight logistics system.
- TradeCase does not require sourcing journey. RJ-01 browse is independent of RJ-02 review (MVP-SC/SD02 INV-01).
- Retain distinction `uploaded ≠ issued ≠ authenticated ≠ rights-owned`; `reviewed ≠ legally/commercially accepted`.

# 08 — Document Intelligence golden path and bounded comparison semantics

**Current first slice:** private Trade Case → synthetic/permitted Commercial Invoice + Packing List → field candidates → independent human field review → independent exact-version/scope confirmation → explicit qualified comparison → finding/disposition → optional explicit re-check.

## Logical command sequence / no API paths frozen
1. `CreateTradeCase`: actor currently authorized in same organization; source rights and business role separately represented.
2. `UploadDocumentVersion(document, source)`: create immutable version and observed uploader maker attribution; classify `Commercial Invoice`/`Packing List` as *candidate family*, store claims and permitted source ref; do not assume authenticity.
3. `RequestExtraction(document_version_id)`: rights-qualified call through replaceable AI/Data contract. Request includes version, allowed task/purpose and bounded source; AI may return `UNREADABLE`, `MISSING`, `AMBIGUOUS`, `UNAVAILABLE` evidence.
4. `ProposeFieldCorrection`: records human suggestion with evidence; Contributor's suggestion not equal qualified approval.
5. `ConfirmFieldReview`: independent Reviewer, version-scoped typed field/value/unit/evidence, guards at effect-time; Reviewer may correct AI field proposals without changing immutable source.
6. `ConfirmVersionScopeLink(invoice_version, packing_version, scope_mapping)`: independent of Makers of **both**, qualified required review refs and scope evidence; same PO/Case alone insufficient.
7. `RequestComparison(link_id, exact_versions, ruleset, intent)`: Contributor or Reviewer in authorized case, explicit; rule must be qualified for applicable fields/UOM/lot; rights qualified.
8. `RecordResult`: immutable rule snapshot, source version refs, bounded outcome and per-rule evidence; optional Findings are independent from outcome and from admin closure.
9. `NewInvoiceVersion`: v1 historical decisions persist, affected comparison becomes STALE; v2 does not inherit review/link.
10. `ExplicitRecheck`: new distinct request+result using newly qualified review/link and sources; no background auto recheck.

## Field applicability starter set (12 founder fields)
| Field | Primary source/use | Qualifier |
|---|---|---|
| Supplier name | Invoice claim | Party string != verified party |
| Buyer name | Invoice claim | Party string != membership |
| Invoice number | Invoice | External value not primary global ID |
| PO number | Invoice/cross-reference | Same PO alone insufficient for link |
| Total value | Invoice | Currency+context; no automatic payment confirmation |
| Currency | Invoice | Explicit code/value qualifiers |
| Incoterms | Invoice | Claimed commercial term, not verified legal applicability |
| Item description | Invoice/Packing list | Item semantics and line scope need match qualification |
| Quantity | Invoice/Packing list | Unit and lot scope required |
| UOM | Both where applicable | No unqualified numeric conversion |
| Net Weight | Packing list where applicable | Unit, shipment/lot scope |
| Gross Weight | Packing list where applicable | Unit, shipment/lot scope |

**Do not require all 12 fields on all documents.** DocumentFamilyProfile decides applicable fields by type/subtype and qualified rules. Neither string match nor high AI confidence is proof of typed equivalence.

## Rule evaluation boundary
- `NOT_RUN` when prerequisites are unqualified; an inconclusive result when a qualified evaluation cannot establish match/discrepancy. Specific rule-by-rule distinction still to be frozen.
- `MATCHED` is only equality/compatibility under named rule, version, unit and mapping, not shipment clearance.
- A late provenance Hold blocks current reliance on affected review/link/comparison even if outcome historically MATCHED and Freshness still CURRENT.
- Finding disposition event cannot silently change result. Admin-only no rights to review documents, confirm links or close findings by inference.

## Future extension (not in first vertical slice)
- 15 total targeted document families. Only Commercial Invoice + Packing List first slice. Credit Note, Receipt (explicit subtype), GRN are distinct targets; remainder from authoritative family register only, no invented support status.
- Full L/C/UCP-specific or cross-border legal compliance has not been authorized as universal automatic engine.
- Multi-shipment, many-to-many line mapping, externally issued document acceptance and real customer document rights are open for business/domain review.

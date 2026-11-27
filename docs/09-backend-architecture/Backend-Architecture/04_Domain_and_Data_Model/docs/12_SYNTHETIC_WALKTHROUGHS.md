# 12 — Worked synthetic walkthroughs / QA oracles

All IDs and values below are **invented fixtures**. They are not real invoices, suppliers, customer evidence, or executed backend results.

## W1 — Qualified first slice, independent human
- `Org O-01`; Ahmed has ACTIVE Contributor membership, Mona has ACTIVE Reviewer membership.
- `Case C-01`, `Document Invoice DI-01, Version IV-01` & `Document Packing DP-01, Version PV-01`; Ahmed uploads both → Maker Set for each includes Ahmed.
- AI attempt produces `Invoice.qty=100 cartons` and `Packing.qty=100 cartons` with explicit evidence positions or `UNAVAILABLE` if not available. Completeness and rules must be independently qualified.
- Mona independently reviews required scoped fields, corrects candidates if justified; creates version-specific ReviewEvents R-I/R-P.
- Mona confirms Link L-01 for exact `IV-01`+`PV-01`, `LOT-A`, mapped lines, evidence/rights.
- Ahmed makes explicit Compare Request Q-01; rule `quantity_same_uom` qualified; bounded result C-01 might be `MATCHED`. **No shipment compliance claim.**

## W2 — New invoice version
- `IV-02` uploaded; new immutable DocumentVersion, new Maker Set, R-I and L-01 do not transfer.
- Previous C-01 stays historically `MATCHED`, current freshness for impacted link becomes `STALE`.
- No auto-run; only after v2 review+link and explicit request Q-02 produce new C-02.

## W3 — Source mismatch but correct source evidence
- Invoice `100 cartons`, Packing `110 cartons` same qualified `LOT-A` / line / UOM → comparison may produce `POTENTIAL_DISCREPANCY`, with Finding F-01.
- Reviewer closes F-01 with reason after follow-up. F-01 disposition changes, but Comparison C-03 historical Outcome remains discrepancy; neither legal breach nor cargo condition inferred.

## W4 — No comparable scope
- Invoice item line says LOT-A, packing item line ambiguous LOT-B/C, or quantity UOM incompatible with no qualified conversion.
- Even though same Case, same supplier name or same PO, link/comparison is not qualified. No false `MATCHED`; may return `NOT_RUN` or rule-scoped `INCONCLUSIVE` under yet-to-be-frozen rule criteria.

## W5 — Maker conflict discovered late
- Mona previously reviewed and linked an Invoice she later is shown to have materially prepared.
- Independent Triage/qualified protective Hold on R-I and actual descendants L/C. C outcome preserved, current `Reliance=HELD`; `Freshness` is a separate dimension.
- Sara (independent Reviewer) evaluates new evidence. Confirmed conflict needs fresh qualified Review and Link where affected, then explicit recheck; disproved claim may restore qualification after all other holds inspected.

## W6 — Viewer and Admin-only projections
- Viewer authorized to case lifecycle can see `execution_state` and `freshness` **if qualified rights**; never discrepancy count, outcome, amount or evidence through summary.
- Admin with no operational role sees no business document details by virtue of Admin Grant alone; any guessed ID of other org must not confirm existence.

## W7 — Marketplace independent
- A permitted source record claims `Country-A → HS product group → Country-B` in period `P`, but proves no specific company.
- AI/Data builds invented company `Demo Exporter 001` and fictional products. Catalog release includes `is_synthetic=true`, data source/period/rights/method version and separation of trade-flow observation from invented company details.
- A user browses list/detail; no Search API or automatic TradeCase creation.

## W8 — Receipt ambiguity / family target
- Receipt uploaded but `payment receipt` vs `goods receipt` subtype unresolved → `NOT_YET_QUALIFIED` for subtype-specific rule. No guessing payment/receiving legal meaning. The 15 families remain targets, not supported.

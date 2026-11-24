# Manual review: item-table regions, party regions and roles (OI-22 fix, Phase 3)

**What this is.** One reviewer (the assistant) looked at real dataset pages with Understanding's regions drawn on them
(`evaluation/region_review_render.py`, 2026-11-22) and compared them with what the page shows. It is **not** a measurement
and **not** human annotation by the team. All documents are template-generated dataset PDFs (text layer); nothing here says
how real client documents behave. Measurements against generator labels are in `party_roles_eval.md` and
`extraction_eval_*.md`.

**Documents (cache stem; 14 page images viewed):** `test__invoice__4459` (en, header grid, two tax lines),
`validation__invoice__0` (en, sidebar, issuer name wrapped before "Ltd"), `test__purchase_order__0` (fr, sidebar),
`train__purchase_order__1153` (en, header grid, carrier name wrapped in its cell), `test__packing_slip__4995` (en, 2 pages,
item table continued on page 2, wrapped Unit cells), `test__shipping_order__4403` (en), `test__credit_note__4412` (en,
ORIGINAL INVOICE printed twice), `test__goods_received_note__0` (fr, "Reçu" column). Rendered but not looked at:
`train__packing_slip__10512`, `train__shipping_order__14072`, `train__packing_slip__23365`, `validation__credit_note__0`.

## Item tables (OI-22 finding 1: header band only)
- On every page viewed, the item table region covers the column header and **every** item row; the rows are numbered in the
  order printed. Totals, notes, payment terms, bank details and signatures are outside the table (`below_table`, with region
  `summary` or `section`). Before the fix all of them were `below_table` and the rows were not separable.
- French sidebar layouts: the header split over two blocks ("Réf. … Prix unitaire" and "Remise / Montant HT") and the
  wrapped "Prix / unitaire" and "Montant / HT" headings are one header with six columns.
- Packing slip on two pages: page 2's repeated header is a header, not an item, and its rows continue the page-1 table.
- Wrapped Unit cells ("10 boxes x 20 / bags") form extra blocks on the row's band; they stay with their row.
- Header grids found by PyMuPDF (NUMBER / DATE / …) are `metadata`, not item tables.

## Party regions (OI-22 finding 6: missing party labels)
- Every party heading on the pages viewed is now recognised and linked to the right block: BILL TO, SHIP TO, CONSIGNEE,
  CARRIER (heading over a cell, and "Transporteur / Name" in one block), VENDOR, DELIVER TO, FOURNISSEUR.
- BILL TO and SHIP TO side by side each keep their own block; VENDOR and DELIVER TO likewise.
- Roles drawn: invoice/credit note/packing slip BILL TO → buyer (convention, guide 6.2, proposal); PO VENDOR/FOURNISSEUR →
  supplier; CONSIGNEE → consignee; CARRIER → carrier; DELIVER TO and SHIP TO → delivery party, no role.
- Issuer: the header company name was boxed on every page. On `validation__invoice__0` the name block is
  "Meridian Components & Co. / Ltd"; the frozen rules took only the first line. This was fixed after the held-out run
  (a second line made only of legal-form words is part of the name); see `extraction_eval_held_out_frozen_rules.md`.

## Still open (not changed in this milestone)
- OI-22 (b) the title region still applies to page 2+; (d) a title split into two blocks is still not matched;
  (e) supporting label ids that mix unrelated texts were kept unchanged so the classifier is unchanged.
- Taglines, the PAID stamp, "Approved by" and similar text stay `unassigned` or `metadata`: no region is claimed without
  evidence.
- A party name wrapped over two lines for another reason ("Competition Bike Training / Systems") keeps only the first line:
  the second line cannot be told apart from an address line from the text alone.

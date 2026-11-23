# Manual review: zone detection (U2) and label matching (U3)

**What this is.** A person (the assistant, looking at the images) compared the automatic output with the real PDF pages. It is **not** an automated test and **not** a measurement. No code, vocabulary or threshold was changed because of it; it only records what was seen.

**How.** `evaluation/zone_review_render.py` draws, on the actual PDF pages, a box around every text block coloured by its zone (red = title region, blue = above_table, green = table, orange = below_table, grey = body, purple = footer, yellow = repeated), plus the label ids that matched. 12 text-based documents from the evaluation cache were viewed (14 page images). Two further pages were rendered but not looked at (account statement p2 of the first sample, receipt p2).

**Documents reviewed** (cache stem, language): invoice `test__invoice__4459` (en); account statement `train__account_statement__487` (en); receipt `train__receipt__0` (fr, A5, 2 pages, p1 viewed); inventory report `test__inventory_report__0` (fr, p1+p2); goods received note `test__goods_received_note__0` (fr); shipping order `test__shipping_order__4403` (en); employment certificate `test__employment_certificate__0` (fr, letter without table); quote `test__quote__0` (fr); packing slip `test__packing_slip__4995` (en, p1+p2); work order `train__work_order__0` (en); purchase order `test__purchase_order__0` (fr); credit note `test__credit_note__4412` (en).

All of them are template-generated dataset documents; nothing here says how real client documents behave.

## What worked (seen on every document reviewed)
- **Titles**: the title block was found and matched in all 12, including titles wrapped over two lines inside one block ("Shipping / Order", "Packing / Slip", "État des / stocks") and French titles with accents. The red title region always contained the real title.
- **Block boxes**: every drawn box sits on its text; coordinates are usable as evidence locations.
- **Footers / page markers**: the bottom line ("Page 1 / 2") was always flagged `footer`.
- **Standard labels**: BILL TO, SHIP TO, FACTURER À, CUSTOMER, Valable jusqu'au, Demandé par, Servi par, ORIGINAL INVOICE, REASON, Opening balance were matched where expected (exact, whole-block).
- **Letter without table** (employment certificate): all blocks `body`, title found; nothing odd.

## Findings (problems or limits), by importance for later phases
1. **Detected "table" = header band or key/value grid only, never the item rows.** On invoice, GRN, quote, PO, shipping order, packing slip, credit note and work order, `find_tables` marks the header row (and the NUMBER/DATE/... key-value grid) as `table`; every item row, subtotal, total, signature line and footer sentence is `below_table`. On the inventory report no item table was detected at all. So the zone `below_table` mixes items, totals and notes, and `table` cannot be used to isolate item rows. Item/total separation will have to come from elsewhere (Phase 3 / Extraction); zones should not be trusted for it.
2. **Title region is the top 40% of every page, including page 2+.** On continuation pages (inventory p2, packing slip p2) the repeated table header and the first data rows are flagged `title_region`. A word equal to a title in such a header would count as a title candidate (low risk: whole-block match is required, and the census found titles only where expected, but the flag has no meaning on page 2+).
3. **Title wrapped into two separate blocks** (account statement 487: `STATEMENT OF` and `ACCOUNT` are two blocks). Seen on the image: one visual line, split by the text extraction. The rules return `unresolved` (the safe outcome). A real gap in matching.
4. **Repeated table headers on page 2 are not recognised as `repeated`.** The repeated-block test needs the same text at about the same height on both pages; a table header that is mid-page on page 1 and at the top on page 2 is missed (inventory, packing slip). The guide says repeated headers are not data.
5. **Label ids mix unrelated texts, so some label matches are semantically wrong:** `quantity_ordered` also holds "due date"/"end date" (matches on invoices, quotes, work orders); `pickup_date` also holds "consignee", "destinataire", "transporteur", "deliver by" (matches on GRNs, purchase orders, shipping orders); `total_received` also holds "received by" and `packed_by` also "packages" (a packing slip shows both); `stock_value` holds "units on hand". They only feed the weak supporting score and changed no decision (see the supporting-label check), but they must not be reused as field labels in Phase 3.
6. **Party labels incomplete for Phase 3:** only `bill_to`, `ship_to`, `supplier`, `customer` are party labels. Seen and unmatched as party labels: CONSIGNEE, CARRIER, FOURNISSEUR, DESTINATAIRE, TRANSPORTEUR, LIVRER À (and "Numéro"/"Number", which is not a party label). The French `supplier` list is empty.
7. **Key/value pairs come as `Label\nValue` blocks or as separate label and value blocks** depending on the template (grid cells vs two-line blocks). U3 only matches the label, as designed; pairing labels with values is not done anywhere yet.
8. **Item rows are split into several overlapping blocks** (name, sub-description, price columns; a long description wraps into its own block). Not a zone problem; it matters for Extraction.

## Effect on the classifier
None of findings 1, 2, 4–8 changed any document-type decision in the censuses and checks run so far; finding 3 caused the one unresolved document (an account statement) found in about 770 cached documents. Findings 1, 2, 4 and 6 are the ones to resolve before Phase 3 relies on zones or party labels.

## Not done
No automatic check compares zones with reference zones (none exist). A single reviewer looked at 12 documents.

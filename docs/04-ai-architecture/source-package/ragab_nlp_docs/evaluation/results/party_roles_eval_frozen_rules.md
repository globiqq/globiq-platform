> **Frozen-rules run (2026-11-22).** This is the result of the FIRST and only run on the held-out documents with the Extraction/Phase 3 rules frozen after development on the train split. One fix was made AFTER seeing it (a party name wrapped before its legal form, 'Meridian Components & Co.' / 'Ltd'); the post-fix results are in the files without '_frozen_rules', and for that case the held-out set is no longer independent.

# Understanding Phase 3 and OI-22: party regions, issuer, roles, item-table rows

Answer keys: generator labels (template-generated dataset), not human review. For invoice-like types the generator's issuer/bill_to placement mirrors the guide 6.2 convention, so a 'right' role means name and region were found, not that the convention is approved. development = train split (the vocabulary was written from it); held_out = validation + test.

## development

| type | item documents | rows key / found | documents with equal row count |
|---|---:|---|---:|
| invoice | 57 | 338 / 338 | 57 |
| purchase_order | 56 | 112 / 112 | 56 |
| packing_slip | 56 | 356 / 356 | 56 |
| shipping_order | 59 | 289 / 289 | 59 |
| credit_note | 59 | 95 / 95 | 59 |
| goods_received_note | 60 | 107 / 107 | 60 |

| type | issuer outcome:name |
|---|---|
| invoice | ambiguous:right 5, resolved:right 52 |
| purchase_order | ambiguous:right 2, resolved:right 54 |
| packing_slip | ambiguous:right 8, resolved:right 48 |
| shipping_order | ambiguous:right 6, resolved:right 53 |
| credit_note | ambiguous:right 7, resolved:right 52 |
| goods_received_note | ambiguous:right 9, resolved:right 51 |

| type, party heading | association:name |
|---|---|
| credit_note, bill_to | resolved:right 59 |
| goods_received_note, carrier | no_key 60 |
| goods_received_note, supplier | resolved:right 60 |
| invoice, bill_to | resolved:right 57 |
| invoice, customer | no_key 2 |
| invoice, ship_to | resolved:right 19 |
| packing_slip, bill_to | resolved:right 56 |
| packing_slip, carrier | no_key 56 |
| packing_slip, customer | no_key 2 |
| packing_slip, ship_to | resolved:right 17 |
| purchase_order, carrier | no_key 56 |
| purchase_order, deliver_to | resolved:right 45 |
| purchase_order, supplier | resolved:right 14 |
| purchase_order, vendor | resolved:right 41, resolved:wrong 1 |
| shipping_order, carrier | resolved:right 59 |
| shipping_order, consignee | resolved:right 59 |

| type, role | outcome counts |
|---|---|
| credit_note, buyer | resolved:right 59 |
| credit_note, carrier | unresolved 59 |
| credit_note, consignee | unresolved 59 |
| credit_note, shipper | unresolved 59 |
| credit_note, supplier_seller | ambiguous 7, resolved:right 52 |
| goods_received_note, buyer | unresolved 60 |
| goods_received_note, carrier | resolved 60 |
| goods_received_note, consignee | unresolved 60 |
| goods_received_note, shipper | unresolved 60 |
| goods_received_note, supplier_seller | resolved:right 60 |
| invoice, buyer | resolved:right 56, unresolved 1 |
| invoice, carrier | unresolved 57 |
| invoice, consignee | unresolved 57 |
| invoice, shipper | unresolved 57 |
| invoice, supplier_seller | ambiguous 5, resolved:right 51, unresolved 1 |
| packing_slip, buyer | resolved:right 56 |
| packing_slip, carrier | resolved 56 |
| packing_slip, consignee | unresolved 56 |
| packing_slip, shipper | unresolved 56 |
| packing_slip, supplier_seller | ambiguous 8, resolved:right 48 |
| purchase_order, buyer | ambiguous 2, resolved:right 54 |
| purchase_order, carrier | resolved 56 |
| purchase_order, consignee | unresolved 56 |
| purchase_order, shipper | unresolved 56 |
| purchase_order, supplier_seller | resolved:name_differs 1, resolved:right 55 |
| shipping_order, buyer | unresolved 59 |
| shipping_order, carrier | resolved:right 59 |
| shipping_order, consignee | resolved:right 59 |
| shipping_order, shipper | ambiguous 6, resolved:right 53 |
| shipping_order, supplier_seller | unresolved 59 |

## held_out

| type | item documents | rows key / found | documents with equal row count |
|---|---:|---|---:|
| invoice | 46 | 243 / 243 | 46 |
| purchase_order | 41 | 87 / 87 | 41 |
| packing_slip | 44 | 215 / 215 | 44 |
| shipping_order | 50 | 232 / 232 | 50 |
| credit_note | 50 | 80 / 80 | 50 |
| goods_received_note | 50 | 115 / 115 | 50 |

| type | issuer outcome:name |
|---|---|
| invoice | resolved:other 9, resolved:right 37 |
| purchase_order | resolved:other 3, resolved:right 38 |
| packing_slip | resolved:other 9, resolved:right 35 |
| shipping_order | resolved:other 8, resolved:right 42 |
| credit_note | resolved:other 12, resolved:right 38 |
| goods_received_note | resolved:other 8, resolved:right 42 |

| type, party heading | association:name |
|---|---|
| credit_note, bill_to | resolved:right 50 |
| goods_received_note, carrier | no_key 50 |
| goods_received_note, supplier | resolved:right 50 |
| invoice, bill_to | resolved:right 46 |
| invoice, customer | no_key 4 |
| invoice, ship_to | resolved:right 11 |
| packing_slip, bill_to | resolved:right 44 |
| packing_slip, carrier | no_key 44 |
| packing_slip, customer | no_key 5 |
| packing_slip, ship_to | resolved:right 11 |
| purchase_order, carrier | no_key 41 |
| purchase_order, deliver_to | resolved:right 39 |
| purchase_order, supplier | resolved:right 24, resolved:wrong 1 |
| purchase_order, vendor | resolved:right 16 |
| shipping_order, carrier | resolved:right 50 |
| shipping_order, consignee | resolved:right 50 |

| type, role | outcome counts |
|---|---|
| credit_note, buyer | resolved:right 50 |
| credit_note, carrier | unresolved 50 |
| credit_note, consignee | unresolved 50 |
| credit_note, shipper | unresolved 50 |
| credit_note, supplier_seller | resolved:name_differs 12, resolved:right 38 |
| goods_received_note, buyer | unresolved 50 |
| goods_received_note, carrier | resolved 50 |
| goods_received_note, consignee | unresolved 50 |
| goods_received_note, shipper | unresolved 50 |
| goods_received_note, supplier_seller | resolved:right 50 |
| invoice, buyer | resolved:right 46 |
| invoice, carrier | unresolved 46 |
| invoice, consignee | unresolved 46 |
| invoice, shipper | unresolved 46 |
| invoice, supplier_seller | resolved:name_differs 9, resolved:right 37 |
| packing_slip, buyer | resolved:right 44 |
| packing_slip, carrier | resolved 44 |
| packing_slip, consignee | unresolved 44 |
| packing_slip, shipper | unresolved 44 |
| packing_slip, supplier_seller | resolved:name_differs 9, resolved:right 35 |
| purchase_order, buyer | resolved:name_differs 3, resolved:right 38 |
| purchase_order, carrier | resolved 41 |
| purchase_order, consignee | unresolved 41 |
| purchase_order, shipper | unresolved 41 |
| purchase_order, supplier_seller | resolved:name_differs 1, resolved:right 40 |
| shipping_order, buyer | unresolved 50 |
| shipping_order, carrier | resolved:right 50 |
| shipping_order, consignee | resolved:right 50 |
| shipping_order, shipper | resolved:name_differs 8, resolved:right 42 |
| shipping_order, supplier_seller | unresolved 50 |


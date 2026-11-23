> **Frozen-rules run (2026-11-22).** This is the result of the FIRST and only run on the held-out documents with the Extraction/Phase 3 rules frozen after development on the train split. One fix was made AFTER seeing it (a party name wrapped before its legal form, 'Meridian Components & Co.' / 'Ltd'); the post-fix results are in the files without '_frozen_rules', and for that case the held-out set is no longer independent.

# Extraction 0.1 evaluation: held_out (validation, test splits)

Answer keys: **generator labels** of a template-generated dataset (not human-reviewed). Nothing here says how Extraction performs on real trade documents. 'exact' = compared with the value as printed; 'digits' = the key is not printed in that form, only digits compared (weaker).

## Documents

| type | documents | statuses |
|---|---:|---|
| invoice | 46 | extracted 46 |
| purchase_order | 41 | extracted 41 |
| packing_slip | 44 | extracted 44 |
| shipping_order | 50 | extracted 50 |
| credit_note | 50 | extracted 50 |
| goods_received_note | 50 | extracted 50 |

## Header fields

| type | field | mode | correct | wrong | ambiguous (right value among alternatives / not) | false absence | absent correctly | false presence | not covered | source refs right/checked |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---|
| credit_note | buyer_name | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| credit_note | credit_note_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| credit_note | credit_reason | exact | 48 | 2 | 0 / 0 | 0 | 0 | 0 | 0 | 48/48 |
| credit_note | customer_or_account_id | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | dates_by_role.date | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| credit_note | document_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| credit_note | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 50 | 0/0 |
| credit_note | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 50 | 0 | 0 | 0/0 |
| credit_note | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 50 | 0/0 |
| credit_note | original_invoice_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| credit_note | subtotal | digits | 20 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | supplier_name | exact | 38 | 12 | 0 / 0 | 0 | 0 | 0 | 0 | 38/38 |
| credit_note | tax_amount | digits | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | total_before_tax | digits | 30 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | total_value | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| goods_received_note | carrier | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| goods_received_note | dates_by_role.date | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| goods_received_note | document_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| goods_received_note | grn_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| goods_received_note | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 50 | 0/0 |
| goods_received_note | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 50 | 0/0 |
| goods_received_note | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 50 | 0/0 |
| goods_received_note | supplier_name | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| invoice | buyer_name | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 46/46 |
| invoice | customer_or_account_id | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | dates_by_role.date | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 46/46 |
| invoice | document_reference | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 46/46 |
| invoice | freight_charge | digits | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 46 | 0/0 |
| invoice | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 46 | 0 | 0 | 0/0 |
| invoice | invoice_number | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 46/46 |
| invoice | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 46 | 0/0 |
| invoice | payment_terms | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | po_number | exact | 16 | 0 | 0 / 0 | 0 | 30 | 0 | 0 | 0/0 |
| invoice | sales_order_number | exact | 35 | 0 | 0 / 0 | 0 | 11 | 0 | 0 | 0/0 |
| invoice | subtotal | digits | 21 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | supplier_name | exact | 37 | 9 | 0 / 0 | 0 | 0 | 0 | 0 | 37/37 |
| invoice | tax_amount | digits | 39 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | total_before_tax | digits | 25 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | total_value | exact | 46 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 46/46 |
| packing_slip | buyer_name | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 44/44 |
| packing_slip | carrier | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| packing_slip | customer_or_account_id | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| packing_slip | dates_by_role.date | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 44/44 |
| packing_slip | document_reference | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 44/44 |
| packing_slip | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 44 | 0 | 0 | 0/0 |
| packing_slip | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 44 | 0/0 |
| packing_slip | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 44 | 0 | 0 | 0/0 |
| packing_slip | package_count | exact | 44 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 44/44 |
| packing_slip | po_number | exact | 14 | 0 | 0 / 0 | 0 | 30 | 0 | 0 | 0/0 |
| packing_slip | sales_order_number | exact | 33 | 0 | 0 / 0 | 0 | 11 | 0 | 0 | 0/0 |
| packing_slip | supplier_name | exact | 35 | 9 | 0 / 0 | 0 | 0 | 0 | 0 | 35/35 |
| packing_slip | total_weight | exact | 25 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 25/25 |
| purchase_order | buyer_name | exact | 38 | 3 | 0 / 0 | 0 | 0 | 0 | 0 | 38/38 |
| purchase_order | carrier | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | customer_or_account_id | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | dates_by_role.date | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 41/41 |
| purchase_order | document_reference | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 41/41 |
| purchase_order | freight_charge | digits | 6 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 41 | 0/0 |
| purchase_order | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 41 | 0 | 0 | 0/0 |
| purchase_order | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 41 | 0/0 |
| purchase_order | payment_terms | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | po_number | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 41/41 |
| purchase_order | subtotal | digits | 16 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | supplier_name | exact | 40 | 1 | 0 / 0 | 0 | 0 | 0 | 0 | 40/40 |
| purchase_order | tax_amount | digits | 31 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | total_before_tax | digits | 25 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | total_value | exact | 41 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 41/41 |
| shipping_order | carrier | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| shipping_order | consignee | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| shipping_order | dates_by_role.date | exact | 49 | 0 | 1 / 0 | 0 | 0 | 0 | 0 | 49/49 |
| shipping_order | declared_value | exact | 35 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 35/35 |
| shipping_order | document_reference | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| shipping_order | freight_charge | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| shipping_order | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 50 | 0 | 0 | 0/0 |
| shipping_order | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 50 | 0 | 0 | 0/0 |
| shipping_order | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 50 | 0 | 0 | 0/0 |
| shipping_order | package_count | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 50/50 |
| shipping_order | sales_order_number | exact | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| shipping_order | total_weight | exact | 24 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 24/24 |

## Currency (raw mark as printed; never converted to a code)

| type | outcome counts |
|---|---|
| credit_note | symbol_kept_as_printed_and_ambiguous 50 |
| invoice | symbol_kept_as_printed_and_ambiguous 46 |
| purchase_order | symbol_kept_as_printed_and_ambiguous 41 |

## Item rows

| type | documents | rows (key / found) | documents with equal row count | rows checked | rows with every checked cell right | alignment outcomes per document |
|---|---:|---|---:|---:|---:|---|
| credit_note | 50 | 80 / 80 | 50 | 80 | 80 | resolved 50 |
| goods_received_note | 50 | 115 / 115 | 50 | 115 | 115 | resolved 50 |
| invoice | 46 | 243 / 243 | 46 | 243 | 243 | resolved 46 |
| packing_slip | 44 | 215 / 215 | 44 | 215 | 203 | ambiguous/resolved 5, resolved 39 |
| purchase_order | 41 | 87 / 87 | 41 | 87 | 87 | resolved 41 |
| shipping_order | 50 | 232 / 232 | 50 | 228 | 221 | ambiguous/resolved 4, resolved 43, resolved/unaligned 1, unaligned 2 |

## Item columns

| type | column | correct | wrong | ambiguous | empty | source refs right/checked |
|---|---|---:|---:|---:|---:|---|
| credit_note | col_amount | 80 | 0 | 0 | 0 | 80/80 |
| credit_note | col_description | 80 | 0 | 0 | 0 | 80/80 |
| credit_note | col_item_code | 80 | 0 | 0 | 0 | 0/0 |
| credit_note | col_quantity | 80 | 0 | 0 | 0 | 0/0 |
| credit_note | col_unit_price | 80 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_accepted | 115 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_description | 115 | 0 | 0 | 0 | 115/115 |
| goods_received_note | col_item_code | 115 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_ordered | 115 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_received | 115 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_rejected | 115 | 0 | 0 | 0 | 0/0 |
| invoice | col_amount | 243 | 0 | 0 | 0 | 243/243 |
| invoice | col_description | 243 | 0 | 0 | 0 | 243/243 |
| invoice | col_item_code | 243 | 0 | 0 | 0 | 0/0 |
| invoice | col_quantity | 243 | 0 | 0 | 0 | 0/0 |
| invoice | col_unit_price | 243 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_backordered | 13 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_description | 203 | 0 | 12 | 0 | 203/203 |
| packing_slip | col_item_code | 215 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_ordered | 215 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_shipped | 215 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_unit | 115 | 0 | 12 | 0 | 0/0 |
| purchase_order | col_amount | 87 | 0 | 0 | 0 | 87/87 |
| purchase_order | col_description | 87 | 0 | 0 | 0 | 87/87 |
| purchase_order | col_item_code | 87 | 0 | 0 | 0 | 0/0 |
| purchase_order | col_quantity | 87 | 0 | 0 | 0 | 0/0 |
| purchase_order | col_unit_price | 87 | 0 | 0 | 0 | 0/0 |
| shipping_order | col_description | 228 | 0 | 0 | 0 | 228/228 |
| shipping_order | col_item_code | 228 | 0 | 0 | 0 | 0/0 |
| shipping_order | col_quantity | 221 | 0 | 7 | 0 | 0/0 |

## Error examples (first ones per field; full list in the JSON)

- credit_note / credit_reason: ('test__credit_note__1927', 'wrong', 'Marchandise endommagée', 'Marchandise endommagée pendant le transport'); ('test__credit_note__5042', 'wrong', 'Marchandise endommagée', 'Marchandise endommagée pendant le transport')
- credit_note / supplier_name: ('validation__credit_note__105', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__credit_note__1161', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__credit_note__1267', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd')
- invoice / supplier_name: ('validation__invoice__0', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__invoice__1745', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__invoice__1933', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd')
- packing_slip / supplier_name: ('validation__packing_slip__0', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__packing_slip__1076', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__packing_slip__1291', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd')
- purchase_order / buyer_name: ('validation__purchase_order__0', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__purchase_order__157', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd'); ('validation__purchase_order__471', 'wrong', 'Meridian Components & Co.', 'Meridian Components & Co. Ltd')
- purchase_order / supplier_name: ('test__purchase_order__162', 'wrong', 'Competition Bike Training', 'Competition Bike Training Systems')

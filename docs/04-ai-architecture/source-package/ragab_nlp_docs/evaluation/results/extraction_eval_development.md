# Extraction 0.1 evaluation: development (train split)

Answer keys: **generator labels** of a template-generated dataset (not human-reviewed). Nothing here says how Extraction performs on real trade documents. 'exact' = compared with the value as printed; 'digits' = the key is not printed in that form, only digits compared (weaker).

## Documents

| type | documents | statuses |
|---|---:|---|
| invoice | 57 | extracted 56, type_unresolved 1 |
| purchase_order | 56 | extracted 56 |
| packing_slip | 56 | extracted 56 |
| shipping_order | 59 | extracted 59 |
| credit_note | 59 | extracted 59 |
| goods_received_note | 60 | extracted 60 |

## Header fields

| type | field | mode | correct | wrong | ambiguous (right value among alternatives / not) | false absence | absent correctly | false presence | not covered | source refs right/checked |
|---|---|---|---:|---:|---|---:|---:|---:|---:|---|
| credit_note | buyer_name | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | credit_note_reference | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | credit_reason | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | customer_or_account_id | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | dates_by_role.date | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | document_reference | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 59 | 0/0 |
| credit_note | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 59 | 0 | 0 | 0/0 |
| credit_note | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 59 | 0/0 |
| credit_note | original_invoice_reference | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| credit_note | subtotal | digits | 40 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | supplier_name | exact | 52 | 0 | 7 / 0 | 0 | 0 | 0 | 0 | 52/52 |
| credit_note | tax_amount | digits | 55 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | total_before_tax | digits | 19 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| credit_note | total_value | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| goods_received_note | carrier | exact | 60 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| goods_received_note | dates_by_role.date | exact | 60 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 60/60 |
| goods_received_note | document_reference | exact | 60 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 60/60 |
| goods_received_note | grn_reference | exact | 60 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 60/60 |
| goods_received_note | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 60 | 0/0 |
| goods_received_note | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 60 | 0/0 |
| goods_received_note | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 60 | 0/0 |
| goods_received_note | supplier_name | exact | 60 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 60/60 |
| invoice | buyer_name | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| invoice | customer_or_account_id | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | dates_by_role.date | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| invoice | document_reference | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| invoice | freight_charge | digits | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 56 | 0/0 |
| invoice | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 56 | 0 | 0 | 0/0 |
| invoice | invoice_number | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| invoice | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 56 | 0/0 |
| invoice | payment_terms | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | po_number | exact | 20 | 0 | 0 / 0 | 0 | 36 | 0 | 0 | 0/0 |
| invoice | sales_order_number | exact | 32 | 0 | 0 / 0 | 0 | 24 | 0 | 0 | 0/0 |
| invoice | subtotal | digits | 40 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | supplier_name | exact | 51 | 0 | 5 / 0 | 0 | 0 | 0 | 0 | 51/51 |
| invoice | tax_amount | digits | 50 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | total_before_tax | digits | 16 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| invoice | total_value | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| packing_slip | buyer_name | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| packing_slip | carrier | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| packing_slip | customer_or_account_id | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| packing_slip | dates_by_role.date | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| packing_slip | document_reference | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| packing_slip | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 56 | 0 | 0 | 0/0 |
| packing_slip | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 56 | 0/0 |
| packing_slip | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 56 | 0 | 0 | 0/0 |
| packing_slip | package_count | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| packing_slip | po_number | exact | 19 | 0 | 0 / 0 | 0 | 37 | 0 | 0 | 0/0 |
| packing_slip | sales_order_number | exact | 40 | 0 | 0 / 0 | 0 | 16 | 0 | 0 | 0/0 |
| packing_slip | supplier_name | exact | 48 | 0 | 8 / 0 | 0 | 0 | 0 | 0 | 48/48 |
| packing_slip | total_weight | exact | 30 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 30/30 |
| purchase_order | buyer_name | exact | 54 | 0 | 2 / 0 | 0 | 0 | 0 | 0 | 54/54 |
| purchase_order | carrier | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | customer_or_account_id | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | dates_by_role.date | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| purchase_order | document_reference | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| purchase_order | freight_charge | digits | 13 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 56 | 0/0 |
| purchase_order | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 56 | 0 | 0 | 0/0 |
| purchase_order | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 0 | 0 | 56 | 0/0 |
| purchase_order | payment_terms | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | po_number | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| purchase_order | subtotal | digits | 42 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | supplier_name | exact | 55 | 1 | 0 / 0 | 0 | 0 | 0 | 0 | 55/55 |
| purchase_order | tax_amount | digits | 48 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | total_before_tax | digits | 14 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| purchase_order | total_value | exact | 56 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 56/56 |
| shipping_order | carrier | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | consignee | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | dates_by_role.date | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | declared_value | exact | 40 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 40/40 |
| shipping_order | document_reference | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | freight_charge | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | gross_weight | exact | 0 | 0 | 0 / 0 | 0 | 59 | 0 | 0 | 0/0 |
| shipping_order | incoterms | exact | 0 | 0 | 0 / 0 | 0 | 59 | 0 | 0 | 0/0 |
| shipping_order | net_weight | exact | 0 | 0 | 0 / 0 | 0 | 59 | 0 | 0 | 0/0 |
| shipping_order | package_count | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 59/59 |
| shipping_order | sales_order_number | exact | 59 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 0/0 |
| shipping_order | total_weight | exact | 22 | 0 | 0 / 0 | 0 | 0 | 0 | 0 | 22/22 |

## Currency (raw mark as printed; never converted to a code)

| type | outcome counts |
|---|---|
| credit_note | symbol_kept_as_printed_and_ambiguous 59 |
| invoice | symbol_kept_as_printed_and_ambiguous 56 |
| purchase_order | symbol_kept_as_printed_and_ambiguous 56 |

## Item rows

| type | documents | rows (key / found) | documents with equal row count | rows checked | rows with every checked cell right | alignment outcomes per document |
|---|---:|---|---:|---:|---:|---|
| credit_note | 59 | 95 / 95 | 59 | 95 | 95 | resolved 59 |
| goods_received_note | 60 | 107 / 107 | 60 | 107 | 107 | resolved 60 |
| invoice | 56 | 311 / 311 | 56 | 311 | 311 | resolved 56 |
| packing_slip | 56 | 356 / 356 | 56 | 356 | 320 | ambiguous 2, ambiguous/resolved 5, resolved 49 |
| purchase_order | 56 | 112 / 112 | 56 | 112 | 112 | resolved 56 |
| shipping_order | 59 | 289 / 289 | 59 | 289 | 270 | ambiguous/resolved 8, resolved 51 |

## Item columns

| type | column | correct | wrong | ambiguous | empty | source refs right/checked |
|---|---|---:|---:|---:|---:|---|
| credit_note | col_amount | 95 | 0 | 0 | 0 | 95/95 |
| credit_note | col_description | 95 | 0 | 0 | 0 | 95/95 |
| credit_note | col_item_code | 95 | 0 | 0 | 0 | 0/0 |
| credit_note | col_quantity | 95 | 0 | 0 | 0 | 0/0 |
| credit_note | col_unit_price | 95 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_accepted | 107 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_description | 107 | 0 | 0 | 0 | 107/107 |
| goods_received_note | col_item_code | 107 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_ordered | 107 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_received | 107 | 0 | 0 | 0 | 0/0 |
| goods_received_note | col_rejected | 107 | 0 | 0 | 0 | 0/0 |
| invoice | col_amount | 311 | 0 | 0 | 0 | 311/311 |
| invoice | col_description | 311 | 0 | 0 | 0 | 311/311 |
| invoice | col_item_code | 311 | 0 | 0 | 0 | 0/0 |
| invoice | col_quantity | 311 | 0 | 0 | 0 | 0/0 |
| invoice | col_unit_price | 311 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_backordered | 35 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_description | 320 | 0 | 36 | 0 | 320/320 |
| packing_slip | col_item_code | 356 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_ordered | 356 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_shipped | 356 | 0 | 0 | 0 | 0/0 |
| packing_slip | col_unit | 167 | 0 | 36 | 0 | 0/0 |
| purchase_order | col_amount | 112 | 0 | 0 | 0 | 112/112 |
| purchase_order | col_description | 112 | 0 | 0 | 0 | 112/112 |
| purchase_order | col_item_code | 112 | 0 | 0 | 0 | 0/0 |
| purchase_order | col_quantity | 112 | 0 | 0 | 0 | 0/0 |
| purchase_order | col_unit_price | 112 | 0 | 0 | 0 | 0/0 |
| shipping_order | col_description | 289 | 0 | 0 | 0 | 289/289 |
| shipping_order | col_item_code | 289 | 0 | 0 | 0 | 0/0 |
| shipping_order | col_quantity | 270 | 0 | 19 | 0 | 0/0 |

## Error examples (first ones per field; full list in the JSON)

- purchase_order / supplier_name: ('train__purchase_order__20914', 'wrong', "Cooperativa de Quesos 'Las", "Cooperativa de Quesos 'Las Cabras'")

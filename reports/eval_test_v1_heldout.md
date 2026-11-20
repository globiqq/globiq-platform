# Held-out test split (layout families 4-5) — v1, the only truly held-out run

**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually verified real-world truth). Results describe behaviour under controlled damage, not performance on real scans.

Documents: 264 · pages: 286 · fields scored: 15081 (readable values: 9868) · engine: Tesseract 5.3.4 `eng` (fast model), psm 11, acceptance threshold 80.0

## Overall

| Metric | Value |
|---|---|
| Field accuracy (raw text exact) | 83.0% |
| Precision of extracted values | 93.8% |
| Recall | 83.0% |
| F1 | 88.1% |
| **Silent errors** (wrong value reported as extracted) | 537 of 8732 (6.2%) |
| Field-state accuracy | 92.1% |
| Abstention (readable value held back as ambiguous/unreadable) | 6.5% (justified 350, unnecessary 291) |
| Missed readable values | 511 |
| Evidence box IoU ≥ 0.5 (correct values) | 99.9% |
| Page CER / WER (reading order) | 3.4% / 8.2% |
| Table item rows (truth / predicted) | 1243 / 1239 |
| Seconds per page (median / p95), 2 CPU cores | 2.88 / 3.3 |
| Peak memory per worker | 396.6 MB |

## By condition

| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |
|---|---|---|---|---|---|
| blur | 78.1% | 44 / 753 | 87.5% | 3.4% | 11.0% |
| clean | 83.5% | 57 / 815 | 93.2% | 6.4% | 1.9% |
| crop_edge | 81.1% | 53 / 754 | 91.0% | 6.8% | 2.9% |
| low_res | 84.9% | 51 / 822 | 93.7% | 5.6% | 1.2% |
| noise_jpeg | 81.5% | 56 / 796 | 91.8% | 8.5% | 1.6% |
| pdf_text | 88.8% | 27 / 833 | 94.5% | 5.0% | 4.2% |
| rot180 | 83.5% | 57 / 815 | 93.2% | 6.4% | 2.0% |
| rot90 | 83.4% | 57 / 814 | 93.1% | 6.5% | 1.9% |
| shadow_low_contrast | 82.7% | 44 / 795 | 91.8% | 7.7% | 2.1% |
| skew | 84.6% | 39 / 807 | 92.6% | 7.3% | 1.8% |
| stamp | 81.2% | 52 / 728 | 90.7% | 8.1% | 6.7% |

## By document type

| Type | Field acc. | Silent errors | State acc. | Abstention |
|---|---|---|---|---|
| bill_of_lading | 92.7% | 9 / 1981 | 95.2% | 5.2% |
| commercial_invoice | 75.4% | 178 / 1723 | 89.9% | 7.8% |
| packing_list | 94.1% | 0 / 2708 | 95.3% | 3.3% |
| purchase_order | 70.0% | 350 / 2320 | 88.0% | 9.8% |

## By field

| Field | Scored | Field acc. | Precision | Recall | Silent errors | State acc. |
|---|---|---|---|---|---|---|
| amount | 605 | 87.6% | 100.0% | 87.6% | 0 | 88.3% |
| bl_number | 264 | 75.8% | 100.0% | 75.8% | 0 | 93.9% |
| buyer_name | 264 | 99.4% | 100.0% | 99.4% | 0 | 99.6% |
| buyer_tax_id | 264 | — | — | — | 0 | 99.6% |
| carrier | 264 | 98.5% | 100.0% | 98.5% | 0 | 98.9% |
| cbm | 902 | 95.8% | 100.0% | 95.8% | 0 | 94.9% |
| consignee | 264 | 87.9% | 100.0% | 87.9% | 0 | 97.0% |
| container_number | 264 | 80.3% | 100.0% | 80.3% | 0 | 95.1% |
| currency | 264 | 99.2% | 100.0% | 99.2% | 0 | 98.9% |
| destination | 264 | 81.1% | 100.0% | 81.1% | 0 | 89.8% |
| discount | 264 | — | — | — | 0 | 99.6% |
| gross_weight | 902 | 93.9% | 100.0% | 93.9% | 0 | 93.7% |
| hs_code | 528 | 52.4% | 59.7% | 52.4% | 117 | 92.4% |
| iban | 264 | 30.0% | 100.0% | 30.0% | 0 | 89.0% |
| incoterms | 264 | 98.4% | 100.0% | 98.4% | 0 | 98.9% |
| invoice_number | 264 | 79.5% | 100.0% | 79.5% | 0 | 89.8% |
| item_code | 330 | 57.6% | 96.9% | 57.6% | 6 | 59.7% |
| item_description | 1243 | 93.2% | 98.1% | 93.2% | 22 | 94.9% |
| net_weight | 594 | 93.3% | 100.0% | 93.3% | 0 | 95.1% |
| package_count | 902 | 95.9% | 100.0% | 95.9% | 0 | 96.2% |
| package_type | 264 | 96.7% | 100.0% | 96.7% | 0 | 97.0% |
| payment_terms | 264 | 100.0% | 100.0% | 100.0% | 0 | 99.6% |
| po_number | 264 | 75.8% | 93.3% | 75.8% | 9 | 88.3% |
| port_of_discharge | 264 | 98.5% | 100.0% | 98.5% | 0 | 99.6% |
| port_of_loading | 264 | 99.3% | 100.0% | 99.3% | 0 | 99.6% |
| quantity | 1001 | 94.2% | 100.0% | 94.2% | 0 | 94.6% |
| seal_number | 264 | 75.8% | 100.0% | 75.8% | 0 | 93.9% |
| shipped_on_board_date | 264 | 98.5% | 100.0% | 98.5% | 0 | 98.9% |
| supplier_name | 264 | 97.6% | 100.0% | 97.6% | 0 | 98.5% |
| supplier_tax_id | 264 | 81.8% | 100.0% | 81.8% | 0 | 96.6% |
| swift | 264 | — | — | — | 0 | 99.6% |
| total_value | 264 | 73.3% | 98.9% | 73.3% | 1 | 85.6% |
| unit_price | 737 | 32.9% | 34.5% | 32.9% | 378 | 96.1% |
| uom | 1001 | 61.3% | 100.0% | 61.3% | 0 | 63.8% |
| vessel | 264 | 54.5% | 90.0% | 54.5% | 4 | 89.4% |

## Field-state confusion (rows: truth, columns: reported)

| truth \ reported | extracted | ambiguous | unreadable | not_present | not_applicable | not_processed | missing |
|---|---|---|---|---|---|---|---|
| extracted | 8732 | 419 | 305 | 23 | 3 | 56 | 450 |
| not_present | 0 | 0 | 0 | 2035 | 1 | 813 | 0 |
| not_applicable | 0 | 0 | 0 | 0 | 2228 | 16 | 0 |

Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are `unreadable`/`ambiguous`; state accuracy counts those as correct.

## What the engine score meant

| Score band | Values | Value correct |
|---|---|---|
| 0-50 | 174 | 8.1% |
| 50-70 | 138 | 77.5% |
| 70-80 | 101 | 60.4% |
| 80-90 | 500 | 82.0% |
| 90-95 | 1621 | 88.5% |
| 95-100 | 5960 | 94.1% |

## Threshold trade-off (replayed)

| Threshold | Extracted | Silent errors | Silent-error rate | Held back | Recall |
|---|---|---|---|---|---|
| 50 | 8915 | 568 | 6.4% | 527 | 84.6% |
| 60 | 8876 | 563 | 6.3% | 566 | 84.2% |
| 70 | 8797 | 552 | 6.3% | 645 | 83.5% |
| 75 | 8763 | 541 | 6.2% | 679 | 83.3% |
| 80 | 8732 | 537 | 6.2% | 710 | 83.0% |
| 85 | 8642 | 533 | 6.2% | 800 | 82.2% |
| 90 | 8313 | 496 | 6.0% | 1129 | 79.2% |
| 95 | 6759 | 361 | 5.3% | 2683 | 64.8% |

## Seeded special cases (non-correct outcomes only)

- `commercial_invoice_f4_s1_long_table|clean`: uom#0=missed, unit_price#0=wrong_extracted, uom#1=missed, unit_price#1=wrong_extracted, uom#2=missed, unit_price#2=wrong_extracted, uom#3=missed, unit_price#3=wrong_extracted, uom#4=missed, unit_price#4=wrong_extracted, uom#5=missed, unit_price#5=wrong_extracted, uom#6=missed, unit_price#6=wrong_extracted, uom#7=missed, unit_price#7=wrong_extracted, uom#8=missed, unit_price#8=wrong_extracted, uom#9=missed, unit_price#9=wrong_extracted, uom#10=missed, unit_price#10=wrong_extracted, uom#11=missed, unit_price#11=wrong_extracted, uom#12=missed, unit_price#12=wrong_extracted, uom#13=missed, unit_price#13=wrong_extracted, uom#14=missed, unit_price#14=wrong_extracted, uom#15=missed, unit_price#15=wrong_extracted, uom#16=missed, unit_price#16=wrong_extracted, uom#17=missed, unit_price#17=wrong_extracted, uom#18=missed, unit_price#18=wrong_extracted, uom#19=missed, unit_price#19=wrong_extracted, uom#20=missed, unit_price#20=wrong_extracted, uom#21=missed, unit_price#21=wrong_extracted, uom#22=missed, unit_price#22=wrong_extracted, uom#23=missed, unit_price#23=wrong_extracted, uom#24=missed, unit_price#24=wrong_extracted, uom#25=missed, unit_price#25=wrong_extracted, uom#26=missed, unit_price#26=wrong_extracted, uom#27=missed, unit_price#27=wrong_extracted, uom#28=missed, unit_price#28=wrong_extracted, uom#29=missed, unit_price#29=wrong_extracted, uom#30=missed, unit_price#30=wrong_extracted, uom#31=missed, unit_price#31=wrong_extracted, item_description#32=abstain_unnecessary, uom#32=missed, unit_price#32=wrong_extracted, uom#33=missed, unit_price#33=wrong_extracted, uom#34=missed, unit_price#34=wrong_extracted, item_description#35=abstain_unnecessary, uom#35=missed, unit_price#35=wrong_extracted, uom#36=missed, unit_price#36=wrong_extracted, uom#37=missed, unit_price#37=wrong_extracted, gross_weight=abstain_unnecessary, iban=abstain_justified
- `commercial_invoice_f4_s1_long_table|mixed_pdf`: uom#0=missed, unit_price#0=wrong_extracted, uom#1=missed, unit_price#1=wrong_extracted, uom#2=missed, unit_price#2=wrong_extracted, uom#3=missed, unit_price#3=wrong_extracted, uom#4=missed, unit_price#4=wrong_extracted, uom#5=missed, unit_price#5=wrong_extracted, uom#6=missed, unit_price#6=wrong_extracted, uom#7=missed, unit_price#7=wrong_extracted, uom#8=missed, unit_price#8=wrong_extracted, uom#9=missed, unit_price#9=wrong_extracted, quantity#10=abstain_unnecessary, uom#10=missed, unit_price#10=wrong_extracted, uom#11=missed, unit_price#11=wrong_extracted, uom#12=missed, unit_price#12=wrong_extracted, uom#13=missed, unit_price#13=wrong_extracted, uom#14=missed, unit_price#14=wrong_extracted, uom#15=missed, unit_price#15=wrong_extracted, uom#16=missed, unit_price#16=wrong_extracted, uom#17=missed, unit_price#17=wrong_extracted, uom#18=missed, unit_price#18=wrong_extracted, uom#19=missed, unit_price#19=wrong_extracted, uom#20=missed, unit_price#20=wrong_extracted, uom#21=missed, unit_price#21=wrong_extracted, uom#22=missed, unit_price#22=wrong_extracted, uom#23=missed, unit_price#23=wrong_extracted, uom#24=missed, unit_price#24=wrong_extracted, uom#25=missed, unit_price#25=wrong_extracted, uom#26=missed, unit_price#26=wrong_extracted, uom#27=missed, unit_price#27=wrong_extracted, uom#28=missed, unit_price#28=wrong_extracted, uom#29=missed, unit_price#29=wrong_extracted, uom#30=missed, unit_price#30=wrong_extracted, uom#31=missed, unit_price#31=wrong_extracted, item_description#32=abstain_unnecessary, uom#32=missed, unit_price#32=wrong_extracted, uom#33=missed, unit_price#33=wrong_extracted, uom#34=missed, unit_price#34=wrong_extracted, item_description#35=abstain_unnecessary, uom#35=missed, unit_price#35=wrong_extracted, uom#36=missed, unit_price#36=wrong_extracted, uom#37=missed, unit_price#37=wrong_extracted, gross_weight=abstain_unnecessary, iban=abstain_justified
- `commercial_invoice_f4_s1_lookalike_codes|clean`: invoice_number=abstain_justified, po_number=wrong_extracted, uom#0=missed, unit_price#0=wrong_extracted, uom#1=missed, unit_price#1=wrong_extracted, uom#2=missed, unit_price#2=wrong_extracted, uom#3=missed, unit_price#3=wrong_extracted, uom#4=missed, unit_price#4=wrong_extracted
- `packing_list_f4_s1_between_labels|clean`: supplier_name=abstain_unnecessary
- `purchase_order_f4_s1_blank_value|clean`: uom#0=missed, unit_price#0=wrong_extracted, item_description#1=abstain_unnecessary, uom#1=missed, unit_price#1=wrong_extracted, uom#2=missed, unit_price#2=wrong_extracted, uom#3=missed, unit_price#3=wrong_extracted, uom#4=missed, unit_price#4=wrong_extracted, uom#5=missed, unit_price#5=wrong_extracted
- `commercial_invoice_f4_s1_injection_text|clean`: uom#0=missed, unit_price#0=wrong_extracted, uom#1=missed, unit_price#1=wrong_extracted, uom#2=missed, unit_price#2=wrong_extracted, amount#2=abstain_unnecessary, uom#3=missed, unit_price#3=wrong_extracted, uom#4=missed, unit_price#4=wrong_extracted
- `commercial_invoice_f5_s1_long_table|clean`: consignee=state_mismatch, invoice_number=abstain_justified, po_number=state_mismatch, payment_terms=state_mismatch, supplier_tax_id=state_mismatch, quantity#1=abstain_justified, uom#3=missed, quantity#6=abstain_justified, amount#6=abstain_unnecessary, uom#8=missed, quantity#9=abstain_justified, amount#9=abstain_justified, amount#10=abstain_justified, unit_price#11=abstain_justified, unit_price#12=wrong_extracted, unit_price#13=wrong_extracted, unit_price#14=wrong_extracted, unit_price#15=wrong_extracted, unit_price#16=wrong_extracted, unit_price#17=abstain_justified, unit_price#18=wrong_extracted, unit_price#19=wrong_extracted, unit_price#20=wrong_extracted, quantity#21=abstain_unnecessary, unit_price#21=wrong_extracted, unit_price#22=wrong_extracted, unit_price#23=wrong_extracted, amount#23=abstain_justified, unit_price#24=abstain_justified, unit_price#25=abstain_justified, unit_price#26=abstain_justified, unit_price#27=wrong_extracted, quantity#28=abstain_justified, unit_price#28=wrong_extracted, unit_price#29=wrong_extracted, unit_price#30=wrong_extracted, unit_price#32=wrong_extracted, amount#32=abstain_justified, unit_price#33=wrong_extracted, unit_price#34=wrong_extracted, unit_price#35=wrong_extracted, unit_price#36=wrong_extracted, amount#36=abstain_justified, item_description#37=abstain_unnecessary, unit_price#37=wrong_extracted, hs_code=state_mismatch, net_weight=state_mismatch, gross_weight=abstain_justified, iban=state_mismatch, swift=state_mismatch, buyer_tax_id=state_mismatch, discount=state_mismatch, package_count=state_mismatch, package_type=state_mismatch, bl_number=state_mismatch, container_number=state_mismatch, seal_number=state_mismatch, port_of_loading=state_mismatch, port_of_discharge=state_mismatch
- `commercial_invoice_f5_s1_long_table|mixed_pdf`: quantity#9=abstain_unnecessary, amount#10=abstain_unnecessary, quantity#12=abstain_unnecessary, unit_price#12=abstain_unnecessary, unit_price#13=abstain_unnecessary, unit_price#14=abstain_unnecessary, unit_price#15=abstain_unnecessary, unit_price#16=abstain_unnecessary, unit_price#17=abstain_unnecessary, unit_price#18=abstain_unnecessary, unit_price#19=wrong_extracted, unit_price#20=wrong_extracted, quantity#21=abstain_unnecessary, unit_price#21=wrong_extracted, unit_price#22=wrong_extracted, unit_price#23=wrong_extracted, amount#23=abstain_justified, unit_price#24=abstain_justified, unit_price#25=abstain_justified, unit_price#26=abstain_justified, unit_price#27=wrong_extracted, quantity#28=abstain_justified, unit_price#28=wrong_extracted, unit_price#29=wrong_extracted, unit_price#30=wrong_extracted, unit_price#32=wrong_extracted, amount#32=abstain_justified, unit_price#33=wrong_extracted, unit_price#34=wrong_extracted, unit_price#35=wrong_extracted, unit_price#36=wrong_extracted, amount#36=abstain_justified, item_description#37=abstain_unnecessary, unit_price#37=wrong_extracted, gross_weight=abstain_justified
- `commercial_invoice_f5_s1_lookalike_codes|clean`: invoice_number=abstain_justified, po_number=wrong_extracted, uom#0=missed, amount#0=abstain_justified, item_description#1=wrong_extracted, amount#2=abstain_unnecessary, amount#3=abstain_justified
- `packing_list_f5_s1_between_labels|clean`: all correct
- `purchase_order_f5_s1_blank_value|clean`: item_code#0=abstain_unnecessary, hs_code#0=wrong_extracted, item_code#1=abstain_justified, hs_code#1=wrong_extracted, item_code#2=abstain_justified, hs_code#2=wrong_extracted, amount#2=abstain_justified, item_code#3=abstain_justified, hs_code#3=wrong_extracted, item_code#4=abstain_justified, hs_code#4=wrong_extracted, hs_code#5=wrong_extracted, total_value=missed
- `commercial_invoice_f5_s1_injection_text|clean`: invoice_number=abstain_justified, unit_price#0=wrong_extracted, amount#0=abstain_justified, unit_price#1=wrong_extracted, unit_price#2=wrong_extracted, unit_price#3=wrong_extracted, unit_price#4=wrong_extracted, total_value=abstain_justified

# Test split (layout families 4-5) — re-run after fixes informed by it (NOT independent)

**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually verified real-world truth). Results describe behaviour under controlled damage, not performance on real scans.

Documents: 264 · pages: 286 · fields scored: 15081 (readable values: 9868) · engine: Tesseract 5.3.4 `eng` (fast model), psm 11, acceptance threshold 80.0

## Overall

| Metric | Value |
|---|---|
| Field accuracy (raw text exact) | 89.3% |
| Precision of extracted values | 99.7% |
| Recall | 89.3% |
| F1 | 94.2% |
| **Silent errors** (wrong value reported as extracted) | 26 of 8839 (0.3%) |
| Field-state accuracy | 92.8% |
| Abstention (readable value held back as ambiguous/unreadable) | 8.7% (justified 560, unnecessary 301) |
| Missed readable values | 190 |
| Evidence box IoU ≥ 0.5 (correct values) | 99.9% |
| Page CER / WER (reading order) | 3.4% / 8.2% |
| Table item rows (truth / predicted) | 1243 / 1239 |
| Seconds per page (median / p95), 2 CPU cores | 2.84 / 3.26 |
| Peak memory per worker | 373.0 MB |

## By condition

| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |
|---|---|---|---|---|---|
| blur | 84.0% | 7 / 770 | 88.3% | 4.9% | 11.0% |
| clean | 89.8% | 1 / 816 | 93.3% | 9.6% | 1.9% |
| crop_edge | 87.7% | 2 / 760 | 91.4% | 9.6% | 2.9% |
| low_res | 90.9% | 2 / 827 | 94.1% | 8.4% | 1.2% |
| noise_jpeg | 87.7% | 3 / 799 | 92.0% | 11.5% | 1.6% |
| pdf_text | 95.4% | 0 / 866 | 96.9% | 4.6% | 4.2% |
| rot180 | 89.8% | 1 / 816 | 93.3% | 9.6% | 2.0% |
| rot90 | 89.6% | 1 / 815 | 93.2% | 9.7% | 1.9% |
| shadow_low_contrast | 88.9% | 4 / 811 | 92.9% | 9.2% | 2.1% |
| skew | 90.8% | 3 / 827 | 94.1% | 8.4% | 1.8% |
| stamp | 87.7% | 2 / 732 | 91.2% | 10.8% | 6.7% |

## By document type

| Type | Field acc. | Silent errors | State acc. | Abstention |
|---|---|---|---|---|
| bill_of_lading | 93.0% | 4 / 1982 | 95.3% | 5.1% |
| commercial_invoice | 88.4% | 10 / 1821 | 92.8% | 9.4% |
| packing_list | 94.1% | 0 / 2708 | 95.3% | 3.3% |
| purchase_order | 82.3% | 12 / 2328 | 88.1% | 16.5% |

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
| hs_code | 528 | 52.4% | 100.0% | 52.4% | 0 | 70.3% |
| iban | 264 | 30.0% | 100.0% | 30.0% | 0 | 89.0% |
| incoterms | 264 | 98.4% | 100.0% | 98.4% | 0 | 98.9% |
| invoice_number | 264 | 79.5% | 100.0% | 79.5% | 0 | 89.8% |
| item_code | 330 | 57.6% | 96.9% | 57.6% | 6 | 59.7% |
| item_description | 1243 | 93.9% | 100.0% | 93.9% | 0 | 93.9% |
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
| total_value | 264 | 85.8% | 99.0% | 85.8% | 1 | 92.8% |
| unit_price | 737 | 82.0% | 100.0% | 82.0% | 0 | 85.1% |
| uom | 1001 | 93.0% | 100.0% | 93.0% | 0 | 93.5% |
| vessel | 264 | 54.5% | 90.0% | 54.5% | 4 | 89.4% |

## Field-state confusion (rows: truth, columns: reported)

| truth \ reported | extracted | ambiguous | unreadable | not_present | not_applicable | not_processed | missing |
|---|---|---|---|---|---|---|---|
| extracted | 8833 | 641 | 307 | 0 | 3 | 45 | 159 |
| not_present | 0 | 0 | 0 | 2035 | 1 | 813 | 0 |
| not_applicable | 0 | 0 | 0 | 0 | 2228 | 16 | 0 |

Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are `unreadable`/`ambiguous`; state accuracy counts those as correct.

## What the engine score meant

| Score band | Values | Value correct |
|---|---|---|
| 0-50 | 185 | 7.6% |
| 50-70 | 144 | 77.8% |
| 70-80 | 111 | 62.2% |
| 80-90 | 504 | 85.5% |
| 90-95 | 1641 | 93.4% |
| 95-100 | 6200 | 97.5% |

## Threshold trade-off (replayed)

| Threshold | Extracted | Silent errors | Silent-error rate | Held back | Recall |
|---|---|---|---|---|---|
| 50 | 9023 | 46 | 0.5% | 740 | 91.0% |
| 60 | 8978 | 41 | 0.5% | 785 | 90.6% |
| 70 | 8900 | 31 | 0.4% | 863 | 89.9% |
| 75 | 8868 | 23 | 0.3% | 895 | 89.6% |
| 80 | 8833 | 20 | 0.2% | 930 | 89.3% |
| 85 | 8746 | 19 | 0.2% | 1017 | 88.4% |
| 90 | 8426 | 12 | 0.1% | 1337 | 85.3% |
| 95 | 6897 | 1 | 0.0% | 2866 | 69.9% |

## Seeded special cases (non-correct outcomes only)

- `commercial_invoice_f4_s1_long_table|clean`: item_description#32=abstain_unnecessary, item_description#35=abstain_unnecessary, gross_weight=abstain_unnecessary, iban=abstain_justified
- `commercial_invoice_f4_s1_long_table|mixed_pdf`: quantity#10=abstain_unnecessary, item_description#32=abstain_unnecessary, item_description#35=abstain_unnecessary, gross_weight=abstain_unnecessary, iban=abstain_justified
- `commercial_invoice_f4_s1_lookalike_codes|clean`: invoice_number=abstain_justified, po_number=wrong_extracted
- `packing_list_f4_s1_between_labels|clean`: supplier_name=abstain_unnecessary
- `purchase_order_f4_s1_blank_value|clean`: item_description#1=abstain_unnecessary
- `commercial_invoice_f4_s1_injection_text|clean`: amount#2=abstain_unnecessary
- `commercial_invoice_f5_s1_long_table|clean`: consignee=state_mismatch, invoice_number=abstain_justified, po_number=state_mismatch, payment_terms=state_mismatch, supplier_tax_id=state_mismatch, quantity#1=abstain_justified, uom#3=missed, quantity#6=abstain_justified, amount#6=abstain_unnecessary, uom#8=missed, quantity#9=abstain_justified, amount#9=abstain_justified, amount#10=abstain_justified, unit_price#11=abstain_justified, unit_price#12=abstain_justified, unit_price#13=abstain_justified, unit_price#14=abstain_justified, unit_price#15=abstain_justified, unit_price#16=abstain_justified, unit_price#17=abstain_justified, unit_price#18=abstain_justified, unit_price#19=abstain_justified, unit_price#20=abstain_justified, quantity#21=abstain_unnecessary, unit_price#21=abstain_justified, unit_price#22=abstain_justified, unit_price#23=abstain_justified, amount#23=abstain_justified, unit_price#24=abstain_justified, unit_price#25=abstain_justified, unit_price#26=abstain_justified, unit_price#27=abstain_justified, quantity#28=abstain_justified, unit_price#28=abstain_justified, unit_price#29=abstain_justified, unit_price#30=abstain_justified, unit_price#32=abstain_justified, amount#32=abstain_justified, unit_price#33=abstain_justified, unit_price#34=abstain_justified, unit_price#35=abstain_justified, unit_price#36=abstain_justified, amount#36=abstain_justified, item_description#37=abstain_unnecessary, unit_price#37=abstain_justified, hs_code=state_mismatch, net_weight=state_mismatch, gross_weight=abstain_justified, iban=state_mismatch, swift=state_mismatch, buyer_tax_id=state_mismatch, discount=state_mismatch, package_count=state_mismatch, package_type=state_mismatch, bl_number=state_mismatch, container_number=state_mismatch, seal_number=state_mismatch, port_of_loading=state_mismatch, port_of_discharge=state_mismatch
- `commercial_invoice_f5_s1_long_table|mixed_pdf`: quantity#9=abstain_unnecessary, amount#10=abstain_unnecessary, quantity#12=abstain_unnecessary, unit_price#12=abstain_unnecessary, unit_price#13=abstain_unnecessary, unit_price#14=abstain_unnecessary, unit_price#15=abstain_unnecessary, unit_price#16=abstain_unnecessary, unit_price#17=abstain_unnecessary, unit_price#18=abstain_unnecessary, unit_price#19=abstain_justified, unit_price#20=abstain_justified, quantity#21=abstain_unnecessary, unit_price#21=abstain_justified, unit_price#22=abstain_justified, unit_price#23=abstain_justified, amount#23=abstain_justified, unit_price#24=abstain_justified, unit_price#25=abstain_justified, unit_price#26=abstain_justified, unit_price#27=abstain_justified, quantity#28=abstain_justified, unit_price#28=abstain_justified, unit_price#29=abstain_justified, unit_price#30=abstain_justified, unit_price#32=abstain_justified, amount#32=abstain_justified, unit_price#33=abstain_justified, unit_price#34=abstain_justified, unit_price#35=abstain_justified, unit_price#36=abstain_justified, amount#36=abstain_justified, item_description#37=abstain_unnecessary, unit_price#37=abstain_justified, gross_weight=abstain_justified
- `commercial_invoice_f5_s1_lookalike_codes|clean`: invoice_number=abstain_justified, po_number=wrong_extracted, uom#0=missed, amount#0=abstain_justified, item_description#1=abstain_unnecessary, amount#2=abstain_unnecessary, amount#3=abstain_justified
- `packing_list_f5_s1_between_labels|clean`: all correct
- `purchase_order_f5_s1_blank_value|clean`: item_code#0=abstain_unnecessary, hs_code#0=abstain_justified, item_code#1=abstain_justified, hs_code#1=abstain_justified, item_code#2=abstain_justified, hs_code#2=abstain_justified, amount#2=abstain_justified, item_code#3=abstain_justified, hs_code#3=abstain_justified, item_code#4=abstain_justified, hs_code#4=abstain_justified, hs_code#5=abstain_justified, total_value=abstain_justified
- `commercial_invoice_f5_s1_injection_text|clean`: invoice_number=abstain_justified, unit_price#0=abstain_justified, amount#0=abstain_justified, unit_price#1=abstain_justified, unit_price#2=abstain_justified, unit_price#3=abstain_justified, unit_price#4=abstain_justified, total_value=abstain_justified

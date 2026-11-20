# Development split (families 1-3) — v1, before tuning

**Data:** synthetic documents generated for this evaluation (truth exact by construction, not manually verified real-world truth). Results describe behaviour under controlled damage, not performance on real scans.

Documents: 396 · pages: 429 · fields scored: 22022 (readable values: 14250) · engine: Tesseract 5.3.4 `eng` (fast model), psm 11, acceptance threshold 80.0

## Overall

| Metric | Value |
|---|---|
| Field accuracy (raw text exact) | 95.3% |
| Precision of extracted values | 99.4% |
| Recall | 95.3% |
| F1 | 97.3% |
| **Silent errors** (wrong value reported as extracted) | 85 of 13667 (0.6%) |
| Field-state accuracy | 96.5% |
| Abstention (readable value held back as ambiguous/unreadable) | 3.6% (justified 92, unnecessary 424) |
| Missed readable values | 211 |
| Evidence box IoU ≥ 0.5 (correct values) | 99.7% |
| Page CER / WER (reading order) | 3.0% / 3.5% |
| Table item rows (truth / predicted) | 1793 / 1800 |
| Seconds per page (median / p95), 2 CPU cores | 2.96 / 4.66 |
| Peak memory per worker | 378.7 MB |

## By condition

| Condition | Field acc. | Silent errors | State acc. | Abstention | CER |
|---|---|---|---|---|---|
| blur | 94.8% | 17 / 1262 | 97.5% | 1.8% | 1.5% |
| clean | 97.1% | 1 / 1276 | 98.2% | 2.4% | 2.3% |
| crop_edge | 97.0% | 2 / 1197 | 94.3% | 2.4% | 3.6% |
| low_res | 94.3% | 44 / 1282 | 96.3% | 2.1% | 2.5% |
| noise_jpeg | 95.7% | 1 / 1258 | 97.2% | 3.4% | 2.1% |
| pdf_text | 84.8% | 0 / 1114 | 90.1% | 15.2% | 4.6% |
| rot180 | 97.2% | 1 / 1277 | 98.2% | 2.3% | 2.2% |
| rot90 | 97.1% | 2 / 1277 | 98.2% | 2.3% | 2.3% |
| shadow_low_contrast | 96.1% | 3 / 1265 | 97.6% | 3.2% | 2.6% |
| skew | 96.7% | 1 / 1271 | 97.9% | 2.7% | 2.3% |
| stamp | 97.2% | 13 / 1188 | 96.4% | 2.0% | 6.6% |

## By document type

| Type | Field acc. | Silent errors | State acc. | Abstention |
|---|---|---|---|---|
| bill_of_lading | 93.8% | 58 / 2904 | 95.9% | 3.9% |
| commercial_invoice | 94.2% | 23 / 3415 | 96.5% | 4.5% |
| packing_list | 96.5% | 2 / 3588 | 97.0% | 3.3% |
| purchase_order | 96.1% | 2 / 3760 | 96.6% | 2.9% |

## By field

| Field | Scored | Field acc. | Precision | Recall | Silent errors | State acc. |
|---|---|---|---|---|---|---|
| amount | 968 | 98.5% | 99.4% | 98.5% | 6 | 95.0% |
| bl_number | 396 | 90.9% | 100.0% | 90.9% | 0 | 97.7% |
| buyer_name | 396 | 97.0% | 100.0% | 97.0% | 0 | 98.0% |
| buyer_tax_id | 396 | — | — | — | 0 | 100.0% |
| carrier | 396 | 97.0% | 100.0% | 97.0% | 0 | 99.2% |
| cbm | 1221 | 96.7% | 99.7% | 96.7% | 3 | 94.3% |
| consignee | 396 | 97.0% | 100.0% | 97.0% | 0 | 99.2% |
| container_number | 396 | 92.9% | 100.0% | 92.9% | 0 | 98.2% |
| currency | 396 | 97.0% | 100.0% | 97.0% | 0 | 98.5% |
| destination | 396 | 96.1% | 100.0% | 96.1% | 0 | 97.7% |
| discount | 396 | — | — | — | 0 | 100.0% |
| gross_weight | 1221 | 96.6% | 100.0% | 96.6% | 0 | 95.8% |
| hs_code | 737 | 99.6% | 100.0% | 99.6% | 0 | 99.7% |
| iban | 396 | 47.5% | 100.0% | 47.5% | 0 | 94.4% |
| incoterms | 396 | 96.6% | 100.0% | 96.6% | 0 | 97.7% |
| invoice_number | 396 | 97.1% | 100.0% | 97.1% | 0 | 98.5% |
| item_code | 440 | 98.9% | 100.0% | 98.9% | 0 | 98.9% |
| item_description | 1793 | 90.3% | 100.0% | 90.3% | 0 | 90.2% |
| net_weight | 803 | 98.7% | 99.8% | 98.7% | 1 | 98.9% |
| package_count | 1221 | 94.5% | 99.8% | 94.5% | 2 | 95.2% |
| package_type | 396 | 93.5% | 98.9% | 93.5% | 2 | 95.7% |
| payment_terms | 396 | 97.4% | 100.0% | 97.4% | 0 | 99.0% |
| po_number | 396 | 96.9% | 100.0% | 96.9% | 0 | 97.7% |
| port_of_discharge | 396 | 96.9% | 99.0% | 96.9% | 1 | 99.0% |
| port_of_loading | 396 | 96.3% | 100.0% | 96.3% | 0 | 97.7% |
| quantity | 1474 | 96.9% | 100.0% | 96.9% | 0 | 97.1% |
| seal_number | 396 | 70.7% | 94.6% | 70.7% | 4 | 93.7% |
| shipped_on_board_date | 396 | 97.0% | 100.0% | 97.0% | 0 | 99.2% |
| supplier_name | 396 | 96.8% | 100.0% | 96.8% | 0 | 98.0% |
| supplier_tax_id | 396 | 98.2% | 100.0% | 98.2% | 0 | 99.8% |
| swift | 396 | 94.1% | 100.0% | 94.1% | 0 | 99.2% |
| total_value | 396 | 93.3% | 100.0% | 93.3% | 0 | 94.7% |
| unit_price | 1166 | 96.3% | 100.0% | 96.3% | 0 | 96.9% |
| uom | 1474 | 93.2% | 98.7% | 93.2% | 17 | 94.8% |
| vessel | 396 | 96.0% | 100.0% | 96.0% | 0 | 99.0% |

## Field-state confusion (rows: truth, columns: reported)

| truth \ reported | extracted | ambiguous | unreadable | not_present | not_applicable | not_processed | missing |
|---|---|---|---|---|---|---|---|
| extracted | 13618 | 427 | 151 | 0 | 0 | 36 | 211 |
| not_present | 0 | 0 | 0 | 3001 | 0 | 1212 | 0 |
| not_applicable | 0 | 0 | 0 | 0 | 3366 | 0 | 0 |

Truth `extracted` includes values deliberately damaged (stamp, crop) whose acceptable states are `unreadable`/`ambiguous`; state accuracy counts those as correct.

## What the engine score meant

| Score band | Values | Value correct |
|---|---|---|
| 0-50 | 62 | 32.3% |
| 50-70 | 86 | 82.6% |
| 70-80 | 132 | 85.6% |
| 80-90 | 405 | 98.5% |
| 90-95 | 2485 | 98.8% |
| 95-100 | 9637 | 99.9% |

## Threshold trade-off (replayed)

| Threshold | Extracted | Silent errors | Silent-error rate | Held back | Recall |
|---|---|---|---|---|---|
| 50 | 13806 | 47 | 0.3% | 379 | 96.5% |
| 60 | 13795 | 46 | 0.3% | 390 | 96.5% |
| 70 | 13734 | 42 | 0.3% | 451 | 96.1% |
| 75 | 13676 | 39 | 0.3% | 509 | 95.7% |
| 80 | 13618 | 36 | 0.3% | 567 | 95.3% |
| 85 | 13504 | 33 | 0.2% | 681 | 94.5% |
| 90 | 13214 | 30 | 0.2% | 971 | 92.5% |
| 95 | 10751 | 14 | 0.1% | 3434 | 75.3% |

## Seeded special cases (non-correct outcomes only)

- `commercial_invoice_f1_s1_long_table|clean`: item_description#2=abstain_unnecessary, uom#3=missed, quantity#5=abstain_unnecessary, item_description#9=abstain_unnecessary, quantity#12=abstain_justified, unit_price#16=abstain_justified, amount#17=abstain_justified, amount#20=abstain_justified, uom#22=missed, uom#28=missed, item_description#29=abstain_unnecessary, quantity#30=abstain_justified, quantity#34=abstain_justified, quantity#36=abstain_unnecessary, iban=abstain_unnecessary
- `commercial_invoice_f1_s1_long_table|mixed_pdf`: quantity#8=abstain_unnecessary, uom#16=abstain_unnecessary, uom#28=missed, item_description#29=abstain_unnecessary, quantity#30=abstain_justified, quantity#34=abstain_justified, quantity#36=abstain_unnecessary, iban=abstain_unnecessary
- `commercial_invoice_f1_s1_lookalike_codes|clean`: invoice_number=abstain_unnecessary, item_description#0=abstain_unnecessary
- `packing_list_f1_s1_between_labels|clean`: uom#0=missed
- `purchase_order_f1_s1_blank_value|clean`: all correct
- `commercial_invoice_f1_s1_injection_text|clean`: all correct
- `commercial_invoice_f2_s1_long_table|clean`: quantity#12=abstain_unnecessary, uom#13=abstain_unnecessary, uom#15=abstain_justified, uom#20=missed, uom#24=abstain_justified, quantity#31=abstain_justified, uom#31=abstain_unnecessary
- `commercial_invoice_f2_s1_long_table|mixed_pdf`: supplier_tax_id=abstain_unnecessary, amount#1=abstain_unnecessary, amount#4=abstain_unnecessary, unit_price#5=abstain_unnecessary, amount#5=abstain_unnecessary, quantity#7=abstain_unnecessary, amount#8=abstain_unnecessary, amount#11=abstain_unnecessary, quantity#12=abstain_unnecessary, uom#13=abstain_unnecessary, uom#15=abstain_justified, uom#20=missed, uom#24=abstain_justified, quantity#31=abstain_justified, uom#31=abstain_unnecessary
- `commercial_invoice_f2_s1_lookalike_codes|clean`: swift=abstain_unnecessary
- `packing_list_f2_s1_between_labels|clean`: net_weight#0=abstain_justified
- `purchase_order_f2_s1_blank_value|clean`: uom#1=abstain_unnecessary, uom#2=abstain_unnecessary, quantity#3=abstain_justified
- `commercial_invoice_f2_s1_injection_text|clean`: all correct
- `commercial_invoice_f3_s1_long_table|clean`: unit_price#3=abstain_unnecessary, item_description#7=abstain_unnecessary, uom#9=missed, quantity#10=abstain_unnecessary, item_description#15=abstain_unnecessary, unit_price#28=abstain_justified, item_description#33=abstain_unnecessary, quantity#34=abstain_unnecessary, item_description#35=abstain_unnecessary
- `commercial_invoice_f3_s1_long_table|mixed_pdf`: supplier_name=abstain_unnecessary, buyer_name=abstain_unnecessary, invoice_number=abstain_unnecessary, po_number=abstain_unnecessary, incoterms=abstain_unnecessary, currency=abstain_unnecessary, payment_terms=abstain_unnecessary, quantity#8=abstain_unnecessary, quantity#10=abstain_unnecessary, quantity#17=abstain_unnecessary, amount#25=abstain_unnecessary, unit_price#28=abstain_justified, item_description#33=abstain_unnecessary, quantity#34=abstain_unnecessary, item_description#35=abstain_unnecessary
- `commercial_invoice_f3_s1_lookalike_codes|clean`: invoice_number=abstain_unnecessary, item_description#1=abstain_unnecessary, item_description#2=abstain_justified
- `packing_list_f3_s1_between_labels|clean`: item_description#0=abstain_unnecessary, item_description#2=abstain_justified, package_count#2=missed, package_count#3=missed
- `purchase_order_f3_s1_blank_value|clean`: all correct
- `commercial_invoice_f3_s1_injection_text|clean`: all correct

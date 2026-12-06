# Real-document evaluation — run `synthetic-responses` (heldout)

> **SYNTHETIC DATASET: generated documents in the real-document format, used only to check the evaluation tooling. These numbers are not real-world evidence.**

Results on the documents listed in this dataset only. They describe this dataset, not documents unlike it.

## Run record

|  |  |
|---|---|
| run_id | synthetic-responses |
| split | heldout |
| dataset_source | synthetic |
| git_commit | `84d9c4099d86e2f0d1dfb745644580a910dd636c` |
| language_hint_sent | False |
| git_dirty | False |
| dataset_name | SYNTHETIC-ocr_holdout3-holdout |
| dataset_version | 0.1 |
| manifest_sha256 | `821981ee7fb7bebb58e0ad31b0061d00e3440a05bd7a249fe583772267f3bafb` |
| ground_truth_sha256 | `6c8a1cf5e5290ede584daf35b5837ad10bc3dfda8a3b5d0ef965e41e59e3035f` |
| evaluated_at | 2026-11-28T12:56:46+00:00 |
| bootstrap_seed | 20261128 |
| bootstrap_resamples | 1000 |
| tesseract | 5.3.4 |
| python | 3.13.18 |
| platform | Linux-6.18.44-fc-v880-x86_64-with-glibc2.39 |
| predictions_reused_from | import-synthetic |

Configuration: `{"accept_word_conf": 80.0, "text_shape_checks": true, "line_gap_split": 1.2, "sharpen_blurry": true, "fill_from_other_passes": true, "fill_min_confident_chars": 3, "fill_require_agreement": false, "sharpen_gate": false}`

## Data

|  |  |
|---|---|
| documents scored | 396 |
| documents skipped | 0 |
| visible critical values | 7095 |
| ambiguous values (not scored) | 0 |
| unreadable values | 394 |
| fields not present | 4147 |

## Text metrics

|  |  |
|---|---|
| pages with line annotations | 428 |
| CER | 1.14% (2,886/253,675) [1.1–1.2%] |
| WER (normalized) | 4.68% (1,983/42,354) [4.5–4.9%] |
| exact lines | 94.89% (17,847/18,808) [94.6–95.2%] |
| box precision | 95.87% (18,126/18,906) [95.6–96.2%] |
| box recall | 88.39% (18,126/20,508) [87.9–88.8%] |
| box F1 | 0.9198 |
| reading order | 99.97% (18,378/18,383) [99.9–100.0%] |

## Critical fields

|  |  |
|---|---|
| critical exact | 90.97% (6,454/7,095) [90.3–91.6%] — document bootstrap [89.0–92.7%] |
| missing (no OCR line over the value) | 100 |
| warning recall (wrong values not accepted) | 99.76% (421/422) [98.7–100.0%] |
| warning precision (wrong among values sent to review) | 25.76% (421/1,634) [23.7–27.9%] |
| **silent critical errors** (wrong value accepted) | **1** |
| correct values sent to review | 1213 |
| accuracy of accepted values | 99.98% (5,360/5,361) [99.9–100.0%] |
| unreadable values where OCR returned text / accepted | 202 / 17 |

## Per field

|  | visible values | exact | missing | wrong & accepted | wrong & caught | correct sent to review | warning recall |
|---|---|---|---|---|---|---|---|
| amount | 824 | 89.81% (740/824) [87.5–91.7%] | 3 | 0 | 77 | 143 | 100.00% (77/77) [95.2–100.0%] |
| bl_number | 99 | 92.93% (92/99) [86.1–96.5%] | 1 | 0 | 6 | 12 | 100.00% (6/6) [61.0–100.0%] |
| buyer_name | 253 | 98.42% (249/253) [96.0–99.4%] | 0 | 0 | 0 | 0 | n/a |
| carrier | 99 | 100.00% (99/99) [96.3–100.0%] | 0 | 0 | 0 | 0 | n/a |
| cbm | 1,038 | 92.77% (963/1,038) [91.0–94.2%] | 24 | 0 | 51 | 156 | 100.00% (51/51) [93.0–100.0%] |
| consignee | 99 | 98.99% (98/99) [94.5–99.8%] | 0 | 0 | 0 | 0 | n/a |
| container_number | 99 | 83.84% (83/99) [75.3–89.8%] | 2 | 0 | 12 | 14 | 100.00% (12/12) [75.8–100.0%] |
| currency | 198 | 96.46% (191/198) [92.9–98.3%] | 5 | 0 | 2 | 29 | 100.00% (2/2) [34.2–100.0%] |
| destination | 142 | 98.59% (140/142) [95.0–99.6%] | 0 | 0 | 0 | 0 | n/a |
| gross_weight | 1,145 | 93.10% (1,066/1,145) [91.5–94.4%] | 8 | 0 | 48 | 221 | 100.00% (48/48) [92.6–100.0%] |
| hs_code | 425 | 84.00% (357/425) [80.2–87.2%] | 4 | 0 | 9 | 72 | 100.00% (9/9) [70.1–100.0%] |
| iban | 66 | 80.30% (53/66) [69.2–88.1%] | 0 | 0 | 4 | 17 | 100.00% (4/4) [51.0–100.0%] |
| incoterms | 275 | 98.18% (270/275) [95.8–99.2%] | 0 | 0 | 0 | 0 | n/a |
| invoice_number | 230 | 93.48% (215/230) [89.5–96.0%] | 0 | 0 | 15 | 32 | 100.00% (15/15) [79.6–100.0%] |
| item_code | 417 | 87.53% (365/417) [84.0–90.4%] | 0 | 0 | 52 | 82 | 100.00% (52/52) [93.1–100.0%] |
| item_description | 1,806 | 92.75% (1,675/1,806) [91.5–93.8%] | 0 | 0 | 0 | 0 | n/a |
| net_weight | 592 | 92.91% (550/592) [90.5–94.7%] | 0 | 1 | 24 | 111 | 96.00% (24/25) [80.5–99.3%] |
| package_count | 1,112 | 96.04% (1,068/1,112) [94.7–97.0%] | 19 | 0 | 20 | 187 | 100.00% (20/20) [83.9–100.0%] |
| package_type | 195 | 100.00% (195/195) [98.1–100.0%] | 0 | 0 | 0 | 0 | n/a |
| payment_terms | 129 | 98.45% (127/129) [94.5–99.6%] | 0 | 0 | 0 | 0 | n/a |
| po_number | 351 | 97.15% (341/351) [94.8–98.5%] | 0 | 0 | 10 | 57 | 100.00% (10/10) [72.2–100.0%] |
| port_of_discharge | 99 | 96.97% (96/99) [91.5–99.0%] | 0 | 0 | 0 | 0 | n/a |
| port_of_loading | 240 | 99.58% (239/240) [97.7–99.9%] | 0 | 0 | 0 | 0 | n/a |
| quantity | 1,327 | 93.44% (1,240/1,327) [92.0–94.7%] | 47 | 0 | 31 | 232 | 100.00% (31/31) [89.0–100.0%] |
| seal_number | 99 | 98.99% (98/99) [94.5–99.8%] | 1 | 0 | 0 | 17 | n/a |
| shipped_on_board_date | 99 | 98.99% (98/99) [94.5–99.8%] | 0 | 0 | 1 | 17 | 100.00% (1/1) [20.6–100.0%] |
| supplier_name | 264 | 98.48% (260/264) [96.2–99.4%] | 0 | 0 | 0 | 0 | n/a |
| supplier_tax_id | 77 | 97.40% (75/77) [91.0–99.3%] | 0 | 0 | 2 | 12 | 100.00% (2/2) [34.2–100.0%] |
| swift | 66 | 100.00% (66/66) [94.5–100.0%] | 0 | 0 | 0 | 12 | n/a |
| total_value | 198 | 86.87% (172/198) [81.5–90.9%] | 0 | 0 | 26 | 36 | 100.00% (26/26) [87.1–100.0%] |
| unit_price | 854 | 85.01% (726/854) [82.5–87.2%] | 7 | 0 | 121 | 133 | 100.00% (121/121) [96.9–100.0%] |
| uom | 1,322 | 91.23% (1,206/1,322) [89.6–92.6%] | 79 | 0 | 0 | 0 | n/a |
| vessel | 96 | 76.04% (73/96) [66.6–83.5%] | 0 | 0 | 0 | 0 | n/a |

## By document type

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| bill_of_lading | 1363 | 93.10% (1,269/1,363) [91.6–94.3%] | 0 | 100.00% (67/67) [94.6–100.0%] | 0.87% (646/74,637) [0.8–0.9%] | 0.9769 |
| commercial_invoice | 1847 | 87.98% (1,625/1,847) [86.4–89.4%] | 0 | 100.00% (198/198) [98.1–100.0%] | 0.95% (572/59,944) [0.9–1.0%] | 0.9132 |
| packing_list | 2060 | 92.18% (1,899/2,060) [91.0–93.3%] | 1 | 98.88% (88/89) [93.9–99.8%] | 1.16% (682/58,605) [1.1–1.2%] | 0.9004 |
| purchase_order | 1825 | 91.01% (1,661/1,825) [89.6–92.2%] | 0 | 100.00% (68/68) [94.7–100.0%] | 1.63% (986/60,489) [1.5–1.7%] | 0.8859 |

## By image quality

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| blurry | 671 | 66.17% (444/671) [62.5–69.7%] | 0 | 100.00% (132/132) [97.2–100.0%] | 6.27% (1,469/23,413) [6.0–6.6%] | 0.7732 |
| clean_scan | 671 | 94.34% (633/671) [92.3–95.9%] | 0 | 100.00% (29/29) [88.3–100.0%] | 0.38% (88/23,413) [0.3–0.5%] | 0.9385 |
| cropped | 524 | 94.47% (495/524) [92.2–96.1%] | 0 | 100.00% (21/21) [84.5–100.0%] | 0.56% (121/21,775) [0.5–0.7%] | 0.94 |
| low_contrast | 671 | 93.74% (629/671) [91.6–95.3%] | 0 | 100.00% (34/34) [89.8–100.0%] | 0.44% (103/23,413) [0.4–0.5%] | 0.9382 |
| low_res_scan | 671 | 94.34% (633/671) [92.3–95.9%] | 0 | 100.00% (27/27) [87.5–100.0%] | 0.62% (146/23,413) [0.5–0.7%] | 0.934 |
| noise | 671 | 95.38% (640/671) [93.5–96.7%] | 0 | 100.00% (19/19) [83.2–100.0%] | 0.41% (97/23,413) [0.3–0.5%] | 0.9374 |
| photo | 671 | 85.54% (574/671) [82.7–88.0%] | 0 | 100.00% (57/57) [93.7–100.0%] | 1.49% (349/23,413) [1.3–1.7%] | 0.909 |
| rotated | 1342 | 94.34% (1,266/1,342) [93.0–95.5%] | 0 | 100.00% (58/58) [93.8–100.0%] | 0.38% (176/46,826) [0.3–0.4%] | 0.9385 |
| shadow | 671 | 93.74% (629/671) [91.6–95.3%] | 0 | 100.00% (34/34) [89.8–100.0%] | 0.44% (103/23,413) [0.4–0.5%] | 0.9382 |
| skewed | 671 | 94.93% (637/671) [93.0–96.4%] | 1 | 96.00% (24/25) [80.5–99.3%] | 0.26% (62/23,413) [0.2–0.3%] | 0.9355 |
| stamp | 532 | 94.55% (503/532) [92.3–96.2%] | 0 | 100.00% (20/20) [83.9–100.0%] | 1.30% (275/21,183) [1.1–1.5%] | 0.9254 |

## By language

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| en | 7095 | 90.97% (6,454/7,095) [90.3–91.6%] | 1 | 99.76% (421/422) [98.7–100.0%] | 1.14% (2,886/253,675) [1.1–1.2%] | 0.9198 |

## By preprocessing

|  | visible critical values | critical exact | silent errors | warning recall | CER | box F1 |
|---|---|---|---|---|---|---|
| unknown | 7095 | 90.97% (6,454/7,095) [90.3–91.6%] | 1 | 99.76% (421/422) [98.7–100.0%] | 1.14% (2,886/253,675) [1.1–1.2%] | 0.9198 |

## Review workflow

|  |  |
|---|---|
| documents needing review (any critical value not accepted or missing) | 59.85% (237/396) [54.9–64.6%] |
| critical fields needing review | 23.03% (1,634/7,095) [22.1–24.0%] |
| false-positive review rate (correct among values sent to review) | 74.24% (1,213/1,634) [72.1–76.3%] |
| incorrect values not sent to review | 1 |
| accepted readings of values marked unreadable (a person could not read them; nothing to verify against) | 17 |
| correct values sent to review | 1213 |

## Why values went to review

| reason | wrong values | correct values | only reason: wrong | only reason: correct |
|---|---|---|---|---|
| page_blurry | 189 | 1056 | 14 | 832 |
| line_low_confidence | 212 | 333 | 2 | 91 |
| confidence_below_threshold | 170 | 164 | 0 | 0 |
| separator_repaired | 135 | 0 | 129 | 0 |
| line_arithmetic_mismatch | 25 | 54 | 0 | 11 |
| repair_needs_review | 73 | 0 | 0 | 0 |
| decimals_differ_from_column | 39 | 12 | 4 | 1 |
| decimal_convention_unknown | 32 | 0 | 0 | 0 |
| bad_characters | 29 | 0 | 0 | 0 |
| lookalike_checksum_confirmed | 14 | 0 | 1 | 0 |
| bad_format | 14 | 0 | 3 | 0 |
| whitespace_around_separator | 11 | 0 | 0 | 0 |
| line_occluded | 2 | 6 | 0 | 1 |
| unexpected_whitespace | 3 | 0 | 0 | 0 |
| unknown_currency | 2 | 0 | 0 | 0 |
| wrong_length | 1 | 0 | 0 | 0 |

# v0.9 results: critical reliability (v0.8 → v0.9)

All numbers come from **synthetic** documents generated and damaged by this project's own code. They compare
pipeline versions; they are **not** evidence of accuracy on real trade documents (`docs/PRODUCTION_READINESS.md`).

## 1. Protocol

| split | role for v0.9 |
|---|---|
| Dev (layout families 1–3) | every v0.9 choice was made here |
| Old test* (families 4–6, seeds 1–3) | seen by earlier versions; diagnosis only |
| Held-out 1* (seeds 11–13) | its v0.8 error analysis defined the CBM problem: not independent |
| Held-out 2* (seeds 21–23) | built for v0.9; seen with the first frozen version, before the Stage 4 correction: not independent |
| **Held-out 3** (seeds 31–33) | built after the final freeze (tag `v0.9-frozen-config`), scored once: **the independent measurement** |

v0.8 = tag `v0.8-trade-reliability` (its own OCR, its own review code, its own reports); v0.9 = the frozen
configuration. Both were run on every split. Brackets: document-level bootstrap 95% intervals (a 100% rate gives a
degenerate interval; the Wilson interval is given in the text). Critical metrics use visible values only.
"Silent error" = a wrong critical value whose review decision was `accepted` (convention known).

## Main comparison

| Metric | Target | Dev v0.8 | Dev v0.9 | Old test* v0.8 | Old test* v0.9 | Held-out 1* v0.8 | Held-out 1* v0.9 | Held-out 2* v0.8 | Held-out 2* v0.9 | **Held-out 3** v0.8 | **Held-out 3** v0.9 |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Line CER | ≤ 1.0% | 1.21% [0.9%–1.5%] | 1.21% [0.9%–1.5%] | 0.96% [0.8%–1.2%] | 0.96% [0.8%–1.2%] | 1.00% [0.8%–1.2%] | 1.00% [0.8%–1.2%] | 1.20% [0.9%–1.5%] | 1.20% [0.9%–1.5%] | 1.14% [0.9%–1.4%] | 1.14% [0.9%–1.4%] |
| Normalized WER | ≤ 3.0% | 2.75% [2.3%–3.2%] | 2.70% [2.2%–3.2%] | 5.19% [4.4%–6.0%] | 5.17% [4.4%–5.9%] | 4.57% [4.0%–5.2%] | 4.56% [3.9%–5.2%] | 4.77% [4.0%–5.6%] | 4.76% [4.0%–5.6%] | 4.71% [4.1%–5.4%] | 4.68% [4.0%–5.3%] |
| Exact block accuracy | ≥ 97% | 98.14% [97.8%–98.5%] | 98.14% [97.8%–98.5%] | 95.28% [94.6%–96.0%] | 95.28% [94.6%–96.0%] | 94.62% [93.8%–95.3%] | 94.63% [93.8%–95.3%] | 94.91% [94.1%–95.7%] | 94.91% [94.1%–95.7%] | 94.89% [94.2%–95.5%] | 94.89% [94.2%–95.5%] |
| Bounding-box F1 | ≥ 0.90 | 0.980 | 0.980 | 0.913 | 0.913 | 0.917 | 0.917 | 0.914 | 0.914 | 0.919 | 0.919 |
| Critical exact transcription (visible) | ≥ 99% | 98.28% [97.8%–98.7%] | 98.28% [97.8%–98.7%] | 91.84% [90.3%–93.3%] | 91.84% [90.3%–93.3%] | 91.40% [89.9%–92.7%] | 91.40% [89.9%–92.7%] | 91.80% [90.1%–93.4%] | 91.80% [90.1%–93.4%] | 91.87% [90.2%–93.2%] | 91.87% [90.2%–93.2%] |
| Critical warning recall | ≥ 99% | 98.88% (88/89) [96.0%–100.0%] | 98.88% (88/89) [96.0%–100.0%] | 99.03% (509/514) [98.0%–99.8%] | 100.00% (514/514) [100.0%–100.0%] | 97.17% (584/601) [95.6%–98.4%] | 100.00% (600/600) [100.0%–100.0%] | 99.81% (516/517) [99.3%–100.0%] | 100.00% (516/516) [100.0%–100.0%] | 99.22% (508/512) [98.3%–99.8%] | 99.80% (511/512) [99.3%–100.0%] |
| Critical warning precision | ≥ 90% | 5.09% [3.7%–6.7%] | 5.06% [3.6%–6.7%] | 24.47% [20.6%–28.9%] | 24.55% [20.7%–29.0%] | 26.59% [22.8%–31.2%] | 26.77% [23.1%–31.4%] | 25.37% [21.1%–30.1%] | 25.22% [20.9%–29.8%] | 24.33% [20.4%–29.1%] | 24.40% [20.5%–29.1%] |
| **Silent critical errors** (false negatives) | minimize | **1** | **1** | **5** | **0** | **17** | **0** | **1** | **0** | **4** | **1** |
| Correct values sent to review (false positives) |  | 1,642 (18.1%) | 1,651 (18.2%) | 1,571 (17.1%) | 1,580 (17.2%) | 1,612 (17.6%) | 1,641 (17.9%) | 1,518 (16.6%) | 1,530 (16.8%) | 1,580 (17.0%) | 1,583 (17.0%) |
| Critical values with no OCR line |  | 52 | 52 | 87 | 87 | 75 | 76 | 99 | 100 | 121 | 121 |
| Accuracy of auto-accepted values |  | 99.990% | 99.990% | 99.930% | 100.000% | 99.750% | 100.000% | 99.990% | 100.000% | 99.940% | 99.990% |
| Auto-accept rate |  | 80.3% | 80.2% | 76.4% | 76.2% | 75.2% | 74.7% | 76.6% | 76.5% | 76.3% | 76.2% |
| Visible critical values (sample size) |  | 9,066 | 9,066 | 9,172 | 9,172 | 9,155 | 9,155 | 9,134 | 9,134 | 9,316 | 9,316 |

## Critical fields — Held-out 3

| Field | Visible | Exact v0.8 | Exact v0.9 | Silent v0.8 | Silent v0.9 | Caught v0.9 | Review burden v0.8 | Review burden v0.9 | Warning recall v0.9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cbm | 1,038 | 92.8% | 92.8% | 3 | 0 | 51 | 156 | 156 | 100.0% |
| amount | 824 | 89.8% | 89.8% | 0 | 0 | 77 | 140 | 142 | 100.0% |
| unit_price | 854 | 85.0% | 85.0% | 0 | 0 | 121 | 131 | 131 | 100.0% |
| total_value | 198 | 86.9% | 86.9% | 0 | 0 | 26 | 36 | 36 | 100.0% |
| quantity | 1,327 | 93.4% | 93.4% | 0 | 0 | 31 | 226 | 227 | 100.0% |
| gross_weight | 1,145 | 93.1% | 93.1% | 0 | 0 | 48 | 220 | 220 | 100.0% |
| net_weight | 592 | 92.9% | 92.9% | 1 | 1 | 24 | 111 | 111 | 96.0% |
| package_count | 1,112 | 96.0% | 96.0% | 0 | 0 | 20 | 187 | 187 | 100.0% |
| iban | 66 | 80.3% | 80.3% | 0 | 0 | 4 | 17 | 17 | 100.0% |
| hs_code | 425 | 84.0% | 84.0% | 0 | 0 | 9 | 72 | 72 | 100.0% |
| container_number | 99 | 83.8% | 83.8% | 0 | 0 | 12 | 14 | 14 | 100.0% |

## What each part contributed — Held-out 3

| | v0.8 OCR + v0.8 review | v0.8 OCR + v0.9 review (Stages 1–3) | v0.9 OCR + v0.9 review |
|---|---:|---:|---:|
| Silent critical errors | 4 | 1 | 1 |
| Critical warning recall | 99.22% | 99.80% | 99.80% |
| Correct values sent to review | 1,580 | 1,583 | 1,583 |
| Critical exact transcription | 91.87% | 91.87% | 91.87% |
| Line CER | 1.14% | 1.14% | 1.14% |

## Critical fields — Held-out 1

| Field | Visible | Exact v0.8 | Exact v0.9 | Silent v0.8 | Silent v0.9 | Caught v0.9 | Review burden v0.8 | Review burden v0.9 | Warning recall v0.9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cbm | 1,081 | 91.2% | 91.2% | 15 | 0 | 76 | 174 | 174 | 100.0% |
| amount | 730 | 83.4% | 83.4% | 1 | 0 | 114 | 115 | 129 | 100.0% |
| unit_price | 764 | 86.7% | 86.7% | 0 | 0 | 100 | 135 | 139 | 100.0% |
| total_value | 197 | 89.3% | 89.3% | 0 | 0 | 21 | 32 | 33 | 100.0% |
| quantity | 1,307 | 94.0% | 94.0% | 1 | 0 | 47 | 253 | 263 | 100.0% |
| gross_weight | 1,154 | 93.4% | 93.4% | 0 | 0 | 64 | 205 | 205 | 100.0% |
| net_weight | 704 | 92.5% | 92.5% | 0 | 0 | 48 | 129 | 129 | 100.0% |
| package_count | 1,145 | 96.0% | 96.0% | 0 | 0 | 12 | 209 | 209 | 100.0% |
| iban | 88 | 56.8% | 56.8% | 0 | 0 | 35 | 11 | 11 | 100.0% |
| hs_code | 377 | 82.0% | 82.0% | 0 | 0 | 5 | 81 | 81 | 100.0% |
| container_number | 99 | 93.9% | 93.9% | 0 | 0 | 3 | 16 | 16 | 100.0% |

## What each part contributed — Held-out 1

| | v0.8 OCR + v0.8 review | v0.8 OCR + v0.9 review (Stages 1–3) | v0.9 OCR + v0.9 review |
|---|---:|---:|---:|
| Silent critical errors | 17 | 0 | 0 |
| Critical warning recall | 97.17% | 100.00% | 100.00% |
| Correct values sent to review | 1,612 | 1,641 | 1,641 |
| Critical exact transcription | 91.40% | 91.40% | 91.40% |
| Line CER | 1.00% | 1.00% | 1.00% |

## Critical fields — Held-out 2

| Field | Visible | Exact v0.8 | Exact v0.9 | Silent v0.8 | Silent v0.9 | Caught v0.9 | Review burden v0.8 | Review burden v0.9 | Warning recall v0.9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| cbm | 971 | 94.4% | 94.4% | 1 | 0 | 44 | 151 | 151 | 100.0% |
| amount | 861 | 85.2% | 85.2% | 0 | 0 | 113 | 127 | 133 | 100.0% |
| unit_price | 887 | 81.7% | 81.7% | 0 | 0 | 151 | 122 | 123 | 100.0% |
| total_value | 191 | 92.7% | 92.7% | 0 | 0 | 14 | 36 | 36 | 100.0% |
| quantity | 1,347 | 94.1% | 94.1% | 0 | 0 | 18 | 233 | 238 | 100.0% |
| gross_weight | 1,088 | 95.4% | 95.4% | 0 | 0 | 42 | 185 | 185 | 100.0% |
| net_weight | 597 | 94.6% | 94.6% | 0 | 0 | 30 | 100 | 100 | 100.0% |
| package_count | 1,062 | 95.3% | 95.3% | 0 | 0 | 31 | 188 | 188 | 100.0% |
| iban | 64 | 71.9% | 71.9% | 0 | 0 | 10 | 12 | 12 | 100.0% |
| hs_code | 420 | 77.1% | 77.1% | 0 | 0 | 8 | 88 | 88 | 100.0% |
| container_number | 99 | 93.9% | 93.9% | 0 | 0 | 5 | 17 | 17 | 100.0% |

## What each part contributed — Held-out 2

| | v0.8 OCR + v0.8 review | v0.8 OCR + v0.9 review (Stages 1–3) | v0.9 OCR + v0.9 review |
|---|---:|---:|---:|
| Silent critical errors | 1 | 0 | 0 |
| Critical warning recall | 99.81% | 100.00% | 100.00% |
| Correct values sent to review | 1,518 | 1,530 | 1,530 |
| Critical exact transcription | 91.80% | 91.80% | 91.80% |
| Line CER | 1.20% | 1.20% | 1.20% |


## Critical values whose OCR reading changed between v0.8 and v0.9

Same documents, each critical value as read by v0.8 and by v0.9. This checks the main constraint of v0.9: the review
fixes must not change or damage readings, above all Amount and Quantity.

### Held-out 3 (independent)

| Field | Values | Reading changed | Details |
|---|---:|---:|---|
| amount | 824 | 0 | — |
| unit_price | 854 | 0 | — |
| total_value | 198 | 0 | — |
| quantity | 1,327 | 0 | — |
| package_count | 1,112 | 0 | — |
| cbm | 1,038 | 0 | — |
| gross_weight | 1,145 | 0 | — |
| net_weight | 592 | 0 | — |
| iban | 66 | 0 | — |
| hs_code | 425 | 0 | — |
| container_number | 99 | 0 | — |

### Held-out 1*

| Field | Values | Reading changed | Details |
|---|---:|---:|---|
| amount | 730 | 0 | — |
| unit_price | 764 | 0 | — |
| total_value | 197 | 0 | — |
| quantity | 1,307 | 1 | wrong -> missing: 1 |
| package_count | 1,145 | 0 | — |
| cbm | 1,081 | 0 | — |
| gross_weight | 1,154 | 0 | — |
| net_weight | 704 | 0 | — |
| iban | 88 | 0 | — |
| hs_code | 377 | 0 | — |
| container_number | 99 | 0 | — |

### Held-out 2*

| Field | Values | Reading changed | Details |
|---|---:|---:|---|
| amount | 861 | 0 | — |
| unit_price | 887 | 0 | — |
| total_value | 191 | 0 | — |
| quantity | 1,347 | 0 | — |
| package_count | 1,062 | 1 | wrong -> missing: 1 |
| cbm | 971 | 0 | — |
| gross_weight | 1,088 | 0 | — |
| net_weight | 597 | 0 | — |
| iban | 64 | 0 | — |
| hs_code | 420 | 0 | — |
| container_number | 99 | 0 | — |

On dev, a replay of the recorded passes gives identical readings for quantity, package count, amount, unit price,
total value and CBM (missing values and exact rates unchanged). The first frozen version did change readings (short
package counts and quantities lost, and unit prices, quantities and amounts read worse on blurred dev pages). That
version was corrected before these runs (`docs/CHANGES_v0.9.md`, change 4).

## Targets (held-out 3, v0.9)

| Target | Result | Met? |
|---|---|---|
| Line CER ≤ 1.0% | 1.14% [0.88%–1.42%] | no |
| Normalized WER ≤ 3.0% | 4.68% | no |
| Exact block ≥ 97% | 94.89% | no |
| Box F1 ≥ 0.90 | 0.919 [0.908–0.930] | yes |
| Critical exact ≥ 99% | 91.87% [90.24%–93.23%] | no |
| Critical warning recall ≥ 99% | 511/512 = 99.80% (Wilson 98.9–99.97%) | yes, on this set; the lower bound of the interval is below 99% |
| Critical warning precision ≥ 90% | 24.40% | no |
| Silent critical errors: minimize | 4 → 1 | reduced; the one left is a net weight `2,575.87` read `2,975.87` |

## Sharpening and fill on Ragab's sample pages (observation only: no ground truth, nothing chosen on them)

```
d_37105b0dfd4b p0001.png ['skewed', 'blurry', 'occluded'] 
   v0.8: 112 blocks, 15 unflagged {'S1': 107, 'B': 3, 'A': 2}
   v0.9 (default): 109 blocks, 15 unflagged {'S1': 107, 'B': 1, 'A': 1}
   v0.9 + sharpen_gate: 109 blocks, 15 unflagged {'S1': 107, 'B': 1, 'A': 1}
d_e7f44eed8c56 p0001.png ['skewed', 'blurry'] 
   v0.8: 188 blocks, 15 unflagged {'S1': 178, 'S2': 1, 'B': 9}
   v0.9 (default): 183 blocks, 14 unflagged {'S1': 178, 'B': 5}
   v0.9 + sharpen_gate: 75 blocks, 16 unflagged {'B': 69, 'S1': 4, 'S2': 2}
d_e7f44eed8c56 p0002.png ['skewed'] 
   v0.8: 10 blocks, 5 unflagged {'B': 9, 'A': 1}
   v0.9 (default): 9 blocks, 5 unflagged {'B': 9}
   v0.9 + sharpen_gate: 9 blocks, 5 unflagged {'B': 9}
d_ef5846e465d4 p0001.png ['skewed', 'blurry', 'occluded'] 
   v0.8: 262 blocks, 15 unflagged {'S1': 260, 'B': 1, 'S2': 1}
   v0.9 (default): 260 blocks, 14 unflagged {'S1': 260}
   v0.9 + sharpen_gate: 71 blocks, 14 unflagged {'B': 66, 'S2': 5}
```

## Test report

| | |
|---|---|
| Tests in v0.8 (baseline, run at the start of v0.9) | 288 passed, 0 failed, 0 skipped |
| Tests in v0.9 | 372 |
| Passed / failed / skipped (Linux) | 372 / 0 / 0 |
| Windows expectation | one POSIX-only test skips, as in v0.8 |
| Existing tests changed | 1 expectation (a CBM value `2180` for `21.80` with no context: "accepted, wrong" in v0.8, "needs review, wrong" now, by design) and 2 Stage 4 tests rewritten when the gate default changed; none removed |
| New tests cover | context precision rules (all eight required cases), amount and quantity decisions identical with and without context, arithmetic checks, review-reason counts, pass choice, fill rules, every combination of fill switches, the trace output (no text, response identical), held-out seeds, raw values never modified, failed validation never accepted |

Known test limitations: the end-to-end tests use rendered synthetic pages, and no test uses a real scan or photograph.

## Architecture confirmation

| Question | Answer |
|---|---|
| OCR raw output unchanged? | Block text is always one pass's reading, never corrected. Critical values whose reading changed v0.8 → v0.9: 0 of 9,316 on held-out 3. Non-critical text changes only where the fill rule no longer adds isolated letter fragments. |
| API compatibility preserved? | Yes. The handoff 0.1 response is unchanged (validated by the vendor validator in every run). `review()`, `review_block_value()` and `validate()` keep their signatures; new arguments (`context`, `ocr_pass`, `trace`) are optional; `Review` gains two fields with defaults. |
| Field validation separate from OCR? | Yes. Context, arithmetic and review live in `field_validation`; the OCR layer has no business rules. The pass id travels in `ocr_trace.json`, beside the response. |
| Existing threshold switches still work? | Yes: `sharpen_blurry`, `fill_from_other_passes`, `text_shape_checks`, `line_gap_split`, `accept_word_conf`. New: `fill_min_confident_chars`, `sharpen_gate` (off), `fill_require_agreement` (off). Combinations are tested. |
| Unnecessary dependencies? | None added. |

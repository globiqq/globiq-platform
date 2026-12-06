### ocr_holdout3 / holdout: 396 documents

> SYNTHETIC documents in the real-document format: a check of the evaluation tooling, not real-world evidence.

- Visible values compared: 9,316 (values only one evaluator scores: real-document 0, synthetic 0)
- Same OCR reading at the value's place: 100.00% (9,316/9,316)
- Same correct / wrong verdict: 100.00% (9,316/9,316)
- Same review decision: 99.42% (9,262/9,316)

| Text metric | real-document evaluator | synthetic evaluator |
|---|---:|---:|
| pages | 428 | 428 |
| CER | 1.14% | 1.14% |
| WER (normalized) | 4.68% | 4.68% |
| exact lines | 94.89% | 94.89% |
| box precision | 95.87% | 95.81% |
| box recall | 88.39% | 88.39% |
| box F1 | 91.98% | 91.95% |
| reading order | 99.97% | 99.97% |

Values where the evaluators differ:

| doc | condition | value | printed | OCR (real-doc) | OCR (synthetic) | decision (real-doc) | decision (synthetic) |
|---|---|---|---|---|---|---|---|
| `syn_0226546ff1e2` | blur | amount#0 | `1,462.50` | `146250` | `146250` | needs_review | rejected |
| `syn_0226546ff1e2` | blur | amount#2 | `28,122.74` | `2812274` | `2812274` | needs_review | rejected |
| `syn_0226546ff1e2` | blur | unit_price#0 | `81.25` | `8125` | `8125` | needs_review | rejected |
| `syn_0226546ff1e2` | blur | unit_price#3 | `3.95` | `395` | `395` | needs_review | rejected |
| `syn_0523fddfab2a` | blur | amount#3 | `23,736.13` | `27841` | `27841` | needs_review | rejected |
| `syn_0523fddfab2a` | blur | unit_price#1 | `41.62` | `4162` | `4162` | needs_review | rejected |
| `syn_0523fddfab2a` | blur | unit_price#4 | `12.49` | `1249` | `1249` | needs_review | rejected |
| `syn_0da5e776c29f` | low_res | unit_price#1 | `41.62` | `4162` | `4162` | needs_review | rejected |
| `syn_250a5248bacb` | blur | amount#2 | `53,079.60` | `5307940` | `5307940` | needs_review | rejected |
| `syn_250a5248bacb` | blur | unit_price#1 | `59.21` | `5921` | `5921` | needs_review | rejected |
| `syn_250a5248bacb` | blur | unit_price#2 | `42.60` | `4260` | `4260` | needs_review | rejected |
| `syn_3ad39a8d42bb` | stamp | quantity#0 | `2,169` | `2,169` | `2,169` | needs_review | accepted |
| `syn_3ad39a8d42bb` | stamp | quantity#2 | `2,971` | `2,971` | `2,971` | needs_review | accepted |
| `syn_648ca655b292` | blur | amount#1 | `11,630.52` | `1163052` | `1163052` | needs_review | rejected |
| `syn_648ca655b292` | blur | amount#4 | `25,635.95` | `23659` | `23659` | needs_review | rejected |
| `syn_648ca655b292` | blur | unit_price#3 | `8.22` | `822` | `822` | needs_review | rejected |
| `syn_648ca655b292` | blur | unit_price#4 | `3.31` | `11` | `11` | needs_review | rejected |
| `syn_666ca70babfb` | shadow_low_contrast | unit_price#1 | `75.12` | `5012` | `5012` | needs_review | rejected |
| `syn_6ec157bdeaec` | stamp | quantity#1 | `8,968` | `8,968` | `8,968` | needs_review | accepted |
| `syn_8e93906f88bb` | stamp | amount#0 | `14,623.70` | `14,623.70` | `14,623.70` | needs_review | accepted |
| `syn_8e93906f88bb` | stamp | unit_price#0 | `16.07` | `16.07` | `16.07` | needs_review | accepted |
| `syn_8fd0161afd99` | blur | amount#0 | `6,898.92` | `687872` | `687872` | needs_review | rejected |
| `syn_8fd0161afd99` | blur | amount#2 | `77,522.04` | `7152204` | `7152204` | needs_review | rejected |
| `syn_90fb8c813129` | blur | amount#0 | `67,297.50` | `67297750` | `67297750` | needs_review | rejected |
| `syn_90fb8c813129` | blur | amount#3 | `651,270.06` | `65127006` | `65127006` | needs_review | rejected |
| `syn_90fb8c813129` | blur | amount#5 | `2,259.10` | `225910` | `225910` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#0 | `67.50` | `6750` | `6750` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#1 | `74.44` | `7444` | `7444` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#2 | `80.33` | `8033` | `8033` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#3 | `69.38` | `6938` | `6938` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#4 | `74.50` | `7450` | `7450` | needs_review | rejected |
| `syn_90fb8c813129` | blur | unit_price#5 | `4.10` | `410` | `410` | needs_review | rejected |
| `syn_9601868bd451` | stamp | quantity#1 | `320` | `320` | `320` | needs_review | accepted |
| `syn_966bed563ea1` | blur | unit_price#0 | `82.94` | `8294` | `8294` | needs_review | rejected |
| `syn_966bed563ea1` | blur | unit_price#1 | `8.87` | `887` | `887` | needs_review | rejected |
| `syn_96787b2f6045` | shadow_low_contrast | amount#4 | `21,171.15` | `27115` | `27115` | needs_review | rejected |
| `syn_96787b2f6045` | shadow_low_contrast | quantity#4 | `315` | `315` | `315` | needs_review | accepted |
| `syn_96787b2f6045` | shadow_low_contrast | unit_price#4 | `67.21` | `67.21` | `67.21` | needs_review | accepted |
| `syn_9a046bb4fb9e` | photo | unit_price#0 | `81.25` | `8125` | `8125` | needs_review | rejected |
| `syn_a42c46c56178` | low_res | unit_price#0 | `81.25` | `8125` | `8125` | needs_review | rejected |

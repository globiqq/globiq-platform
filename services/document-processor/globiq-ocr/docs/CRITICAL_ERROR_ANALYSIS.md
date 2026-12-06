# Critical error analysis

How v1.0 classifies and records critical errors, and what the classification shows on synthetic data.

> **No real documents have been analysed.** The tables below come from generated documents scored through the
> real-document evaluator (`REAL_WORLD_EVALUATION_RESULTS.md`, section 2). They show how the tooling works and which
> failure modes exist. They do not show how often those failures happen on real documents.

## Classification

`src/globiq_ocr/realworld/errors.py`. One critical value can belong to several categories. Errors are recorded,
never corrected.

| Category | Meaning | Spec item (§6) |
|---|---|---|
| `missing_decimal_point` | The decimal separator was lost (`1.68` → `168`). Only in number fields: the dots of an HS code are not decimals | Missing decimal points |
| `incorrect_digit` | A digit read as another digit (`6,569.84` → `6,969.84`) | Incorrect digits |
| `confused_characters` | Look-alike letter/digit confusion: 0/O, 1/I/l, 5/S, 8/B, 2/Z, 6/G | Confused characters |
| `incorrect_character` | Any other character substitution | — |
| `missing_characters` | Characters dropped | Missing characters |
| `extra_characters` | Characters added | Extra characters |
| `separator_changed` | Same digits, different separators or grouping (`8911.46.92` → `8911 46 92`) | — |
| `whitespace` | Only spaces differ | — |
| `incorrect_currency` | Currency symbol or code differs | Incorrect currency symbols |
| `incorrect_date` | A date field read wrongly, together with its character-level categories | Incorrect dates |
| `merged_cells` | The value's OCR block also holds other annotated values | Merged table cells |
| `broken_reading_order` | All parts of the value were read, in the wrong order (`MSCU 1234567` → `1234567 MSCU`). The page-level reading-order rate is in every report | Broken reading order |
| `missing_short_numeric` | No OCR line covers a short number (1–3 digits) | Missing short numeric values |
| `missing_value` | No OCR line covers the value | — |
| `incorrect_bbox` | The OCR block overlaps the annotated line by less than IoU 0.5 | Incorrect bounding boxes |
| `fragmented` | The value's box is split over two or more OCR blocks | Text fragmentation |
| `text_where_annotator_could_not_read` | OCR returned text where a person could not read the value | — |

### What is recorded for every critical error

`runs/<run>/error_analysis/critical_errors.csv` and `.md` record:

- **Ground-truth value** and **raw OCR output**: exactly as printed and as read, never normalized.
- **Field type**, **document id** and **page number**.
- **Confidence** and **OCR pass** (`A`, `B`, `S1`, `S2`, from `ocr_trace.json`), plus the page's quality tags and
  preprocessing.
- **Whether validation detected the error**. True when a validation reason fired: format, checksum, decimals,
  column, arithmetic. OCR-evidence reasons such as low confidence or a blurry page do not count.
- **Whether it was sent for human review**, and whether it was **silent** (wrong and accepted).
- The categories, the review decision and its reasons, and how the value was located.

## Results on synthetic data

> SYNTHETIC. v0.9 responses, real-document evaluator at commit `84d9c40`. Files:
> `reports/realworld_selfcheck/heldout3/critical_errors.md`, `.../dev/critical_errors.md`.

| Category | Held-out 3: errors | Held-out 3: silent | Dev: errors | Dev: silent |
|---|---:|---:|---:|---:|
| `missing_decimal_point` | 187 | 0 | 35 | 0 |
| `merged_cells` | 187 | 0 | 4 | 0 |
| `whitespace` | 173 | 0 | 2 | 0 |
| `incorrect_bbox` | 150 | 0 | 3 | 0 |
| `text_where_annotator_could_not_read` | 138 | **17** | 102 | **35** |
| `separator_changed` | 114 | 0 | 12 | 0 |
| `missing_short_numeric` | 50 | 0 | 14 | 0 |
| `missing_value` | 50 | 0 | 12 | 0 |
| `missing_characters` | 47 | 0 | 8 | 0 |
| `incorrect_character` | 47 | 0 | 14 | 0 |
| `incorrect_digit` | 40 | **1** | 14 | 0 |
| `confused_characters` | 21 | 0 | 28 | 0 |
| `extra_characters` | 7 | 0 | 0 | 0 |
| `incorrect_currency` | 4 | 0 | 5 | 0 |
| `incorrect_date` | 1 | 0 | 0 | 0 |

Held-out 3 has 779 critical errors in total and dev has 220 (wrong, missing, or read where a person could not
read). `broken_reading_order` and `fragmented` did not occur on critical values here.

## The most dangerous remaining silent errors

### 1. Truncated numbers at a cropped edge or under a stamp, accepted

A photo that cuts off the right edge of a table, or a stamp over a column, leaves a shorter number that still looks
valid. OCR reads what is visible, and review accepts it:

| Printed | OCR | Where | Decision |
|---|---|---|---|
| `475,412.22` | `475,412` | amount, cropped edge | accepted |
| `550,246.70` | `550,246` | amount, cropped edge | accepted |
| `7,699.02` | `7,699.0` | gross weight, cropped edge | accepted |
| `54.16` | `54.1` | unit price, under a stamp | accepted |
| `15.58` | `15.5` | CBM, cropped edge (dev) | accepted |
| `10.51` | `0.51` | CBM, under a stamp (dev) | accepted |

| Readings of values a person could not read, where OCR returned text | Held-out 3 | Dev |
|---|---:|---:|
| Accepted | 17 | 35 |
| … truncated or otherwise wrong | 14 | 11 |
| … same digits, separators changed | 1 | 0 |
| … complete, but nothing to verify against | 2 | 24 |
| Sent to review or rejected | 121 | 67 |

Why v0.9's numbers missed this:

- The synthetic evaluator excluded hidden values from every decision metric. Its "1 silent error" on held-out 3
  therefore did not include these 14 truncated values.
- The real-document format counts them, because an annotator marks such a value `unreadable`.

Why review accepts them:

- The page *is* flagged: `cropped_edge` or `occluded`. But `REVIEW_PAGE_FLAGS` contains only `blurry`.
- The line-level `occluded` flag, which does trigger review, was not set on these lines.
- When a crop removes a whole column, there is no column context left to compare with.

Two candidate rules were measured on the **dev split only** (`tools/hidden_values_analysis.py`). Analysis only,
**not implemented**:

| Candidate rule | Accepted wrong or unverifiable readings it would send to review | Correct values it would send to review |
|---|---:|---:|
| Value whose OCR block touches the image edge, on a page flagged `cropped_edge` | 34 | 16 |
| Every value on a page flagged `occluded` | 1 | 602 |

- The edge rule is cheap and catches most of the cases.
- The stamp case needs the stamp's position: a per-line flag for lines overlapping a detected stamp. Flagging
  whole pages costs about 600 correct values per wrong one.

The specification forbids changing review rules before a real-world baseline exists. The edge rule is therefore
the first change to test on the real development set, behind a feature switch.

### 2. A confident digit misread in a well-formed column

Held-out 3, packing list, skewed page:

- **Printed:** net weight `2,575.87`.
- **Read:** `2,975.87`, at high confidence.
- **Categories:** `incorrect_digit`. Validation did not detect it, and the value was accepted.

Invoice lines are protected by the check quantity × unit price = amount. Packing-list weight and volume columns
have no equivalent check: the synthetic column totals are random, so a column-total check could not be evaluated
here. On real documents, Σ items = printed total is the next safeguard to measure.

### 3. Missing decimal points: caught here, but the protection depends on context

- 187 values on held-out 3 lost their decimal point (`1,462.50` → `146250`). None were accepted.
- They were caught by the unit rule, by the column's decimals, by the line arithmetic, or by a blurry page.
- On a real document with a one-row table and no unit printed, little of that context exists. The real dataset
  must include short tables to measure this.

### 4. Layout errors that raise the review load

- `merged_cells` (187) and `incorrect_bbox` (150) occur mostly in item tables of the held-out invoice,
  purchase-order and packing-list layouts (bills of lading: 8 and 7), where adjacent cells come back as one OCR
  block.
- They are not silent: the value is either read inside a longer block or sent to review.
- They make field extraction on the NLP side harder.

## What the real dataset must answer

1. How often truncated values occur on real photographs and stamped documents, and whether the edge rule catches
   them at an acceptable cost.
2. Whether confident digit misreads happen outside invoice lines, and in which fields.
3. The real rates of missing decimal points and look-alike confusions per field.
4. Whether the review load (here 23% of critical values, 74% of them correct) holds on real documents.

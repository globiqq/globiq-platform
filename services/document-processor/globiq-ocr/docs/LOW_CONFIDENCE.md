# `low_confidence` detection — v0.7, with v0.8 changes (section 5)

The `low_confidence` flag on a line tells the next stage "check this line". v0.7 adds three text-shape checks to the
rule. They only **add** the flag: text, boxes, confidences, reading order and every other flag are unchanged (verified
on every line of both evaluation splits and of Ragab's 10 samples: 0 changes).

## 1. The rule

A line is flagged when any of these holds:

1. the lowest Tesseract word confidence in the line is below 80 (unchanged);
2. a second Tesseract pass over a cleaned copy of the page reads different text at the same place (unchanged);
3. **new** — the line's text has a shape OCR errors produce (`src/globiq_ocr/text_signals.py`):

| Check | Example | Why it indicates an error |
|---|---|---|
| `split_decimal` | `41.144 31` (printed `41,144.31`) | a grouped number followed by a space and exactly two digits: the decimal point was read as a space |
| `convention_conflict` | `1.380` on a page that writes `1,234.56` | a number grouped in the other number convention than the rest of the page |
| `long_ungrouped` | `70,951.51 7662763 100` (printed `76,627.63`) | a 5–7 digit number without grouping in a table row (two or more numbers, no letters) on a page that groups thousands |

The page convention is decided from unambiguous numbers (`1,234.56` vs `1.234,56`): at least two must agree and the
other style must be at most a quarter as frequent; otherwise the two convention checks stay off for that page.
The checks cost 0.07 ms per page. `Thresholds(text_shape_checks=False)` turns them off.

The rule text in `engine.low_confidence_rule` describes all three parts. **Tell Ragab it changed.**

## 2. How the checks were chosen

**Validation split only (layout families 1–3).** Per-line analysis of the 351 wrong lines the old rule missed:

- Raising the confidence threshold is a poor trade: at 85 it catches 71 more wrong lines and adds 125 false alarms;
  at 90, 163 and 814.
- Many misses are number-format damage visible in the line itself (`41.144 31`, `1.380`, `1171648`).
- Other misses cannot be seen from the line: words dropped entirely (`Notify Party:` → `Notify`), case-only changes
  (`Inc` → `inc`), wrong digits in a well-formed number.

Seven candidate checks were measured. Four fired on unflagged wrong lines only (0 false alarms); three fired only on
lines already flagged and were dropped.

**Ragab's 10 sample documents (independent of both splits)** then showed that two of the four produce false alarms
on realistic layouts: "digit 0/1 inside an upper-case word" fired on every UK postcode (`EC1A 1BB London`), and
"long ungrouped number" fired on a standalone order number (`17219`), which our generator never prints on its own
line. The first check was dropped (its validation catches were one recurring product name, `IQF` → `1QF`); the second
now only judges table rows. With the final three checks, no line on Ragab's samples gains a flag.

**Precision was examined and deliberately left alone.** The old rule's 548 false alarms on validation split into 333
from low confidence on correctly read lines and 215 from second-pass disagreement. A measurement run that re-executed
the pipeline's own steps (reproducing all 15,735 lines exactly) showed:

- when both passes agree but confidence is low, the line is still wrong 51% of the time, so agreement cannot clear a
  flag;
- the best precision rule found (both passes agree, confidence 75–79, weakest word alphabetic) removes 47 false alarms
  but hides 21 real errors; dropping "second pass read a subset of the words" removes 30 and hides 7, two of them
  critical values. Neither was adopted.

## 3. Results (fresh OCR runs; synthetic data)

| | Validation v0.6 → v0.7 | Test (held out) v0.6 → v0.7 |
|---|---|---|
| Wrong lines flagged (recall) | 68.97% → **72.94%** (825 / 1,131) | 69.67% → **71.69%** (1,137 / 1,586) |
| Flags that are real errors (precision) | 58.73% → **60.09%** | 65.85% → **66.49%** |
| F1 | 0.634 → **0.659** | 0.677 → **0.690** |
| New false alarms | **0** | **0** |
| Lines that gained the flag (split_decimal / convention_conflict / long_ungrouped; a line can match several) | 45 (37 / 19 / 3) | 32 (24 / 18 / 2) |
| Wrong critical values flagged | 75.73% → **83.59%** (489 / 585) | 61.89% → **65.79%** (675 / 1,026) |
| Wrong critical values with no warning, after field validation (convention known) | 34 → **27** | 61 → **49** |
| Critical values correct after field validation | 91.24% → 90.82% | 88.72% → 88.45% |
| CER, exact lines, detection | unchanged | unchanged |

Reading the table:

- Every line that gained the flag was a wrong line, on both splits.
- Field validation repairs separators only on unflagged lines, so lines newly flagged by `split_decimal` are now sent
  to review instead of being repaired: accuracy after validation dips by 0.3–0.4 points while wrong critical values
  with no warning at all fall by 20% (test) to 21% (validation). This is the intended trade: a reviewed value instead
  of an automatic repair.
- Still missed on test: 449 wrong lines (28.3%), mostly dropped words, case changes and wrong digits in well-formed
  numbers (`842,139.63` read as `642,199.63`), which no shape check can see.

**Disclosure.** The test split was scored twice for v0.7: once with the first four checks and once with the final
three. The change between them came from Ragab's samples, not from the test results (with four checks, test: recall
71.88%, 0 false alarms, critical flagged 66.08%).

## 4. Known risks on real documents

The synthetic documents use one number style (US, two decimals). On real documents:

- `convention_conflict` will flag correct numbers with three decimals on a comma-grouping page (`1.250 t`). Numbers
  starting with `0.` are excluded (`0.125`).
- `long_ungrouped` will flag a table row whose 5–7 digit reference number sits next to other numbers
  (`10234 12 4.50`).

These cost false alarms, never wrong text. Measure them on real documents before tuning further.

Timing: the fresh runs took a median of 3.0 s per page against 2.5 s in v0.6, but they ran on a different, fully loaded
2-core container; the checks themselves cost 0.07 ms per page.

## 5. v0.8 changes

The rule is the same; what it is applied to changed:

- **Blurry pages.** On pages assessed `blurry`, lines are read from a sharpened copy of the page (unsharp mask,
  σ = 1.5 px × upscale, amount 3) and the agreement check compares them with a second, differently sharpened copy
  (σ = 2 px × upscale, amount 2). On other pages: unchanged (gray page vs cleaned page).
- **Added lines.** A line that another pass read where the primary pass read nothing is added; it is flagged only by
  its own confidence or text shape (there is no second reading to compare).
- **Line splitting.** Lines are split at smaller gaps (table cells become separate blocks), so the unit being flagged
  is smaller.

Effect on the development split (synthetic): wrong lines that are not flagged 306 → 189, flags on correct lines
548 → 390. The *rates* look worse (recall 72.9% → 47.4%, precision 60.1% → 30.4%) because sharpening removed most
of the errors the flag used to catch (wrong lines 1,131 → 359); what is left is harder to detect. For critical
values the flag is now one input of `field_validation.review` (docs/REVIEW_DECISIONS.md), which also sends every
critical value on a blurry page to review.

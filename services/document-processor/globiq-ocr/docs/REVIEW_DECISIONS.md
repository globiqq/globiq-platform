# Review decisions for critical values (v0.8)

`globiq_ocr.field_validation.review` turns one extracted critical value into a decision the NLP side can act on.
The OCR response (handoff 0.1) is unchanged: blocks still carry the text exactly as read.

```python
from globiq_ocr.field_validation import review, review_block_value

r = review("container_number", "MSCU6639870", confidence=96.0, quality_flags=[], page_flags=["skewed"],
           source_box=[412.0, 230.5, 590.0, 252.0], page_number=1)
r.decision            # 'accepted' | 'needs_review' | 'rejected'
r.as_dict()           # JSON-ready, all fields below

# or straight from a handoff block and its page (the value must appear in the block text exactly):
r = review_block_value("amount", "1,234.56", block, page, decimal_separator=".", decimals=2)
```

## What is kept for every value

| field | meaning |
|---|---|
| `raw_value` | the value exactly as passed in (as OCR read it); never modified |
| `extracted_value` | canonical value, only when the value is well formed as printed (`validation_status == "valid"`) |
| `validation_status` | `valid` / `corrected` / `invalid` / `unchecked` from `validate()` |
| `reasons` | every reason that applies (not only the first) |
| `confidence` | line confidence (min word confidence, 0–100) |
| `source_box`, `page_number` | where the value was read |
| `candidates` | suggestions (a checksum-confirmed correction, look-alike readings); never applied |

## Decision rules

1. **rejected** — the value as read is not a valid value of its type: empty, bad format, failed checksum, unknown
   currency, look-alike letters inside a number. Candidates may hint at the printed value. A reading that is valid
   in more than one way (ambiguous, e.g. `1,234` with no known number convention) is needs_review, not rejected.
2. **needs_review** — any of:
   - a correction or repair would be needed (`corrected`): a checksum-confirmed look-alike fix or a separator repair
     is a *change*, so it is offered as a candidate and never auto-accepted;
   - the line is flagged `low_confidence` or `occluded`;
   - the line confidence is below `ACCEPT_CONFIDENCE` (80) or missing;
   - the page is flagged `blurry` (`REVIEW_PAGE_FLAGS`);
   - the field type is unknown.
3. **accepted** — only when the value is valid exactly as printed **and** none of the above applies.

A valid IBAN checksum or container check digit only shows the reading is self-consistent; it is never enough alone.

## How the policy was chosen (synthetic development split, v0.8 OCR, convention known)

104 of 9,066 visible critical values were transcribed wrongly (plus 52 with no covering line).

| page flags forcing review | confidence ≥ | silent errors (accepted but wrong) | warning recall | warning precision | auto-accepted |
|---|---:|---:|---:|---:|---:|
| none | 80 | 20 | 80.8% | 35.7% | 96.8% |
| none | 90 | 12 | 88.5% | 15.1% | 92.7% |
| none | 95 | 4 | 96.2% | 3.6% | 68.9% |
| **blurry** | **80** | **1** | **99.0%** | **6.0%** | **80.3%** |
| blurry | 90 | 1 | 99.0% | 5.3% | 78.1% |
| blurry | 95 | 1 | 99.0% | 2.9% | 59.7% |
| blurry + occluded + unreadable_region | 80 | 1 | 99.0% | 4.1% | 71.7% |

Chosen: `blurry`, 80. Higher thresholds and more page flags only added review work on dev. The settings were fixed
before the test and held-out runs.

**The trade-off.** Recall is high because every critical value on a blurry page goes to a person (on dev, about
1,700 values, about 95% of them right). Precision is therefore low. Raising it means trusting sharpened readings of
blurred pages, which has not been shown to be safe on real documents.

## Limits

- The decision only uses OCR evidence for the value's line and page. It cannot know whether the NLP side picked the
  right line or the right part of it.
- Confidence is Tesseract's word confidence: not a calibrated probability.
- All thresholds are from synthetic documents. Re-check them on labelled real documents before relying on them.

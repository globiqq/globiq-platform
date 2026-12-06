# Field validation for critical values — `globiq_ocr.field_validation`

**For:** the consumer of the OCR output (Ragab's NLP / integration side).
**What it does:** after a field has been extracted from the OCR lines, it checks the extracted text against what that
field type allows, corrects it only where the correction can be proven, and otherwise says why the value needs review.
**What it does not do:** it does not change the OCR response. Handoff 0.1 still returns text exactly as read.

## 1. Why it is not a general character rule

Replacing every `O` with `0` would corrupt valid text. The synthetic test data contains an IBAN whose bank code really
is `OFXI` (`GB58OFXI03603665258293`); the OCR read it as `GB580FX103603665258293`. A blanket rule cannot tell the two
cases apart. Field type plus a checksum can: in a UK IBAN the four characters after the check digits must be letters,
and only `OFXI` makes the mod-97 checksum pass.

On the validation split, of 772 wrong critical values only 26 were pure look-alike swaps. Most errors on blurred pages
are lost or swapped separators and misread digits, which no character rule can fix.

## 2. API

```python
from globiq_ocr.field_validation import validate

r = validate("iban", "GB580FX103603665258293")
r.status      # 'corrected'
r.value       # 'GB58OFXI03603665258293'
r.reason      # 'lookalike_checksum_confirmed'
r.changes     # ("position 5: '0' -> 'O'", "position 8: '1' -> 'I'")

validate("amount", "51.41", decimal_separator=".", decimals=2)        # valid, value '51.41'
validate("amount", "5141", decimal_separator=".", decimals=2)         # invalid, reason 'wrong_decimals'
validate("amount", "482.378.40", low_confidence=True)                 # invalid, 'repair_needs_review', candidates ('482378.40',)
```

`validate(field_type, text, *, decimal_separator=None, decimals=None, date_order=None, low_confidence=False)`

| Parameter | Meaning |
|---|---|
| `field_type` | one of `iban`, `container_number`, `swift`, `currency`, `date`, `amount`, `count`, `measure`, `hs_code`, `identifier` |
| `decimal_separator` | `'.'` or `','` if the document's number convention is known (infer it from the document's other amounts) |
| `decimals` | required decimal places for `amount` / `measure`, e.g. 2 for money |
| `date_order` | `'DMY'` or `'MDY'` for numeric dates like `05/07/2026` |
| `low_confidence` | `True` if the OCR line carrying the value has the `low_confidence` flag |

`Result.status`: `valid` (well formed, returned unchanged; `value` is the canonical form), `corrected` (exactly one
provable reading), `invalid` (needs review; `candidates` may hold suggestions, never applied), `unchecked` (unknown
type). Use `r.accepted` for "valid or corrected".

Canonical values: IBAN and container without spaces, upper case; amounts as `"[CUR ]digits[.decimals]"` with grouping
removed (`"EUR 751528.92"`); measures with a normalized unit (`"301639.22 kg"`); dates ISO (`"2026-07-25"`); HS codes
as digits only.

## 3. Rules by field type

| Type | Valid when | Corrected only when | Otherwise |
|---|---|---|---|
| `iban` | country layout (22 countries from the SWIFT registry) + mod-97 checksum | one look-alike reading per position class passes the checksum | `checksum_failed`, `wrong_length`, `ambiguous`; unknown countries: checksum only, never corrected |
| `container_number` | 4 letters (4th U/J/Z) + 6 digits + ISO 6346 check digit | one look-alike reading passes the check digit | `checksum_failed`, `bad_format` |
| `amount`, `measure` | a number under the known convention (or under every convention giving the same value); optional currency (ISO 4217 or symbol) / unit | unique separator repair, at most 2 edits, **line not flagged** | `ambiguous`, `wrong_decimals`, `repair_needs_review`, `bad_characters` (look-alike reading as suggestion) |
| `count` | an integer | as above | `not_an_integer`, ... |
| `date` | a real calendar date in one of the accepted forms | never | `not_a_date`, `ambiguous`, `bad_characters` (suggestion) |
| `currency` | ISO 4217 code or `$ € £ ¥` | never | `unknown_currency` (look-alike suggestion if it is a real code) |
| `swift` | 6 letters + 2 (+3) alphanumerics | never | `bad_format` (suggestion) |
| `hs_code` | 6, 8 or 10 digits (dots/spaces are formatting) | never | `wrong_length`, `bad_characters` (suggestion) |
| `identifier` | no inner whitespace; characters are never changed | spaces next to `-` or `/` removed | `unexpected_whitespace` |

Number repairs (see `numbers.py`): a separator swapped (`.`↔`,`), a space next to a separator deleted, a space between
digits read as a separator (never deleted, so a stray number cannot be merged into the value). A missing separator is
never inserted.

## 4. The two limits, and the evidence behind them

Both limits were set on the **validation split** only (dev, layout families 1–3), from the wrong critical values the
OCR produced there:

| Repair | Correct | Wrong | Decision |
|---|---|---|---|
| Look-alike, checksum-confirmed (IBAN, container) | 23 | 0 | applied |
| Spaces next to `-` in identifiers | 23 | 0 | applied |
| Separator repair, line not flagged | 49 | 2 | applied |
| Separator repair, line flagged `low_confidence` | 70 | 10 | **suggestion only** |
| Look-alike letter→digit in numbers (no checksum) | 3 | 4 | **suggestion only** (also for HS codes and dates) |

## 5. Measured effect (synthetic data)

The evaluation runs the validator on every critical value the OCR transcribed, with its field type and the line's flag.
"Convention known" = `decimal_separator='.'`, `decimals=2` for money.

| | Validation split | Test split (held out, scored once) |
|---|---|---|
| Critical values correct, raw OCR | 89.46% (8,294 / 9,271) | 84.29% (7,900 / 9,372) |
| Correct after validation, convention known | **91.24%** (8,459 / 9,271) | **88.72%** (8,315 / 9,372) |
| Correct after validation, no hints | 84.18% | 82.90% |
| Wrong values with no warning at all (raw: not flagged) | 142 of 585 | 391 of 1,026 |
| ... neither flagged nor rejected after validation | **34 of 585** | **61 of 1,026** |
| Wrong corrections | 2 | **10** |
| Correct values rejected (convention known) | 0 | 0 |
| Values sent to review | 2.9% | 4.6% |

Reading the table:

- The main gain is safety: wrong values that reach the next system with no warning drop by about 85% on the test split.
- Without the number convention, quantities like `3,529` are ambiguous (3529 or 3.529), so 603–724 correct values are
  rejected. Pass the convention.
- **Wrong corrections on the test split (10).** 7 are identifiers on flagged lines whose digits were also misread
  (`PO- 2626-3915` → `PO-2626-3915`, truth `PO-2026-3915`); 3 are number repairs on unflagged lines with a misread
  digit (`301, 704.58`). The validation split showed 0 identifier errors of this kind, so the rule was kept; extending
  the "no repair on flagged lines" limit to identifiers would have prevented all 7, but that would be tuning on the
  test split and needs a fresh test set to confirm (open item).
- Remaining silent errors are wrong digits in a well-formed value (`842,139.63` read as `642,199.63`), which only a
  cross-check outside the OCR (e.g. line items vs total) can catch.

All figures are synthetic. They are not real-world accuracy figures.

## 6. Review decisions (v0.8)

`validate()` says whether a value is well formed. It does not say whether the value may be used. For that, call
`review()` / `review_block_value()`: they combine the validation result with the OCR evidence (line confidence,
line and page flags) and return **accepted / needs_review / rejected**, keeping the raw value, extracted value,
validation status, every reason, confidence and source box. A `corrected` result is never accepted; it becomes a
candidate in a `needs_review` decision. See `docs/REVIEW_DECISIONS.md`.

`Result.accepted` is unchanged (true for `valid` and `corrected`) so existing callers keep working; new code should
use `review()`.

# Changes from v0.5 to v0.6 — field validation for critical values

**The OCR did not change.** The OCR response, schema, handoff interface, engine, preprocessing, quality flags and
`low_confidence` rule are identical to v0.3–v0.5. Raw OCR figures are unchanged.

## New

| What | Where |
|---|---|
| `globiq_ocr.field_validation`: field-type validation of extracted values for the NLP side: IBAN (22 country layouts + mod 97), container number (ISO 6346), SWIFT, ISO 4217 currency, dates, amounts / counts / measures, HS codes, identifiers | `src/globiq_ocr/field_validation/` |
| Evaluation of the validator on OCR output: one outcome per critical value and scenario (no hints / convention known): accepted, format-equivalent, fixed, wrong correction, silent error, caught, false rejection, missing, not visible | `evaluation/validation_eval.py`, hook in `evaluation/fields.py` |
| Report section "Critical field validation" and an overall row "Critical accuracy after field validation" | `evaluation/report_model.py` |
| Documentation for the consumer: API, rules per type, evidence for the limits, measured effect | `docs/FIELD_VALIDATION.md` |

## Policy

- Look-alike characters are corrected only where a checksum confirms the reading and exactly one candidate passes.
  Elsewhere the look-alike reading is returned as a suggestion and never applied. No global character replacement.
- Separator repairs in numbers are applied only if the OCR line was not flagged `low_confidence`.
- Both limits were set on the validation split; the test split was scored once afterwards.

## Results (synthetic)

Critical values correct: validation 89.46% → 91.24%; test 84.29% → 88.72% (convention known). Wrong values with no
warning at all on the test split: 391 → 61 of 1,026. Wrong corrections on the test split: 10 (validation: 2).
Details and limits: `docs/FIELD_VALIDATION.md` section 5.

## Tests

194 tests (143 in v0.5; 51 new): validator rules per field type with hand-worked examples (including the IBAN whose
bank code really contains `O` and `I`), agreement with the generator's checksums, the suggestion-only and flag rules,
and the evaluation outcomes and rates.

## Open

- Extend "no repair on flagged lines" to identifier whitespace repairs (would have prevented 7 of the 10 wrong
  corrections on test; needs a fresh test set to confirm, since the evidence came from the test split).
- Agree the API with Ragab: field type names, `low_confidence` input, and how `invalid` values are routed to review.

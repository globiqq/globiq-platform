"""Evaluation of the field validator (globiq_ocr.field_validation) on OCR output.

For every critical field value the OCR transcribed (fields.py locates it in its line), the validator is run with the
field's type and the line's low_confidence flag, as Ragab's side would after extracting the field. Two scenarios:
  no_hints    only the field type is known
  convention  the document's number convention is also known: '.' as decimal separator, 2 decimals for money.
              The NLP side can infer it from the document's other amounts; the synthetic documents use it throughout.

Outcome per value and scenario (exactly one):
  accepted_correct   OCR was exact and the validator accepted it
  format_equivalent  OCR differed in format only and the validator's canonical value equals the reference
                     (e.g. '8911 46 92' for '8911.46.92', '25 jul 2026' for '25 Jul 2026')
  fixed              OCR was wrong and the validator's correction equals the reference
  wrong_correction   the validator corrected to a value that differs from the reference
  silent_error       OCR was wrong and the validator accepted it unchanged
  caught             OCR was wrong and the validator rejected it (needs review)
  false_rejection    the validator rejects the reference value itself (a false alarm in production)
  missing            no OCR line covers the value
  not_visible        the value is under a stamp or cut by the page edge
`undetected` additionally counts wrong values that were neither flagged low_confidence nor rejected.
"""
from __future__ import annotations

from ..field_validation import validate
from .fields import base_name
from .trade_fields import FIELDS

# field name -> validator type, derived from the kind each field has in the field dictionary (trade_fields.py),
# so every critical field is covered. 'number' fields may be fractional (cbm, or a quantity in kg), so they are
# measures; only package_count is a count by definition (packages are whole).
KIND_TYPE = {"code": "identifier", "iban": "iban", "swift": "swift", "container": "container_number", "hs": "hs_code",
             "amount": "amount", "number": "measure", "weight": "measure", "date": "date", "currency": "currency"}
VALIDATOR_TYPE = {name: KIND_TYPE[f.kind] for name, f in FIELDS.items() if f.kind in KIND_TYPE}
VALIDATOR_TYPE.update({"package_count": "count", "item_code": "identifier", "amount": "amount"})  # + table columns
SCENARIOS = {
    "no_hints": {},
    "convention": {"decimal_separator": ".", "money_decimals": 2},
}
OUTCOMES = ("accepted_correct", "format_equivalent", "fixed", "wrong_correction", "silent_error", "caught",
            "false_rejection", "missing", "not_visible")


def _kwargs(vtype: str, scenario: str) -> dict:
    s = SCENARIOS[scenario]
    kw = {}
    if vtype in ("amount", "count", "measure") and "decimal_separator" in s:
        kw["decimal_separator"] = s["decimal_separator"]
    if vtype == "amount" and "money_decimals" in s:
        kw["decimals"] = s["money_decimals"]
    return kw


def outcome(name: str, ref: str, got: str | None, flagged: bool | None, visible: bool = True) -> dict[str, str]:
    """Outcome of validating `got` (OCR text of the value; None = missing) per scenario."""
    vtype = VALIDATOR_TYPE.get(base_name(name))
    if vtype is None:
        raise KeyError(f"no validator type for field {name!r}")
    out = {}
    for sc in SCENARIOS:
        if not visible:
            out[sc] = "not_visible"
            continue
        kw = _kwargs(vtype, sc)
        truth = validate(vtype, ref, **kw)
        if not truth.accepted:
            out[sc] = "false_rejection"
            continue
        if got is None:
            out[sc] = "missing"
            continue
        r = validate(vtype, got, low_confidence=bool(flagged), **kw)
        exact = " ".join(got.split()) == " ".join(ref.split())
        if not r.accepted:
            out[sc] = "false_rejection" if exact else "caught"
        elif r.value == truth.value:
            out[sc] = "accepted_correct" if exact else ("fixed" if r.status == "corrected" else "format_equivalent")
        else:
            out[sc] = "wrong_correction" if r.status == "corrected" else "silent_error"
    return out


def empty() -> dict:
    return {sc: {**{k: 0 for k in OUTCOMES}, "undetected": 0, "wrong_with_line": 0} for sc in SCENARIOS}


def record(counts: dict, outcomes: dict[str, str], ocr_wrong: bool, flagged: bool | None) -> None:
    for sc, oc in outcomes.items():
        c = counts[sc]
        c[oc] += 1
        if ocr_wrong and oc not in ("missing", "not_visible", "false_rejection"):
            c["wrong_with_line"] += 1
            if oc in ("silent_error", "wrong_correction") and not flagged:
                c["undetected"] += 1


def add(a: dict, b: dict) -> None:
    for sc in a:
        for k in a[sc]:
            a[sc][k] += b.get(sc, {}).get(k, 0)


def _frac(n, of):
    return {"n": n, "of": of, "rate": round(n / of, 4) if of else None}


def finish(counts: dict, n: int) -> dict:
    out = {}
    for sc, c in counts.items():
        correct = c["accepted_correct"] + c["format_equivalent"] + c["fixed"]
        silent = c["silent_error"] + c["wrong_correction"]
        with_line = n - c["missing"] - c["not_visible"]
        out[sc] = {**c, "n": n,
                   "accuracy": _frac(correct, n),
                   "silent_wrong": _frac(silent, correct + silent),
                   "review": _frac(c["caught"] + c["false_rejection"], with_line),
                   "undetected_errors": _frac(c["undetected"], c["wrong_with_line"])}
    return out

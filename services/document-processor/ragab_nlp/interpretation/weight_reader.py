"""Stage 05 - reading a TOTAL weight and converting it to kilograms. Pure functions, no I/O.

Policy (owner decision of 2026-11-20 and Q1, guide section 2): canonical unit kg. The raw value and raw unit are always kept.
  kg                               -> factor 1 (INT-W1)
  explicit 'metric ton' / 'tonne'  -> factor 1000, the wording is recorded as the evidence for the unit's meaning (INT-W2)
  bare 't', 'ton', 'tons'          -> ambiguous (short ton or long ton), no conversion (INT-W3)
  no unit                          -> ambiguous, never defaults to kg (INT-W4)
  g, lb, oz ... or an unknown unit -> unsupported: no conversion, raw kept, reason recorded (INT-W5; the unit table is not extended without approval, OI-07)
Net weight, gross weight and item-level weight columns are NOT Total Weight: the stage marks them unsupported (INT-W6) and does not call this module.

read_total_weight(raw, tables, context) -> dict(status, kg_value, raw_value_number, raw_unit, factor, rule, reason, evidence_for_unit, alternatives, assumptions)
"""
import re
import unicodedata
from decimal import Decimal

from number_reader import read_number


def _fold(text):
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return " ".join(t.lower().replace(".", " ").split())


def _res(status, rule, reason, kg=None, number=None, unit=None, factor=None, evidence=None, alternatives=None, assumptions=None):
    return {"status": status, "kg_value": kg, "number": number, "raw_unit": unit, "factor": factor, "rule": rule, "reason": reason,
            "evidence_for_unit": evidence, "alternatives": alternatives or [], "assumptions": assumptions or []}


def read_total_weight(raw, tables, context=None):
    num = read_number(raw, context)
    unit = num["rest"] or None
    if num["status"] == "unsupported":
        return _res("unsupported", num["rule"], num["reason"], unit=unit)
    if num["status"] == "ambiguous":
        return _res("ambiguous", num["rule"], num["reason"], unit=unit, alternatives=num["alternatives"])
    folded = _fold(num["rest"])
    if not folded:
        return _res("ambiguous", "INT-W4", "no unit is printed: kg is never assumed", number=num["value"], unit=None)
    if folded in tables["kg"]:
        return _res("interpreted", "INT-W1", "unit kg", kg=num["value"], number=num["value"], unit=num["rest"], factor="1", assumptions=num["assumptions"])
    if folded in tables["metric_tonne_explicit"]:
        kg = format(Decimal(num["value"]) * Decimal(tables["factor_to_kg"]["metric_tonne"]), "f")
        return _res("interpreted", "INT-W2", "explicit metric-tonne wording", kg=kg, number=num["value"], unit=num["rest"], factor=tables["factor_to_kg"]["metric_tonne"],
                    evidence=f"the document prints '{num['rest']}'", assumptions=num["assumptions"])
    if folded in tables["ambiguous_bare"]:
        return _res("ambiguous", "INT-W3", f"'{num['rest']}' alone may be a short ton, a long ton or a metric tonne: not converted", number=num["value"], unit=num["rest"])
    if folded in tables["recognised_but_unsupported"]:
        return _res("unsupported", "INT-W5", f"unit '{num['rest']}' is outside the approved table (kg and an explicitly worded metric tonne): not converted", number=num["value"], unit=num["rest"])
    return _res("unsupported", "INT-W5", f"unknown unit '{num['rest']}': not converted", number=num["value"], unit=num["rest"])

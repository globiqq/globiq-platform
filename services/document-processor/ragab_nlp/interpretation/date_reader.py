"""Stage 05 - reading a date from its printed text. Pure functions, no I/O.

Policy (owner decision Q3, guide rule N7):
  * year-first (2023-08-07) and explicit month-name dates (5 Mar 2025, 1 janvier 2025) are interpreted when they are valid calendar dates;
  * a numeric day/month date (02/12/2025, 09.08.2024) keeps BOTH readings and is `ambiguous` unless
      - only one reading is a valid date (13/02/2025), or both readings give the same date (05/05/2025), or
      - another numeric date of the SAME SHAPE (same separator) in the same document allows exactly one order (02/23/2025 -> month/day);
  * the language, country or locale of the document is NEVER used to choose an order;
  * a date that is not valid under any reading is `invalid`.

read_date(raw, context) -> dict(status, value (ISO 'YYYY-MM-DD' or None), rule, reason, alternatives, order, assumptions)
context: {"/": "dmy" | "mdy" | "conflict", ".": ..., "-": ...} built by document_date_context().
"""
import re
import unicodedata
from datetime import date

NUMERIC = re.compile(r"^(\d{1,2})([./-])(\d{1,2})\2(\d{4})$")
YEAR_FIRST = re.compile(r"^(\d{4})([./-])(\d{1,2})\2(\d{1,2})$")
DAY_MONTH_NAME = re.compile(r"^(\d{1,2})(?:st|nd|rd|th|er)?\.?\s+([a-z]+)\.?,?\s+(\d{4})$")
MONTH_NAME_DAY = re.compile(r"^([a-z]+)\.?\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(\d{4})$")


def _fold(text):
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return " ".join(t.lower().split())


def _valid(y, m, d):
    try:
        return date(y, m, d).isoformat()
    except ValueError:
        return None


def _res(status, value=None, rule="INT-D1", reason=None, alternatives=None, order=None, assumptions=None):
    return {"status": status, "value": value, "rule": rule, "reason": reason, "alternatives": alternatives or [], "order": order, "assumptions": assumptions or []}


def numeric_readings(a, b, y):
    """{'dmy': iso|None, 'mdy': iso|None} for the numeric date a?b?y."""
    return {"dmy": _valid(y, b, a), "mdy": _valid(y, a, b)}


def read_date(raw, context=None, month_names=None):
    s = _fold(raw)
    m = YEAR_FIRST.match(s)
    if m:
        y, sep, mo, d = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
        iso = _valid(y, mo, d)
        if not iso:
            return _res("invalid", rule="INT-D4", reason=f"{y:04d}-{mo:02d}-{d:02d} is not a valid calendar date")
        return _res("interpreted", iso, "INT-D1", "year-first date: the order is fixed (year, month, day)", order="ymd")
    m = DAY_MONTH_NAME.match(s)
    parts = None
    if m:
        parts = (int(m.group(1)), m.group(2), int(m.group(3)))
    else:
        m = MONTH_NAME_DAY.match(s)
        if m:
            parts = (int(m.group(2)), m.group(1), int(m.group(3)))
    if parts:
        d, name, y = parts
        mo = (month_names or {}).get(name)
        if mo is None:
            return _res("unsupported", rule="INT-A4", reason=f"'{name}' is not a supported month name")
        iso = _valid(y, mo, d)
        if not iso:
            return _res("invalid", rule="INT-D4", reason=f"{d} {name} {y} is not a valid calendar date")
        return _res("interpreted", iso, "INT-D1", "explicit month name: the order cannot be mistaken", order="named_month")
    m = NUMERIC.match(s)
    if not m:
        return _res("unsupported", rule="INT-A4", reason="date layout without an approved rule (for example a 2-digit year, a range or a period)")
    a, sep, b, y = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
    cand = numeric_readings(a, b, y)
    valid = {k: v for k, v in cand.items() if v}
    if not valid:
        return _res("invalid", rule="INT-D4", reason=f"{m.group(0)} is not a valid calendar date as day/month or as month/day")
    if len(set(valid.values())) == 1:
        order = "dmy" if "dmy" in valid and len(valid) == 1 else ("mdy" if len(valid) == 1 else "dmy=mdy")
        why = "only one order gives a valid date" if len(valid) == 1 else "both orders give the same date"
        return _res("interpreted", next(iter(valid.values())), "INT-D1", why, order=order)
    ctx = (context or {}).get(sep)
    if ctx in ("dmy", "mdy"):
        return _res("interpreted", valid[ctx], "INT-D2", f"another date written with '{sep}' in this document allows only {'day/month' if ctx == 'dmy' else 'month/day'}",
                    order=ctx, assumptions=[f"order {ctx} taken from the unambiguous '{sep}' dates of the same document"])
    why = "other dates of this document disagree on the order" if ctx == "conflict" else "no other date of this document settles the order"
    return _res("ambiguous", None, "INT-D3", f"{m.group(0)} can be {valid['dmy']} (day/month) or {valid['mdy']} (month/day); {why}",
                alternatives=[valid["dmy"], valid["mdy"]])


def document_date_context(raw_dates):
    """Order evidence of one document, per separator: 'dmy' | 'mdy' | 'conflict' (absent = no evidence)."""
    votes = {}
    for raw in raw_dates:
        m = NUMERIC.match(_fold(raw))
        if not m:
            continue
        a, sep, b, y = int(m.group(1)), m.group(2), int(m.group(3)), int(m.group(4))
        valid = {k: v for k, v in numeric_readings(a, b, y).items() if v}
        if len(valid) == 1:
            votes.setdefault(sep, set()).add(next(iter(valid)))
    return {sep: (next(iter(v)) if len(v) == 1 else "conflict") for sep, v in votes.items()}

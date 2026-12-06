"""Numeric field types: amount (money), count (integer), measure (number with an optional unit).

Grammar of a number under one convention (decimal separator d, grouping separator g):
    integer part  = 1-3 digits followed by one or more "g + 3 digits" groups, or plain digits
    decimal part  = optional "d + digits"
Without a known convention both (d, g) = ('.', ',') and (',', '.') are tried; a value is accepted only if every
valid reading gives the same number.

Repairs, each costing one edit, at most two edits, smallest cost first, accepted only if all readings at that cost
agree on one number:
  - a separator replaced by the other one ('.' <-> ',')
  - a space next to a separator deleted ('608, 422.56')
  - a space between two digits read as a separator ('.' or ','), never deleted: deleting it could merge a stray
    number into the value ('88,157.25 95')
Repairs are not applied when the caller says the OCR line was flagged low_confidence: the repaired reading is then
returned as a suggestion (reason repair_needs_review). On the validation split, repairs on flagged lines were wrong
10 times out of 80, on unflagged lines 2 out of 51.
Letters in digit positions (O for 0, S for 5, ...) are never corrected, because nothing confirms the reading ('SS'
was 50, 'S11' was 811); the look-alike reading is returned as a suggestion. A missing separator is never inserted:
'5141' for 51.41 cannot be told apart from 5,141.
"""
from __future__ import annotations

import itertools
import re

from .checks import CORRECTED, CURRENCY_SYMBOLS, DIGIT_FOR, INVALID, ISO4217, VALID, Result

UNITS = {"kg": "kg", "kgs": "kg", "g": "g", "t": "t", "mt": "t", "lb": "lb", "lbs": "lb", "cbm": "cbm", "m3": "m3",
         "m³": "m3", "l": "l", "ltr": "l"}
CONVENTIONS = {".": (".", ","), ",": (",", ".")}  # decimal separator -> (decimal, grouping)
MAX_EDITS = 2


def _parse(s: str, dec: str, grp: str):
    m = re.fullmatch(rf"(\d{{1,3}}(?:{re.escape(grp)}\d{{3}})+|\d+)(?:{re.escape(dec)}(\d+))?", s)
    if not m:
        return None
    return (m.group(1).replace(grp, "").lstrip("0") or "0"), (m.group(2) or "")


def _segments(core: str):
    return re.findall(r"\d+|\s+|[.,]|.", core)


def _variants(core: str):
    """(cost, candidate string) for every repair combination up to MAX_EDITS."""
    segs = _segments(core)
    opts = []
    for i, s in enumerate(segs):
        if s.isspace():
            near_sep = (i > 0 and segs[i - 1] in ".,") or (i + 1 < len(segs) and segs[i + 1] in ".,")
            opts.append([("", 1)] if near_sep else [(".", 1), (",", 1)])
        elif s in ".,":
            opts.append([(s, 0), ("," if s == "." else ".", 1)])
        else:
            opts.append([(s, 0)])
    if sum(len(o) > 1 for o in opts) > 10:
        return
    for combo in itertools.product(*opts):
        cost = sum(c for _, c in combo)
        if cost <= MAX_EDITS:
            yield cost, "".join(t for t, _ in combo)


def _split_affixes(s: str, kind: str):
    """Leading/trailing currency (amount) or unit (measure). Returns (prefix, core, suffix) or a reason string."""
    pre = suf = None
    m = re.match(r"^([A-Z]{3}|[$€£¥])\s*(?=\S)", s)
    if m and kind == "amount" and (m.group(1) in ISO4217 or m.group(1) in CURRENCY_SYMBOLS):
        pre, s = m.group(1), s[m.end():]
    m = re.search(r"(?<=\S)\s*([A-Za-z³3]{1,4}|[$€£¥])$", s) if kind != "count" else None
    if m:
        tok = m.group(1)
        if kind == "amount" and (tok in ISO4217 or tok in CURRENCY_SYMBOLS) and pre is None:
            pre, s = tok, s[:m.start()]
        elif kind == "measure" and tok.lower() in UNITS:
            suf, s = UNITS[tok.lower()], s[:m.start()]
    for tok in s.split():
        if re.fullmatch(r"[A-Za-z]{2,}", tok) and not all(c in DIGIT_FOR for c in tok):
            return "bad_format"
    return pre, s.strip(), suf


def validate_number(kind: str, text: str, decimal_separator: str | None = None, decimals: int | None = None,
                    low_confidence: bool = False) -> Result:
    if kind not in ("amount", "count", "measure"):
        raise ValueError(kind)
    raw = re.sub(r"\s+", " ", (text or "").strip())
    if not raw:
        return Result(kind, INVALID, text, reason="empty")
    split = _split_affixes(raw, kind)
    if isinstance(split, str):
        return Result(kind, INVALID, text, reason=split)
    pre, core, suf = split
    if any(not (c.isdigit() or c in ".," or c.isspace()) for c in core):
        if all(c.isdigit() or c in ".," or c.isspace() or c in DIGIT_FOR for c in core):
            mapped = "".join(DIGIT_FOR.get(c, c) for c in core)
            sugg = _read(kind, mapped, pre, suf, decimal_separator, decimals)
            cands = (sugg[1],) if sugg and sugg[0] == "ok" and sugg[2] == 0 else ()
            return Result(kind, INVALID, text, reason="bad_characters", candidates=cands)
        return Result(kind, INVALID, text, reason="bad_characters")
    if not any(c.isdigit() for c in core):
        return Result(kind, INVALID, text, reason="bad_format")
    res = _read(kind, core, pre, suf, decimal_separator, decimals)
    if res[0] != "ok":
        return Result(kind, INVALID, text, reason=res[1], candidates=res[2] if len(res) > 2 else ())
    _, value, cost = res
    if cost == 0:
        return Result(kind, VALID, text, value=value)
    if low_confidence:
        return Result(kind, INVALID, text, reason="repair_needs_review", candidates=(value,))
    return Result(kind, CORRECTED, text, value=value, reason="separator_repaired",
                  changes=(f"{cost} separator repair(s)",))


def _read(kind, core, pre, suf, decimal_separator, decimals):
    """('ok', value, cost) for the unique reading at the lowest repair cost, else ('invalid', reason[, candidates])."""
    convs = [CONVENTIONS[decimal_separator]] if decimal_separator else list(CONVENTIONS.values())
    want_dec = 0 if kind == "count" else decimals
    by_cost: dict[int, set] = {}
    near_miss = None
    for cost, cand in _variants(core):
        for dec, grp in convs:
            p = _parse(cand, dec, grp)
            if p is None:
                continue
            ip, dp = p
            if want_dec is not None and len(dp) != want_dec:
                near_miss = near_miss or ("not_an_integer" if kind == "count" else "wrong_decimals")
                continue
            by_cost.setdefault(cost, set()).add(ip + ("." + dp if dp else ""))
    if not by_cost:
        return ("invalid", near_miss or "bad_format")
    cost = min(by_cost)
    values = sorted(by_cost[cost])
    if len(values) > 1:
        return ("invalid", "ambiguous", tuple(_fmt(v, pre, suf) for v in values))
    return ("ok", _fmt(values[0], pre, suf), cost)


def _fmt(num: str, pre: str | None, suf: str | None) -> str:
    out = num
    if pre:
        out = f"{pre} {out}"
    if suf:
        out = f"{out} {suf}"
    return out

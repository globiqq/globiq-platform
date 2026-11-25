"""Date field type. Output is ISO 8601 (YYYY-MM-DD).

Accepted forms: '25 Jul 2026', '25 July 2026', 'Jul 25, 2026', '2026-07-25', '25/07/2026', '25.07.2026'
(month names in English, any case). Letters in the day and year positions are mapped to digits by the look-alike
table only to suggest a reading (status invalid), never applied; month names are never guessed. A numeric date such as 05/07/2026 is ambiguous unless `date_order` ('DMY' or
'MDY') is given; it is accepted when only one order gives a real calendar date.
"""
from __future__ import annotations

import datetime as dt
import re

from .checks import INVALID, VALID, Result, position_options

MONTHS = {m.lower(): i for i, m in enumerate(
    ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"], 1)}
MONTHS.update({m.lower(): i for i, m in enumerate(
    ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November",
     "December"], 1)})
MONTHS["sept"] = 9

_PATTERNS = [
    r"(?P<d>\w{1,2})\s+(?P<m>[A-Za-z]{3,9})\.?,?\s+(?P<y>\w{4})",
    r"(?P<m>[A-Za-z]{3,9})\.?\s+(?P<d>\w{1,2}),?\s+(?P<y>\w{4})",
    r"(?P<y>\w{4})-(?P<mn>\w{1,2})-(?P<d>\w{1,2})",
    r"(?P<a>\w{1,2})[/.](?P<b>\w{1,2})[/.](?P<y>\w{4})",
]


def _digits(tok: str):
    opts = [position_options(c, "D") for c in tok]
    if any(o is None for o in opts):
        return None
    return "".join(o[0] for o in opts)


def _date(y: str, m: int, d: str):
    try:
        return dt.date(int(y), m, int(d))
    except ValueError:
        return None


def validate_date(text: str, date_order: str | None = None) -> Result:
    raw = re.sub(r"\s+", " ", (text or "").strip())
    if not raw:
        return Result("date", INVALID, text, reason="empty")
    for pat in _PATTERNS:
        m = re.fullmatch(pat, raw)
        if not m:
            continue
        g = m.groupdict()
        nums = {k: _digits(v) for k, v in g.items() if k in ("d", "y", "a", "b", "mn") and v is not None}
        if any(v is None for v in nums.values()):
            return Result("date", INVALID, text, reason="bad_format")
        fixed = any(nums[k] != g[k] for k in nums)
        if "m" in g and g["m"] is not None:
            month = MONTHS.get(g["m"].lower())
            if month is None:
                return Result("date", INVALID, text, reason="bad_format")
            readings = {_date(nums["y"], month, nums["d"])}
        elif "mn" in g and g["mn"] is not None:
            readings = {_date(nums["y"], int(nums["mn"]), nums["d"]) if 1 <= int(nums["mn"]) <= 12 else None}
        else:
            a, b = nums["a"], nums["b"]
            orders = {"DMY": (b, a), "MDY": (a, b)}
            use = [orders[date_order]] if date_order else list(orders.values())
            readings = {_date(nums["y"], int(mm), dd) if 1 <= int(mm) <= 12 else None for mm, dd in use}
        readings.discard(None)
        if not readings:
            return Result("date", INVALID, text, reason="not_a_date")
        if len(readings) > 1:
            return Result("date", INVALID, text, reason="ambiguous",
                          candidates=tuple(sorted(r.isoformat() for r in readings)))
        value = readings.pop().isoformat()
        if fixed:  # letters in day/year positions: suggested only
            return Result("date", INVALID, text, reason="bad_characters", candidates=(value,))
        return Result("date", VALID, text, value=value)
    return Result("date", INVALID, text, reason="bad_format")

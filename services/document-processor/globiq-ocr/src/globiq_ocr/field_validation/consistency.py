"""Cross-field arithmetic checks for invoice-style documents (v0.9).

A value misread into another well-formed value ('5,571' -> '5,971') passes every format check. Values that must agree
with each other can still catch it:

    line_item_checks   quantity x unit price = amount, per line, to the amount's printed precision (+/- one unit in the
                       last place for rounding)
    total_check        sum of the line amounts = the printed total

A mismatch shows that at least one value is wrong, not which one, so every value of a failing line gets the reason
(line_arithmetic_mismatch); a failing total gets total_mismatch. Lines with a missing, unreadable or ambiguous value
are not checked. Nothing is recomputed into a value. Pass the reasons to review() as
FieldContext(consistency_reasons=...). Real documents can break these rules legitimately (line discounts, tax or
freight in the total): those values then go to review, which is the safe side.

Not included: package / weight / volume column totals. In the synthetic documents of this project those printed
totals are random, so a column-total check cannot be evaluated here.
"""
from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

from .checks import VALID
from .numbers import validate_number

LINE_FIELDS = ("quantity", "unit_price", "amount")
NO_REASONS = ()


def _number(kind: str, text, decimal_separator, decimals=None) -> tuple[Decimal, int] | None:
    """(value, decimals) of a number exactly as read, or None when not one unambiguous valid number."""
    if text is None:
        return None
    r = validate_number(kind, str(text), decimal_separator=decimal_separator, decimals=decimals)
    if r.status != VALID or not r.value:
        return None
    num = next(t for t in r.value.split() if any(c.isdigit() for c in t))
    return Decimal(num), (len(num.split(".", 1)[1]) if "." in num else 0)


def _agrees(expected: Decimal, printed: Decimal, places: int) -> bool:
    unit = Decimal(1).scaleb(-places)
    return abs(expected.quantize(unit, rounding=ROUND_HALF_UP) - printed) <= unit


def line_item_checks(items: list[dict], *, decimal_separator: str | None = None,
                     money_decimals: int | None = None) -> list[dict[str, tuple[str, ...]]]:
    """items: dicts with 'quantity', 'unit_price', 'amount' as read (or None). Returns reasons per field per line."""
    out = []
    for it in items:
        q = _number("measure", it.get("quantity"), decimal_separator)
        p = _number("amount", it.get("unit_price"), decimal_separator)
        a = _number("amount", it.get("amount"), decimal_separator, money_decimals)
        bad = q is not None and p is not None and a is not None and not _agrees(q[0] * p[0], a[0], a[1])
        out.append({k: ("line_arithmetic_mismatch",) if bad else NO_REASONS for k in LINE_FIELDS})
    return out


def total_check(amounts: list, total, *, decimal_separator: str | None = None,
                money_decimals: int | None = None) -> tuple[str, ...]:
    """Reasons for the total: () when it agrees or cannot be checked."""
    t = _number("amount", total, decimal_separator, money_decimals)
    parts = [_number("amount", a, decimal_separator, money_decimals) for a in amounts]
    if t is None or not parts or any(x is None for x in parts):
        return NO_REASONS
    places = max([t[1]] + [x[1] for x in parts])
    return NO_REASONS if _agrees(sum(x[0] for x in parts), t[0], places) else ("total_mismatch",)

"""Document and column context for number fields (v0.9).

A value read on its own can be well formed and still wrong: '168' for a printed '1.68' is a valid number. The NLP side
knows more than one line: the other values of the same column, the same field type elsewhere in the document, or a
declared format. This module turns that context into an expected number precision and a review reason. It never
changes a value and never guesses a missing separator: context is supporting evidence, not proof, so a mismatch
with the column or the document leads to needs_review, and only a format the caller declares can make a value
invalid.

    explicit   decimals / expected_format given by the caller        -> mismatch: invalid (rejected), as in v0.6-v0.8
    column     >= MIN_SUPPORT other values of the column agree       -> mismatch: needs_review
    document   used when the column has too few readable values      -> mismatch: needs_review
    unknown    no consistent evidence; for a measure with a unit (from the value or the context: m3, kg, ...), a
               value with no decimal part needs review (decimal_convention_unknown): it may have lost its decimal
               point, and magnitude cannot tell. Unit-less measures (quantities) are not held to this rule.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, fields

from .checks import VALID

MIN_SUPPORT = 2        # other values that must share the precision before it counts as the column's convention
MIN_AGREEMENT = 0.75   # share of the readable values that must share it (one odd value in four is tolerated)
UNIT_ALIASES = {"cbm": "m3"}
_ALIASES = {"column_context": "column_values", "document_context": "document_values"}


@dataclass(frozen=True)
class FieldContext:
    unit: str | None = None
    decimals: int | None = None
    expected_format: str | None = None
    column_values: tuple = ()
    document_values: tuple = ()
    consistency_reasons: tuple = ()   # from consistency.py (cross-field arithmetic); each one means needs_review

    @classmethod
    def coerce(cls, ctx) -> "FieldContext | None":
        if ctx is None or isinstance(ctx, cls):
            return ctx
        if not isinstance(ctx, dict):
            raise TypeError("context must be a FieldContext or a dict")
        known = {f.name for f in fields(cls)}
        out = {}
        for k, v in ctx.items():
            k = _ALIASES.get(k, k)
            if k not in known:
                raise ValueError(f"unknown context key {k!r}")
            out[k] = tuple(v) if k in ("column_values", "document_values", "consistency_reasons") else v
        return cls(**out)


def norm_unit(unit: str | None) -> str | None:
    if not unit:
        return None
    u = unit.lower()
    return UNIT_ALIASES.get(u, u)


def shape_of_value(value: str) -> tuple[int, str | None]:
    """(decimals, unit) of a canonical value from validate(): '1.54 m3', 'USD 1234.56', '154'."""
    m = re.search(r"(\d+)(?:\.(\d+))?", value)
    tail = value[m.end():].strip() if m else ""
    return (len(m.group(2)) if m and m.group(2) else 0), norm_unit(tail or None)


def shape(kind: str, text: str, decimal_separator: str | None) -> tuple[int, str | None] | None:
    """(decimals, unit) of a number exactly as read, or None when it is not one unambiguous valid number."""
    from .numbers import validate_number
    try:
        r = validate_number(kind, str(text), decimal_separator=decimal_separator)
    except ValueError:
        return None
    return shape_of_value(r.value) if r.status == VALID and r.value else None


def convention(kind: str, values, unit: str | None, decimal_separator: str | None) -> dict:
    """Majority precision among `values` with a unit compatible with `unit`."""
    shapes = [s for s in (shape(kind, v, decimal_separator) for v in values) if s is not None]
    if unit is not None:
        shapes = [s for s in shapes if s[1] in (None, unit)]
    elif len({s[1] for s in shapes if s[1]}) > 1:   # bare value, column of several units: only bare values count
        shapes = [s for s in shapes if s[1] is None]
    counts: dict[int, int] = {}
    for d, _ in shapes:
        counts[d] = counts.get(d, 0) + 1
    if not counts:
        return {"decimals": None, "support": 0, "of": 0}
    d, n = max(counts.items(), key=lambda kv: (kv[1], -kv[0]))
    ok = n >= MIN_SUPPORT and n / len(shapes) >= MIN_AGREEMENT
    return {"decimals": d if ok else None, "support": n, "of": len(shapes)}


def mask_decimals(mask: str, decimal_separator: str | None) -> int | None:
    """Decimals of a format mask such as '0.00', '#,##0.000', '#,##0', 'integer'; None when not recognised."""
    m = mask.strip()
    if m.lower() == "integer":
        return 0
    point = decimal_separator or "."
    group = "," if point == "." else "."
    if not m or not re.fullmatch(rf"[#0{re.escape(group)}]*(?:{re.escape(point)}[#0]+)?", m) or "0" not in m and "#" not in m:
        return None
    return len(m.split(point, 1)[1]) if point in m else 0


def explicit_decimals(decimals: int | None, ctx: FieldContext | None, decimal_separator: str | None):
    """(decimals or None, reasons) from the caller's declarations: decimals argument, context decimals, format mask."""
    reasons = []
    declared = decimals
    if ctx is not None:
        mask = None
        if ctx.expected_format is not None:
            mask = mask_decimals(ctx.expected_format, decimal_separator)
            if mask is None:
                reasons.append("expected_format_unrecognized")
        for other in (ctx.decimals, mask):
            if other is None:
                continue
            if declared is None:
                declared = other
            elif other != declared:
                reasons.append("conflicting_expected_decimals")
    return declared, reasons


def precision_check(kind: str, value: str, ctx: FieldContext | None, decimal_separator: str | None):
    """For a value that is valid as read: (expected_format dict, reasons). Counts are never checked."""
    observed, vunit = shape_of_value(value)
    unit = vunit or norm_unit(ctx.unit if ctx else None)
    col = convention(kind, ctx.column_values if ctx else (), unit, decimal_separator)
    info = {"decimals": None, "source": "unknown", "unit": unit, "support": col["support"], "of": col["of"],
            "observed_decimals": observed}
    reasons = []
    if col["decimals"] is not None:
        info.update(decimals=col["decimals"], source="column")
        if observed != col["decimals"]:
            reasons.append("decimals_differ_from_column")
    elif col["of"] < MIN_SUPPORT and ctx is not None and ctx.document_values:
        doc = convention(kind, ctx.document_values, unit, decimal_separator)
        if doc["decimals"] is not None:
            info.update(decimals=doc["decimals"], source="document", support=doc["support"], of=doc["of"])
            if observed != doc["decimals"]:
                reasons.append("decimals_differ_from_document")
    # a unit says the caller treats this as a physical measure (volume, weight), where decimals are normal; a
    # unit-less 'measure' such as a quantity of pieces is not held to this rule
    if info["source"] == "unknown" and kind == "measure" and observed == 0 and unit is not None:
        reasons.append("decimal_convention_unknown")
    return info, reasons

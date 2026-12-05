"""Explicit, documented normalisation used ONLY to decide equality of two already-extracted values. Nothing here changes a value that is reported: findings always carry the raw value
AND the normalised comparison value. Every function is pure and deterministic.

N-TEXT  : Unicode NFKC, runs of whitespace (including line breaks) -> one space, trimmed, case-folded. Punctuation is KEPT (a legal suffix such as "Ltd" is identity evidence).
N-REF   : N-TEXT. Two references that differ only by separators (space - _ / .) are NOT equal; they are reported as a format variant for human review (never silently merged).
N-NAME  : N-TEXT. "name A is a token subset of name B" is reported as partial overlap for human review (never a match).
N-DECIMAL: Stage 05's interpreted decimal string -> decimal.Decimal; equality is exact (no tolerance, no rounding). A tolerance would need a business rule nobody has approved.
N-UNIT  : N-TEXT only. No alias table, no conversion between units, ever ("EA" and "each" are NOT equated).
N-DATE  : Stage 05's ISO date string (the document-level day/month order was decided by Interpretation); equality only.
"""
import sys

sys.dont_write_bytecode = True

import re
import unicodedata
from decimal import Decimal, InvalidOperation

_WS = re.compile(r"\s+")
_SEPARATORS = re.compile(r"[\s\-_/.]+")
_ISO_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def norm_text(value):
    if value is None:
        return None
    s = _WS.sub(" ", unicodedata.normalize("NFKC", str(value))).strip().casefold()
    return s or None


def norm_reference(value):
    return norm_text(value)


def reference_without_separators(value):
    s = norm_text(value)
    return None if s is None else _SEPARATORS.sub("", s) or None


def norm_name(value):
    return norm_text(value)


def name_tokens(value):
    s = norm_text(value)
    if s is None:
        return None
    toks = [t for t in re.split(r"[^\w&]+", s) if t]
    return set(toks) or None


def norm_decimal(value):
    """-> Decimal or None. Accepts only what Interpretation already normalised ("29898.00", "-5", "0.5"); anything else is None (never guessed)."""
    if value is None or isinstance(value, bool):
        return None
    try:
        d = Decimal(str(value).strip())
    except (InvalidOperation, ValueError):
        return None
    return d if d.is_finite() else None


def decimal_text(d):
    """Stable text for a Decimal: no exponent, trailing zeros kept as given by Interpretation but 5 == 5.0 for comparison purposes (the comparison uses the Decimal, this is display only)."""
    if d is None:
        return None
    return format(d.normalize(), "f") if d == d.to_integral_value() else format(d, "f")


def norm_unit(value):
    return norm_text(value)


def norm_date(value):
    s = None if value is None else str(value).strip()
    return s if s and _ISO_DATE.match(s) else None

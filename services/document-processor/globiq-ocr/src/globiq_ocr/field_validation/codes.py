"""Code-like field types: IBAN, container number, SWIFT/BIC, currency, HS code, generic identifier."""
from __future__ import annotations

import re

from .checks import (CORRECTED, CURRENCY_SYMBOLS, IBAN_LAYOUT, INVALID, ISO4217, LETTER_FOR, VALID, Result,
                     container_check_digit, describe_changes, expand_layout, iban_ok, position_options,
                     positional_candidates)


def _checksum_fix(ftype: str, text: str, compact: str, classes: str, ok, extra=lambda s: True) -> Result:
    """Shared flow for values with a check digit: as printed if it passes, else the unique look-alike reading."""
    if len(compact) != len(classes):
        return Result(ftype, INVALID, text, reason="wrong_length")
    up = compact.upper()
    as_printed = positional_candidates(up, classes, allow_letter_fix=False) == [up]
    if as_printed and extra(up) and ok(up):
        return Result(ftype, VALID, text, value=up)
    cands = positional_candidates(compact, classes)
    if cands is None:
        return Result(ftype, INVALID, text, reason="bad_format")
    cands = [c for c in cands if extra(c)]
    if not cands:
        return Result(ftype, INVALID, text, reason="bad_format")
    passing = [c for c in cands if ok(c)]
    if len(passing) == 1:
        return Result(ftype, CORRECTED, text, value=passing[0], reason="lookalike_checksum_confirmed",
                      changes=describe_changes(compact, passing[0]))
    if len(passing) > 1:
        return Result(ftype, INVALID, text, reason="ambiguous", candidates=tuple(passing[:5]))
    return Result(ftype, INVALID, text, reason="checksum_failed")


def validate_iban(text: str) -> Result:
    compact = re.sub(r"\s+", "", text or "")
    if not compact:
        return Result("iban", INVALID, text, reason="empty")
    if not (compact.isascii() and compact.isalnum()):
        return Result("iban", INVALID, text, reason="bad_characters")
    country = "".join(o[0] for o in (position_options(c, "L") for c in compact[:2]) if o)
    layout = IBAN_LAYOUT.get(country)
    if layout is None:  # unknown country: checksum only, never corrected
        up = compact.upper()
        if len(up) < 15 or not up[:2].isalpha() or not up[2:4].isdigit():
            return Result("iban", INVALID, text, reason="bad_format")
        return Result("iban", VALID, text, value=up) if iban_ok(up) else \
            Result("iban", INVALID, text, reason="checksum_failed")
    return _checksum_fix("iban", text, compact, "LLDD" + expand_layout(layout), iban_ok)


def validate_container(text: str) -> Result:
    compact = re.sub(r"[\s\-]+", "", text or "")
    if not compact:
        return Result("container_number", INVALID, text, reason="empty")
    return _checksum_fix("container_number", text, compact, "LLLL" + "D" * 7,
                         lambda s: container_check_digit(s[:10]) == int(s[10]),
                         extra=lambda s: s[3] in "UJZ")


def _letter_suggestions(compact: str, classes: str) -> tuple:
    """Digit->letter readings in letter positions, offered as suggestions only (nothing confirms them)."""
    if len(compact) != len(classes):
        return ()
    opts = []
    for c, k in zip(compact, classes):
        if k == "L" and c.isdigit():
            if c not in LETTER_FOR:
                return ()
            opts.append(LETTER_FOR[c])
        else:
            opts.append(c.upper())
    s = "".join(opts)
    return (s,) if s != compact.upper() else ()


def validate_swift(text: str) -> Result:
    raw = (text or "").strip()
    if not raw:
        return Result("swift", INVALID, text, reason="empty")
    if re.search(r"\s", raw):
        return Result("swift", INVALID, text, reason="bad_format")
    if len(raw) not in (8, 11):
        return Result("swift", INVALID, text, reason="bad_format")
    classes = "LLLLLL" + "A" * (len(raw) - 6)
    if re.fullmatch(r"[A-Z]{6}[A-Z0-9]{2}(?:[A-Z0-9]{3})?", raw):
        return Result("swift", VALID, text, value=raw)
    return Result("swift", INVALID, text, reason="bad_format", candidates=_letter_suggestions(raw, classes))


def validate_currency(text: str) -> Result:
    raw = (text or "").strip()
    if not raw:
        return Result("currency", INVALID, text, reason="empty")
    if raw in CURRENCY_SYMBOLS:
        return Result("currency", VALID, text, value=raw)
    if raw in ISO4217:
        return Result("currency", VALID, text, value=raw)
    sugg = _letter_suggestions(raw, "LLL") if len(raw) == 3 else ()
    return Result("currency", INVALID, text, reason="unknown_currency",
                  candidates=tuple(s for s in sugg if s in ISO4217))


def validate_hs_code(text: str) -> Result:
    raw = (text or "").strip()
    if not raw:
        return Result("hs_code", INVALID, text, reason="empty")
    body = re.sub(r"[.\s]", "", raw)
    digits = [position_options(c, "D") for c in body]
    if any(d is None for d in digits):
        return Result("hs_code", INVALID, text, reason="bad_characters")
    value = "".join(d[0] for d in digits)
    if len(value) not in (6, 8, 10):
        return Result("hs_code", INVALID, text, reason="wrong_length")
    if value != body:  # letters in a digits-only code: no checksum confirms the reading, so suggest only
        return Result("hs_code", INVALID, text, reason="bad_characters", candidates=(value,))
    return Result("hs_code", VALID, text, value=value)


def validate_identifier(text: str) -> Result:
    """Reference numbers with no published format (invoice, PO, B/L, seal, item code, tax ID): the characters are
    never changed. Only spaces next to '-' or '/' are removed (one possible reading); other inner spaces are invalid."""
    raw = re.sub(r"\s+", " ", (text or "").strip())
    if not raw:
        return Result("identifier", INVALID, text, reason="empty")
    joined = re.sub(r"\s*([-/])\s*", r"\1", raw)
    if " " in joined:
        return Result("identifier", INVALID, text, reason="unexpected_whitespace")
    if joined != raw:
        return Result("identifier", CORRECTED, text, value=joined, reason="whitespace_around_separator",
                      changes=("removed spaces next to '-' or '/'",))
    return Result("identifier", VALID, text, value=raw)

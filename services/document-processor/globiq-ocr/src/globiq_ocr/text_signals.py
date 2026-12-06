"""Text-shape signals of likely OCR errors, used to add the low_confidence flag to a line.

They read the line's own text and, for two of them, the number convention of the rest of the page. They never
change any text and need no field types. Chosen on the synthetic validation split, where each fired on wrong lines
only, and checked on Ragab's sample documents (docs/LOW_CONFIDENCE.md has the evidence and the known risks).

  split_decimal        a grouped number followed by a space and exactly two digits: '41.144 31' (printed 41,144.31)
  convention_conflict  a number grouped in the other convention than the page uses: '1.380' on a page that writes
                       '1,234.56' (needs the page convention)
  long_ungrouped       a 5-7 digit number without grouping, on a line with two or more numbers and no letters (a
                       table row), on a page that groups thousands: '70,951.51 7662763 100' (needs the page
                       convention). A number alone on its line is not judged: it may be a reference such as an order
                       number, and lines with letters may hold ZIP codes.

A fourth check, a digit 0/1 inside an upper-case word ('1QF'), was dropped: it fires on every UK postcode
('EC1A 1BB'), and on the synthetic test split it caught nothing.
"""
from __future__ import annotations

import re

SIGNALS = ("split_decimal", "convention_conflict", "long_ungrouped")

_SPLIT_DECIMAL = re.compile(r"\d[.,]\d{3}\s\d{2}(?![\d.,])")
_US_NUMBER = re.compile(r"(?<![\d.,])\d{1,3}(?:,\d{3})+\.\d{1,3}(?![\d.,])")   # 1,234.56
_EU_NUMBER = re.compile(r"(?<![\d.,])\d{1,3}(?:\.\d{3})+,\d{1,3}(?![\d.,])")   # 1.234,56
_DOT_GROUP = re.compile(r"(?<![\d.,])[1-9]\d{0,2}\.\d{3}(?![\d.,])")          # 1.380 (0.125 is a decimal)
_COMMA_GROUP = re.compile(r"(?<![\d.,])[1-9]\d{0,2},\d{3}(?![\d.,])")         # 1,380
_LONG_UNGROUPED = re.compile(r"(?<![\w.,/-])\d{5,7}(?:\.\d{2})?(?![\w.,/-])")
_LETTER = re.compile(r"[^\W\d_]")
_NUMBER_TOKEN = re.compile(r"(?<![\w.,/-])\d[\d.,]*(?![\w/-])")


def page_convention(texts) -> str | None:
    """'US' (1,234.56) or 'EU' (1.234,56) when at least two unambiguous numbers agree and the other style is
    at most a quarter as frequent; otherwise None (no decision, the convention checks stay off)."""
    us = sum(len(_US_NUMBER.findall(t)) for t in texts)
    eu = sum(len(_EU_NUMBER.findall(t)) for t in texts)
    if us >= 2 and us >= 4 * eu:
        return "US"
    if eu >= 2 and eu >= 4 * us:
        return "EU"
    return None


def line_signals(text: str, convention: str | None) -> set[str]:
    found = set()
    if _SPLIT_DECIMAL.search(text):
        found.add("split_decimal")
    if convention == "US" and _DOT_GROUP.search(text):
        found.add("convention_conflict")
    if convention == "EU" and _COMMA_GROUP.search(text):
        found.add("convention_conflict")
    if (convention and not _LETTER.search(text) and len(_NUMBER_TOKEN.findall(text)) >= 2
            and _LONG_UNGROUPED.search(text)):
        found.add("long_ungrouped")
    return found

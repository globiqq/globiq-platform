"""Deterministic normalization. Every result keeps the raw value; nothing unknown is silently interpreted.

Value states:
    VALUE              a usable normalized value
    EMPTY              no value stored (never treated as zero by normalization)
    ERROR              an Excel error value such as #N/A
    FORMULA_NO_CACHE   a formula whose result was never stored in the file (formulas are not executed here)
    AMBIGUOUS          more than one reading is possible (e.g. "1,200" or 05/03/2026)
    INVALID            the cell cannot be read as the expected type
"""
import re
from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

from .intake import display

PLAIN_NUMBER = re.compile(r"^\s*[+-]?\d+(\.\d+)?\s*$")
GROUPED_NUMBER = re.compile(r"^\s*[+-]?\d{1,3}([,.' ]\d{3})+([.,]\d+)?\s*$")
RETURN_EXPR = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*\(\s*([^()]{1,160}?)\s*\)\s*$")
BARE_NUMBER = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*$")
TEXT_DATE = re.compile(r"(?<!\d)(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{4})(?!\d)")
ISO_DATE = re.compile(r"(?<!\d)(\d{4})-(\d{2})-(\d{2})(?!\d)")
FLOAT_TOLERANCE = Decimal("0.000001")

REASON_CATEGORIES = (
    ("BARCODE_ISSUE_RECORDED", ("barcode",)),
    ("PACKAGING_DIFFERENCE_RECORDED", ("package", "packaging", "packing")),
    ("DAMAGE_RECORDED", ("damage", "broken")),
    ("EXPIRY_RECORDED", ("expir",)),
)


@dataclass
class NValue:
    state: str
    value: object = None            # Decimal | str | None
    raw: str = ""
    notes: list = field(default_factory=list)
    from_formula: bool = False
    binary_float: bool = False      # the stored value is a binary floating-point number (e.g. a formula result)

    @property
    def ok(self):
        return self.state == "VALUE"

    def text(self):
        if self.value is None:
            return None
        return format_decimal(self.value) if isinstance(self.value, Decimal) else str(self.value)


def format_decimal(d):
    if d is None:
        return None
    if d == d.to_integral_value():
        return str(d.quantize(Decimal(1)))
    s = format(d.normalize(), "f")
    return s


def to_decimal(cell):
    """A numeric cell (quantity, price, amount) -> NValue with a Decimal. Floats go through their shortest round-trip text, never through binary arithmetic."""
    if cell is None or cell.kind == "empty":
        if cell is not None and cell.is_formula:
            return NValue("FORMULA_NO_CACHE", raw=cell.formula, notes=["FORMULA_WITHOUT_CACHED_VALUE"], from_formula=True)
        return NValue("EMPTY")
    raw = display(cell.value)
    fm = cell.is_formula
    if cell.kind == "error":
        return NValue("ERROR", raw=raw, notes=["EXCEL_ERROR_VALUE"], from_formula=fm)
    if cell.kind == "bool":
        return NValue("INVALID", raw=raw, notes=["BOOLEAN_NOT_A_NUMBER"], from_formula=fm)
    if cell.kind == "date":
        return NValue("INVALID", raw=raw, notes=["DATE_NOT_A_NUMBER"], from_formula=fm)
    if cell.kind == "number":
        v = cell.value
        try:
            d = Decimal(repr(v)) if isinstance(v, float) else Decimal(v)
        except (InvalidOperation, ValueError):
            return NValue("INVALID", raw=raw, notes=["NOT_A_FINITE_NUMBER"], from_formula=fm)
        if not d.is_finite():
            return NValue("INVALID", raw=raw, notes=["NOT_A_FINITE_NUMBER"], from_formula=fm)
        return NValue("VALUE", d, raw, from_formula=fm, binary_float=isinstance(v, float) and d != d.to_integral_value())
    text = str(cell.value)
    if PLAIN_NUMBER.match(text):
        return NValue("VALUE", Decimal(text.strip()), raw, notes=["NUMBER_STORED_AS_TEXT"], from_formula=fm)
    if GROUPED_NUMBER.match(text):
        return NValue("AMBIGUOUS", raw=raw, notes=["DIGIT_GROUPING_OR_DECIMAL_SEPARATOR_AMBIGUOUS"], from_formula=fm)
    return NValue("INVALID", raw=raw, notes=["TEXT_NOT_A_NUMBER"], from_formula=fm)


def to_item_key(cell):
    """Item identifier -> match key: trimmed, internal whitespace collapsed, upper-cased. Leading zeros and punctuation are kept."""
    if cell is None or cell.kind == "empty":
        return NValue("EMPTY")
    raw = display(cell.value)
    if cell.kind == "error":
        return NValue("ERROR", raw=raw, notes=["EXCEL_ERROR_VALUE"])
    if cell.kind in ("bool", "date"):
        return NValue("INVALID", raw=raw, notes=["NOT_AN_IDENTIFIER"])
    notes = []
    if cell.kind == "number":
        v = cell.value
        if isinstance(v, float):
            if v != int(v):
                return NValue("INVALID", raw=raw, notes=["FRACTIONAL_NUMBER_NOT_AN_IDENTIFIER"])
            notes.append("NUMERIC_IDENTIFIER_FROM_FLOAT")
            text = str(int(v))
        else:
            notes.append("NUMERIC_IDENTIFIER")
            text = str(v)
    else:
        text = str(cell.value)
    key = re.sub(r"\s+", " ", text.strip()).upper()
    if not key:
        return NValue("EMPTY", raw=raw)
    if key != text:
        notes.append("WHITESPACE_OR_CASE_NORMALIZED")
    return NValue("VALUE", key, raw, notes=notes)


def loose_key(key):
    """Only letters and digits: used to SUGGEST a possible key variant for unmatched items, never to match."""
    return re.sub(r"[^0-9A-Z]", "", key or "")


def to_text(cell):
    if cell is None or cell.kind == "empty":
        return NValue("EMPTY")
    raw = display(cell.value)
    if cell.kind == "error":
        return NValue("ERROR", raw=raw)
    return NValue("VALUE", re.sub(r"\s+", " ", raw.strip()), raw)


def reason_category(reason):
    low = (reason or "").lower()
    for code, words in REASON_CATEGORIES:
        if any(w in low for w in words):
            return code
    return "OTHER_RECORDED_REASON"


def parse_return_expression(cell):
    """'48 (wrong barcode)' -> quantity 48, reason text 'wrong barcode'. The reason is a RECORDED statement, not a verified cause."""
    if cell is None or cell.kind == "empty":
        return {"state": "EMPTY"}
    raw = display(cell.value)
    if cell.kind == "number":
        q = to_decimal(cell)
        return {"state": "VALUE" if q.ok else q.state, "quantity": q.value, "reason_raw": None, "reason_category": None, "raw": raw}
    if cell.kind != "text":
        return {"state": "INVALID", "raw": raw}
    m = RETURN_EXPR.match(str(cell.value))
    if m:
        reason = re.sub(r"\s+", " ", m.group(2)).strip()
        return {"state": "VALUE", "quantity": Decimal(m.group(1)), "reason_raw": reason, "reason_category": reason_category(reason), "raw": raw}
    m = BARE_NUMBER.match(str(cell.value))
    if m:
        return {"state": "VALUE", "quantity": Decimal(m.group(1)), "reason_raw": None, "reason_category": None, "raw": raw}
    return {"state": "UNPARSED", "raw": raw}


def looks_like_return_expression(cell):
    return cell is not None and cell.kind == "text" and bool(RETURN_EXPR.match(str(cell.value)))


def header_date(cell, date_order=None):
    """The event date carried by a column header.

    -> {status, iso, candidates, raw, source}. status:
        EXCEL_DATE                a true date cell (unambiguous value)
        ISO_TEXT                  yyyy-mm-dd text
        UNIQUE_INTERPRETATION     d/m/yyyy text where only one of day-first / month-first is a valid date
        DECLARED_ORDER            ambiguous text resolved by the tester's declared date order for this workbook
        AMBIGUOUS                 both readings are valid; the date stays unresolved (candidates kept)
        NONE                      the header carries no date
    """
    if cell is None or cell.kind == "empty":
        return {"status": "NONE", "iso": None, "candidates": [], "raw": ""}
    raw = display(cell.value)
    if cell.kind == "date":
        v = cell.value
        d = v.date() if isinstance(v, datetime) else v
        return {"status": "EXCEL_DATE", "iso": d.isoformat() if isinstance(d, date) else None, "candidates": [], "raw": raw}
    if cell.kind != "text":
        return {"status": "NONE", "iso": None, "candidates": [], "raw": raw}
    text = str(cell.value)
    m = ISO_DATE.search(text)
    if m:
        try:
            return {"status": "ISO_TEXT", "iso": date(int(m.group(1)), int(m.group(2)), int(m.group(3))).isoformat(), "candidates": [], "raw": raw}
        except ValueError:
            pass
    m = TEXT_DATE.search(text)
    if not m:
        return {"status": "NONE", "iso": None, "candidates": [], "raw": raw}
    p1, p2, year = int(m.group(1)), int(m.group(2)), int(m.group(3))
    readings = {}
    for order, (day, month) in (("DMY", (p1, p2)), ("MDY", (p2, p1))):
        try:
            readings[order] = date(year, month, day).isoformat()
        except ValueError:
            pass
    distinct = sorted(set(readings.values()))
    if not distinct:
        return {"status": "INVALID", "iso": None, "candidates": [], "raw": raw}
    if len(distinct) == 1:
        return {"status": "UNIQUE_INTERPRETATION", "iso": distinct[0], "candidates": distinct, "raw": raw}
    if date_order in readings:
        return {"status": "DECLARED_ORDER", "iso": readings[date_order], "candidates": distinct, "raw": raw, "declared_order": date_order}
    return {"status": "AMBIGUOUS", "iso": None, "candidates": [readings["DMY"], readings["MDY"]], "raw": raw}


def header_text(cell):
    return re.sub(r"\s+", " ", display(cell.value).strip()) if cell is not None and cell.kind != "empty" else ""


def header_key(text):
    return re.sub(r"\s+", " ", re.sub(r"[^0-9a-z]+", " ", (text or "").lower())).strip()

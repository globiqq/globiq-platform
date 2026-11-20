"""Conversions from raw text to typed values. Never alters raw text; refuses when unsure."""
from __future__ import annotations

import datetime as dt
import re

_NUM = re.compile(r"^[+-]?[\d.,]+$")


def normalize_number(raw: str) -> tuple[float | None, str]:
    s = raw.strip().replace(" ", "")
    if not s or not _NUM.match(s) or not any(c.isdigit() for c in s):
        return None, "not_a_number"
    sign = -1.0 if s.startswith("-") else 1.0
    s = s.lstrip("+-")
    commas, dots = s.count(","), s.count(".")
    try:
        if commas == 0 and dots == 0:
            return sign * float(s), "plain_number"
        if commas and dots:
            if s.rfind(".") > s.rfind(","):  # 1,234.56
                if re.fullmatch(r"\d{1,3}(,\d{3})+\.\d+", s):
                    return sign * float(s.replace(",", "")), "number_with_thousands_comma"
            else:  # 1.234,56
                if re.fullmatch(r"\d{1,3}(\.\d{3})+,\d+", s):
                    return sign * float(s.replace(".", "").replace(",", ".")), "number_with_thousands_dot"
            return None, "not_a_number"
        if commas:
            # English documents (spec D1): comma groups of three digits are thousands separators
            if re.fullmatch(r"\d{1,3}(,\d{3})+", s):
                return sign * float(s.replace(",", "")), "number_with_thousands_comma"
            return None, "ambiguous_separator"
        # dots only
        if dots == 1 and not re.fullmatch(r"\d{1,3}\.\d{3}", s):
            return sign * float(s), "decimal_point"
        if re.fullmatch(r"\d{1,3}(\.\d{3})+", s):
            return None, "ambiguous_separator"  # 2.500 may be 2500 or 2.5
        return None, "not_a_number"
    except ValueError:
        return None, "not_a_number"


_UNITS = {"kg": "kg", "kgs": "kg", "kilo": "kg", "kilos": "kg", "kilogram": "kg", "kilograms": "kg",
          "lb": "lb", "lbs": "lb", "pound": "lb", "pounds": "lb",
          "mt": "t", "t": "t", "ton": "t", "tons": "t", "tonne": "t", "tonnes": "t", "g": "g", "gr": "g"}


def normalize_weight(raw: str) -> tuple[float | None, str | None]:
    m = re.fullmatch(r"\s*([\d.,]+)\s*([A-Za-z.]*)\s*", raw)
    if not m:
        return None, "not_a_weight"
    unit_raw = m.group(2).lower().rstrip(".")
    unit = _UNITS.get(unit_raw) if unit_raw else None
    if unit_raw and unit is None:
        return None, "unknown_unit"
    value, reason = normalize_number(m.group(1))
    if value is None:
        return None, reason
    return value, unit


_MONTHS = {m: i + 1 for i, m in enumerate(
    ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"])}


def _mk(y: int, m: int, d: int, method: str) -> tuple[str | None, str]:
    try:
        return dt.date(y, m, d).isoformat(), method
    except ValueError:
        return None, "invalid_date"


def normalize_date(raw: str) -> tuple[str | None, str]:
    s = raw.strip().replace(",", " ")
    s = re.sub(r"\s+", " ", s)
    if m := re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", s):
        return _mk(int(m[1]), int(m[2]), int(m[3]), "iso")
    if m := re.fullmatch(r"(\d{1,2})[ -]([A-Za-z]{3,9})\.?[ -](\d{4})", s):
        mon = _MONTHS.get(m[2][:3].lower())
        return _mk(int(m[3]), mon, int(m[1]), "day_month_name") if mon else (None, "not_a_date")
    if m := re.fullmatch(r"([A-Za-z]{3,9})\.? (\d{1,2}) (\d{4})", s):
        mon = _MONTHS.get(m[1][:3].lower())
        return _mk(int(m[3]), mon, int(m[2]), "month_name_day") if mon else (None, "not_a_date")
    if m := re.fullmatch(r"(\d{1,2})[/.](\d{1,2})[/.](\d{4})", s):
        a, b, y = int(m[1]), int(m[2]), int(m[3])
        if a == b:
            return _mk(y, b, a, "numeric_same_day_month")
        if a > 12 >= b:
            return _mk(y, b, a, "numeric_day_first_unambiguous")
        if b > 12 >= a:
            return _mk(y, a, b, "numeric_month_first_unambiguous")
        if a <= 12 and b <= 12:
            return None, "ambiguous_day_month"
        return None, "invalid_date"
    return None, "not_a_date"


_ISO_CCY = {"USD", "EUR", "GBP", "EGP", "SAR", "AED", "CNY", "RMB", "JPY", "CHF", "INR", "TRY", "CAD", "AUD",
            "KWD", "QAR", "OMR", "BHD", "JOD", "MAD", "ZAR", "SGD", "HKD", "KRW", "BRL", "MXN", "RUB", "SEK",
            "NOK", "DKK", "PLN", "NZD", "THB", "MYR", "IDR", "VND", "PKR", "BDT", "NGN", "KES"}
_CCY_NAMES = {"us dollar": "USD", "us dollars": "USD", "u.s. dollars": "USD", "euro": "EUR", "euros": "EUR",
              "pound sterling": "GBP", "egyptian pound": "EGP", "egyptian pounds": "EGP",
              "saudi riyal": "SAR", "saudi riyals": "SAR", "uae dirham": "AED", "chinese yuan": "CNY",
              "japanese yen": "JPY", "swiss franc": "CHF", "swiss francs": "CHF"}
_CCY_SYMBOLS = {"€": "EUR", "¥": None, "£": None, "$": None, "US$": "USD", "E£": "EGP", "₹": "INR"}


def normalize_currency(raw: str) -> tuple[str | None, str]:
    s = raw.strip()
    if s.upper() in _ISO_CCY:
        return ("CNY" if s.upper() == "RMB" else s.upper()), "iso_code"
    if s.lower() in _CCY_NAMES:
        return _CCY_NAMES[s.lower()], "currency_name"
    if s in _CCY_SYMBOLS:
        code = _CCY_SYMBOLS[s]
        return (code, "unambiguous_symbol") if code else (None, "ambiguous_symbol")
    return None, "not_a_currency"


INCOTERMS = {"EXW", "FCA", "FAS", "FOB", "CFR", "CIF", "CPT", "CIP", "DAP", "DPU", "DDP", "DAT", "DAF", "DES",
             "DEQ", "DDU", "C&F", "CNF"}


def check_container(raw: str) -> bool:
    """ISO 6346 check digit."""
    s = re.sub(r"[\s-]", "", raw.upper())
    if not re.fullmatch(r"[A-Z]{4}\d{7}", s):
        return False
    vals, v = {}, 10
    for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
        if v % 11 == 0:
            v += 1
        vals[c] = v
        v += 1
    total = sum((vals[c] if c.isalpha() else int(c)) * (2 ** i) for i, c in enumerate(s[:10]))
    return (total % 11) % 10 == int(s[10])


def check_iban(raw: str) -> bool:
    s = re.sub(r"\s", "", raw.upper())
    if not re.fullmatch(r"[A-Z]{2}\d{2}[A-Z0-9]{10,30}", s):
        return False
    r = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in r)) % 97 == 1


def check_swift(raw: str) -> bool:
    return bool(re.fullmatch(r"[A-Z]{4}[A-Z]{2}[A-Z0-9]{2}([A-Z0-9]{3})?", raw.strip().upper()))

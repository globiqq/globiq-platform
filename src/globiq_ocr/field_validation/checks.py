"""Shared building blocks: result type, look-alike tables, checksums, reference lists.

Look-alike tables are used **only by position**: a letter is mapped to a digit only where the field type requires a
digit, and a digit to a letter only where it requires a letter. They are never applied to free text.
"""
from __future__ import annotations

import itertools
from dataclasses import dataclass, field

VALID, CORRECTED, INVALID, UNCHECKED = "valid", "corrected", "invalid", "unchecked"


@dataclass(frozen=True)
class Result:
    """Outcome of validating one OCR value against its field type.

    status     valid      the text is a well-formed value of this type (value = canonical form, text unchanged)
               corrected  exactly one reading fits the type (checksum-confirmed where a checksum exists)
               invalid    no reading, or several different readings, fit the type: needs review
               unchecked  unknown field type
    value      canonical value for valid / corrected, else None
    reason     machine-readable code (see docs/FIELD_VALIDATION.md)
    candidates suggestions for invalid values (never applied), or the competing readings when ambiguous
    changes    human-readable description of each correction applied
    """
    field_type: str
    status: str
    text: str
    value: str | None = None
    reason: str | None = None
    candidates: tuple = ()
    changes: tuple = field(default_factory=tuple)

    @property
    def accepted(self) -> bool:
        return self.status in (VALID, CORRECTED)


# A letter that OCR commonly produces in place of a digit, and the digit it stands for.
DIGIT_FOR = {"O": "0", "o": "0", "D": "0", "I": "1", "l": "1", "|": "1", "i": "1", "Z": "2", "z": "2",
             "S": "5", "s": "5", "G": "6", "B": "8"}
# A digit that OCR commonly produces in place of a letter (used only where a checksum confirms the result).
LETTER_FOR = {"0": "O", "1": "I", "2": "Z", "5": "S", "6": "G", "8": "B"}

MAX_CANDIDATES = 4096


def position_options(ch: str, cls: str, allow_letter_fix: bool = True) -> list[str] | None:
    """Possible true characters at a position of class D (digit), L (letter) or A (letter or digit)."""
    up = ch.upper()
    if cls == "D":
        if ch.isdigit():
            return [ch]
        return [DIGIT_FOR[ch]] if ch in DIGIT_FOR else None
    if cls == "L":
        if ch.isalpha() and ch.isascii():
            return [up]
        return [LETTER_FOR[ch]] if allow_letter_fix and ch in LETTER_FOR else None
    if cls == "A":
        if not (ch.isascii() and ch.isalnum()):
            return None
        opts = [up]
        if ch in DIGIT_FOR:
            opts.append(DIGIT_FOR[ch])
        if ch in LETTER_FOR:
            opts.append(LETTER_FOR[ch])
        return list(dict.fromkeys(opts))
    raise ValueError(cls)


def expand_layout(spec: str) -> str:
    """'4L14D' -> 'LLLLDDDDDDDDDDDDDD'."""
    out, num = [], ""
    for c in spec:
        if c.isdigit():
            num += c
        else:
            out.append(c * int(num or 1))
            num = ""
    return "".join(out)


def positional_candidates(text: str, classes: str, allow_letter_fix: bool = True) -> list[str] | None:
    """All strings that agree with `classes` and differ from `text` only by look-alikes. None if a position is
    impossible; capped at MAX_CANDIDATES (None if larger, so the caller does not guess from a huge set)."""
    if len(text) != len(classes):
        return None
    opts = [position_options(c, k, allow_letter_fix) for c, k in zip(text, classes)]
    if any(o is None for o in opts):
        return None
    n = 1
    for o in opts:
        n *= len(o)
        if n > MAX_CANDIDATES:
            return None
    return ["".join(p) for p in itertools.product(*opts)]


def describe_changes(before: str, after: str) -> tuple:
    return tuple(f"position {i + 1}: {a!r} -> {b!r}" for i, (a, b) in enumerate(zip(before, after)) if a != b)


# ---------------------------------------------------------------- IBAN (ISO 13616)

def iban_ok(iban: str) -> bool:
    s = iban.upper()
    if len(s) < 5 or not (s.isascii() and s.isalnum()):
        return False
    r = s[4:] + s[:4]
    return int("".join(str(int(c, 36)) for c in r)) % 97 == 1


# BBAN layout per country (after the 2-letter country code and the 2 check digits): D digit, L letter, A either.
# From the SWIFT IBAN registry. Countries not listed are checksum-validated but never corrected.
IBAN_LAYOUT = {
    "GB": "4L14D", "IE": "4L14D", "DE": "18D", "NL": "4L10D", "BE": "12D", "FR": "10D11A2D", "IT": "1L10D12A",
    "ES": "20D", "PT": "21D", "AT": "16D", "CH": "5D12A", "PL": "24D", "SE": "20D", "AE": "3D16D", "SA": "2D18A",
    "EG": "25D", "QA": "4L21A", "KW": "4L22A", "BH": "4L14A", "JO": "4L4D18A", "LB": "4D20A", "TR": "5D1D16A",
}

# ---------------------------------------------------------------- container number (ISO 6346)

_ISO6346 = {}
_v = 10
for _c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ":
    if _v % 11 == 0:
        _v += 1
    _ISO6346[_c] = _v
    _v += 1


def container_check_digit(first10: str) -> int:
    """ISO 6346 check digit of owner code (3 letters), category (U/J/Z) and 6-digit serial."""
    total = sum((_ISO6346[c] if c.isalpha() else int(c)) * (2 ** i) for i, c in enumerate(first10.upper()))
    return (total % 11) % 10


# ---------------------------------------------------------------- currency (ISO 4217, active codes)

ISO4217 = frozenset("""
AED AFN ALL AMD ANG AOA ARS AUD AWG AZN BAM BBD BDT BGN BHD BIF BMD BND BOB BRL BSD BTN BWP BYN BZD CAD CDF CHF CLP
CNY COP CRC CUP CVE CZK DJF DKK DOP DZD EGP ERN ETB EUR FJD FKP GBP GEL GHS GIP GMD GNF GTQ GYD HKD HNL HTG HUF IDR
ILS INR IQD IRR ISK JMD JOD JPY KES KGS KHR KMF KPW KRW KWD KYD KZT LAK LBP LKR LRD LSL LYD MAD MDL MGA MKD MMK MNT
MOP MRU MUR MVR MWK MXN MYR MZN NAD NGN NIO NOK NPR NZD OMR PAB PEN PGK PHP PKR PLN PYG QAR RON RSD RUB RWF SAR SBD
SCR SDG SEK SGD SHP SLE SOS SRD SSP STN SVC SYP SZL THB TJS TMT TND TOP TRY TTD TWD TZS UAH UGX USD UYU UZS VES VND
VUV WST XAF XCD XOF XPF YER ZAR ZMW ZWL
""".split())
CURRENCY_SYMBOLS = frozenset("$€£¥")

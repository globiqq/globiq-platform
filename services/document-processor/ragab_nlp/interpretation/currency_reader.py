"""Stage 05 - recognising a currency from the text printed next to an amount. Pure functions, no I/O.

Policy (owner decision Q4, guide rule N5): a currency is recognised only from an ISO 4217 code of the supported list printed with the value, or from a
written currency name that identifies exactly one currency. A bare symbol ($, euro sign, pound sign, yen sign) NEVER establishes a currency: it stays ambiguous
and is kept as printed. Nothing is inferred from the company, country, language, locale or another amount.

read_currency(text, tables) -> dict(status, code, symbol, rule, reason)
    status  interpreted | ambiguous | not_present | unsupported
"""
import re
import unicodedata


def _fold(text):
    t = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii")
    return " ".join(t.lower().split())


def _res(status, code=None, symbol=None, rule="INT-C3", reason=None):
    return {"status": status, "code": code, "symbol": symbol, "rule": rule, "reason": reason}


def read_currency(text, tables):
    """`text` is what is printed around the number ('€', 'EUR', 'euros', ''). `tables` = rules['currency']."""
    raw = (text or "").strip()
    symbols = [s for s in tables["symbols"] if s in raw]
    if not raw:
        return _res("not_present", rule="INT-C3", reason="no currency is printed with this value")
    iso = set(tables["iso_codes"])
    codes = {c for c in re.findall(r"(?<![A-Za-z])[A-Z]{3}(?![A-Za-z])", raw) if c in iso}
    unknown_codes = {c for c in re.findall(r"(?<![A-Za-z])[A-Z]{3}(?![A-Za-z])", raw) if c not in iso}
    folded = _fold(raw)
    named = {code for name, code in tables["written_names"].items() if re.search(r"(?<![a-z])" + re.escape(name) + r"(?![a-z])", folded)}
    amb_names = [n for n in tables["ambiguous_names"] if re.search(r"(?<![a-z])" + re.escape(n) + r"(?![a-z])", folded)]
    explicit = codes | named
    if len(explicit) > 1:
        return _res("ambiguous", symbol=(symbols[0] if symbols else None), rule="INT-C1", reason=f"several currencies are printed ({', '.join(sorted(explicit))})")
    if len(explicit) == 1:
        code = next(iter(explicit))
        rule = "INT-C1" if codes else "INT-C2"
        return _res("interpreted", code=code, symbol=(symbols[0] if symbols else None), rule=rule,
                    reason=("explicit ISO code printed" if codes else "written currency name identifying one currency"))
    if amb_names:
        return _res("ambiguous", rule="INT-C2", reason=f"'{amb_names[0]}' names several currencies")
    if symbols:
        return _res("ambiguous", symbol=symbols[0], rule="INT-C3", reason=f"the bare symbol '{symbols[0]}' does not establish a currency (no code or name is printed)")
    if unknown_codes:
        return _res("unsupported", rule="INT-C1", reason=f"'{sorted(unknown_codes)[0]}' is not a currency code of the supported list")
    return _res("not_present", rule="INT-C3", reason="the text around the number holds no currency")

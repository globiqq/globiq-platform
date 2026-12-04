"""Stage 05 - reading a number from its printed text (amounts, quantities, percentages, weights). Pure functions, no I/O.

Policy (owner decision Q2 and guide rule N6): the decimal and thousands marks are inferred ONLY from the number's own structure, or from consistent
evidence of the other amounts of the same document; otherwise the result is `ambiguous` and no number is invented. Nothing is ever rounded or
reformatted: the digits as printed are kept (only the marks are normalised: '2 498,12' -> '2498.12').

read_number(raw, context) -> dict:
    status   interpreted | ambiguous | unsupported
    value    decimal string ('2498.12') or None
    rule     INT-A1 (own structure) | INT-A2 (resolved by the document) | INT-A4 (unsupported)
    reason, alternatives (for ambiguous), decimal_char (the decimal mark that was used, if any), rest (the printed text around the number)
context: {"decimal_char": "," | "." | None | "conflict"} built by document_decimal_context().
"""
import re

SPACES = "   "
TOKEN = re.compile(r"[-−+]?\d(?:[\d   .,']*\d)?")
GROUPED_SPACES = re.compile(r"^\d{1,3}(?:[   ]\d{3})+(?:[.,]\d+)?$")


def _result(status, value=None, rule="INT-A1", reason=None, alternatives=None, decimal_char=None, rest="", assumptions=None):
    return {"status": status, "value": value, "rule": rule, "reason": reason, "alternatives": alternatives or [], "decimal_char": decimal_char,
            "rest": rest, "assumptions": assumptions or []}


def split_number(raw):
    """(token, rest) when the text holds exactly one numeric token; (None, reason) otherwise."""
    s = str(raw).strip()
    found = list(TOKEN.finditer(s))
    if not found:
        return None, "no number found in the printed value"
    if len(found) > 1:
        return None, "several numbers in one value"
    m = found[0]
    before, after = s[m.start() - 1] if m.start() > 0 else "", s[m.end()] if m.end() < len(s) else ""
    if before in (".", ",") or after in (".", ","):
        return None, "a number cannot start or end with a separator"
    return m.group(0), (s[:m.start()] + " " + s[m.end():]).strip()


def _grouped(int_part, mark):
    return re.fullmatch(r"\d{1,3}(?:" + re.escape(mark) + r"\d{3})+", int_part) is not None


def read_number(raw, context=None):
    token, rest = split_number(raw)
    if token is None:
        return _result("unsupported", rule="INT-A4", reason=rest)
    if token[0] in "-−+":
        return _result("unsupported", rule="INT-A4", reason="signed numbers have no approved rule (deferred DEF-4)", rest=rest)
    if "'" in token:
        return _result("unsupported", rule="INT-A4", reason="apostrophe grouping has no approved rule", rest=rest)
    if any(ch in token for ch in SPACES):
        if not GROUPED_SPACES.match(token):
            return _result("unsupported", rule="INT-A4", reason="spaces inside the number are not a valid thousands grouping (groups of three)", rest=rest)
        token = re.sub("[" + SPACES + "]", "", token)
    marks = [c for c in token if c in ",."]
    kinds = set(marks)
    if not marks:
        return _result("interpreted", token, "INT-A1", "plain integer", rest=rest)
    if len(kinds) == 2:
        dec = token[max(token.rfind(","), token.rfind(".")):][0]
        thou = "," if dec == "." else "."
        if token.count(dec) != 1:
            return _result("unsupported", rule="INT-A4", reason="two decimal marks", rest=rest)
        ip, fp = token.split(dec)
        if not fp or not _grouped(ip, thou):
            return _result("unsupported", rule="INT-A4", reason=f"'{thou}' is not a valid thousands mark here", rest=rest)
        return _result("interpreted", ip.replace(thou, "") + "." + fp, "INT-A1", f"'{dec}' is the decimal mark, '{thou}' the thousands mark", decimal_char=dec, rest=rest)
    mark = marks[0]
    if len(marks) > 1:
        if not _grouped(token, mark):
            return _result("unsupported", rule="INT-A4", reason=f"repeated '{mark}' is not a valid thousands grouping", rest=rest)
        return _result("interpreted", token.replace(mark, ""), "INT-A1", f"repeated '{mark}' marks are thousands marks", rest=rest)
    ip, fp = token.split(mark)
    if not ip or not fp:
        return _result("unsupported", rule="INT-A4", reason="a number cannot start or end with a separator", rest=rest)
    if len(fp) == 3 and 1 <= len(ip) <= 3 and ip != "0":
        as_decimal, as_integer = ip + "." + fp, ip + fp
        other = "," if mark == "." else "."
        ctx = (context or {}).get("decimal_char")
        if ctx == mark:
            return _result("interpreted", as_decimal, "INT-A2", f"'{mark}' is a decimal mark in the other amounts of this document", decimal_char=mark, rest=rest,
                           assumptions=[f"decimal mark '{mark}' taken from the unambiguous amounts of the same document"])
        if ctx == other:
            return _result("interpreted", as_integer, "INT-A2", f"'{other}' is the decimal mark in the other amounts of this document, so '{mark}' is a thousands mark", rest=rest,
                           assumptions=[f"decimal mark '{other}' taken from the unambiguous amounts of the same document"])
        why = "the amounts of this document give conflicting evidence" if ctx == "conflict" else "no other amount of this document settles the separator"
        return _result("ambiguous", None, "INT-A2", f"'{token}' can be {as_decimal} or {as_integer}; {why}", alternatives=[as_decimal, as_integer], rest=rest)
    return _result("interpreted", ip + "." + fp, "INT-A1", f"'{mark}' followed by {len(fp)} digit(s) is a decimal mark", decimal_char=mark, rest=rest)


def document_decimal_context(raw_values):
    """Decimal mark used by the UNAMBIGUOUS numbers of one document: ',' | '.' | None (no evidence) | 'conflict'."""
    marks = set()
    for raw in raw_values:
        r = read_number(raw)
        if r["status"] == "interpreted" and r["rule"] == "INT-A1" and r["decimal_char"]:
            marks.add(r["decimal_char"])
    if len(marks) == 1:
        return marks.pop()
    return "conflict" if marks else None

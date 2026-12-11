"""Recognition of a small, closed set of formula shapes. Formulas are NEVER executed or evaluated as Excel would.

Recognized shapes (references may carry $; all references must be on the same worksheet):
    =X*Y      product of two cells          =X-Y   difference        =X+Y   sum of two cells
    =SUM(X:Y) a range within one row or one column                   =X     a copy of one cell
Anything else (functions, constants, other sheets, other workbooks, arrays) is UNSUPPORTED and is reported as "not verifiable".

The recognizer serves two purposes:
  * proposing what a column means from the workbook's own formulas (e.g. Cost = Unit Cost * PO Quantity), as a PROPOSAL the user confirms;
  * re-checking a stored (cached) formula result with exact decimal arithmetic over the stored values of the referenced cells.
"""
import re
from decimal import Decimal

from .xlsx_writer import col_letter

REF = r"\$?([A-Z]{1,3})\$?(\d{1,7})"
BIN_RE = re.compile(r"^=\s*%s\s*([*+\-])\s*%s\s*$" % (REF, REF))
SUM_RE = re.compile(r"^=\s*SUM\(\s*%s\s*:\s*%s\s*\)\s*$" % (REF, REF), re.IGNORECASE)
COPY_RE = re.compile(r"^=\s*%s\s*$" % REF)


def col_index(letters):
    n = 0
    for ch in letters:
        n = n * 26 + (ord(ch) - 64)
    return n


def parse(formula):
    """-> dict {op: 'mul'|'sub'|'add'|'sum'|'copy', refs: [(row, col), ...], range: ((r1,c1),(r2,c2)) | None} or None when unsupported."""
    if not isinstance(formula, str):
        return None
    f = formula.strip().upper()
    m = BIN_RE.match(f)
    if m:
        a, b = (int(m.group(2)), col_index(m.group(1))), (int(m.group(5)), col_index(m.group(4)))
        return {"op": {"*": "mul", "-": "sub", "+": "add"}[m.group(3)], "refs": [a, b], "range": None}
    m = SUM_RE.match(f)
    if m:
        (r1, c1), (r2, c2) = (int(m.group(2)), col_index(m.group(1))), (int(m.group(4)), col_index(m.group(3)))
        if r1 == r2 and c1 <= c2:
            return {"op": "sum", "refs": [(r1, c) for c in range(c1, c2 + 1)], "range": ((r1, c1), (r2, c2)), "axis": "row"}
        if c1 == c2 and r1 <= r2:
            return {"op": "sum", "refs": [(r, c1) for r in range(r1, r2 + 1)], "range": ((r1, c1), (r2, c2)), "axis": "column"}
        return None
    m = COPY_RE.match(f)
    if m:
        return {"op": "copy", "refs": [(int(m.group(2)), col_index(m.group(1)))], "range": None}
    return None


def same_row_shape(parsed, row):
    """For a recognized formula on `row`, the shape in terms of COLUMNS when every reference is on that same row; else None."""
    if not parsed or any(r != row for r, _ in parsed["refs"]):
        return None
    cols = [c for _, c in parsed["refs"]]
    if parsed["op"] == "sum":
        return ("sum", parsed["range"][0][1], parsed["range"][1][1])
    return (parsed["op"],) + tuple(cols)


def describe(shape):
    if shape is None:
        return None
    op = shape[0]
    if op == "sum":
        return "SUM(%s:%s)" % (col_letter(shape[1]), col_letter(shape[2]))
    if op == "copy":
        return "=%s" % col_letter(shape[1])
    sym = {"mul": "*", "sub": "-", "add": "+"}[op]
    return "%s%s%s" % (col_letter(shape[1]), sym, col_letter(shape[2]))


def recompute(parsed, value_of):
    """Exact decimal recomputation over STORED values. value_of(row, col) -> NValue. -> (Decimal | None, [reason])."""
    vals = []
    for r, c in parsed["refs"]:
        nv = value_of(r, c)
        if nv.state == "EMPTY":
            if parsed["op"] == "sum":
                continue                                # an empty cell inside a SUM range contributes nothing (as the formula itself defines)
            return None, ["REFERENCED_CELL_EMPTY"]
        if not nv.ok:
            return None, ["REFERENCED_CELL_%s" % nv.state]
        vals.append(nv.value)
    op = parsed["op"]
    if op == "sum":
        return sum(vals, Decimal(0)), []
    if op == "copy":
        return vals[0], []
    a, b = vals
    return {"mul": a * b, "sub": a - b, "add": a + b}[op], []

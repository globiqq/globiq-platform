"""Evidence integrity: every cell reference in a result is bound to a workbook digest and can be re-checked against the workbook bytes.

    snapshot(parsed, sheet)        a bounded copy of the mapped worksheet's stored cell values (display text, kind, formula) for the grid viewer
    verify_refs(result, blobs)     re-parses each workbook INDEPENDENTLY, checks its SHA-256 against the result, and checks every referenced cell's stored value
    window(snapshot, rows, ...)    a bounded rectangle of the snapshot around the given rows (header row always included)

A reference whose workbook digest differs, whose sheet is missing, or whose stored value differs is UNVERIFIED and must never be highlighted.
"""
from .intake import display, parse_workbook, sha256_hex
from .xlsx_writer import col_letter

MAX_WINDOW_ROWS = 40
MAX_WINDOW_COLS = 40
MAX_SNAPSHOT_CELLS = 120_000


def snapshot(parsed, sheet_name, header_row):
    sheet = parsed.sheet(sheet_name)
    cells = {}
    for (r, c), cell in sorted(sheet.cells.items()):
        if len(cells) >= MAX_SNAPSHOT_CELLS:
            break
        cells[cell.coord] = [display(cell.value), cell.kind, cell.formula]
    return {"schema": "xl-grid-snapshot/0.1", "workbook_sha256": parsed.sha256, "sheet": sheet_name, "header_row": header_row, "max_row": sheet.max_row, "max_col": sheet.max_col,
            "merged": sheet.merged[:100], "cells": cells}


def iter_refs(result):
    for f in result.get("findings", []):
        for group in ("primary", "supporting"):
            for ref in f["evidence"].get(group, []):
                yield f["finding_id"], group, ref
        for e in f.get("explanations", []):
            for ref in e.get("cells", []) or []:
                yield f["finding_id"], "explanation", ref


def check_ref(ref, parsed):
    sheet = parsed.sheet(ref.get("sheet"))
    if sheet is None:
        return False, "SHEET_NOT_FOUND"
    row, col = ref.get("row"), ref.get("col")
    if not isinstance(row, int) or not isinstance(col, int) or row < 1 or col < 1 or "%s%d" % (col_letter(col), row) != ref.get("cell"):
        return False, "BAD_COORDINATE"
    if row > max(sheet.max_row, 1) or col > max(sheet.max_col, 1):
        return False, "OUTSIDE_SHEET"
    cell = sheet.get(row, col)
    raw = display(cell.value) if cell is not None else ""
    if raw != ref.get("raw"):
        return False, "VALUE_CHANGED"
    if (cell.formula if cell is not None else None) != ref.get("formula"):
        return False, "FORMULA_CHANGED"
    return True, None


def verify_refs(result, blobs):
    """blobs: {'a': bytes, 'b': bytes}. -> {checked, verified, failed: [...], digest_ok: {a, b}}. Independent of the engine's in-memory state."""
    out = {"checked": 0, "verified": 0, "failed": [], "digest_ok": {}}
    parsed = {}
    for k in ("a", "b"):
        data = blobs.get(k)
        ok = data is not None and sha256_hex(data) == result["documents"][k]["sha256"]
        out["digest_ok"][k] = ok
        parsed[k] = parse_workbook(data) if ok else None
    for fid, group, ref in iter_refs(result):
        out["checked"] += 1
        p = parsed.get(ref.get("doc"))
        if p is None:
            out["failed"].append({"finding": fid, "group": group, "cell": ref.get("cell"), "reason": "WORKBOOK_DIGEST_MISMATCH"})
            continue
        ok, why = check_ref(ref, p)
        if ok:
            out["verified"] += 1
        else:
            out["failed"].append({"finding": fid, "group": group, "cell": ref.get("cell"), "reason": why})
    return out


def check_ref_against_snapshot(ref, snap):
    if ref.get("sheet") != snap["sheet"]:
        return False, "SHEET_NOT_IN_SNAPSHOT"
    row, col = ref.get("row"), ref.get("col")
    if not isinstance(row, int) or not isinstance(col, int) or "%s%d" % (col_letter(col), row) != ref.get("cell"):
        return False, "BAD_COORDINATE"
    if row > max(snap["max_row"], 1) or col > max(snap["max_col"], 1):
        return False, "OUTSIDE_SHEET"
    entry = snap["cells"].get(ref["cell"])
    raw = entry[0] if entry else ""
    formula = entry[2] if entry else None
    if raw != ref.get("raw") or formula != ref.get("formula"):
        return False, "VALUE_CHANGED"
    return True, None


def window(snap, rows, cols=None, pad=2):
    """A bounded rectangle: the header row plus rows around `rows`, and all columns up to MAX_WINDOW_COLS (plus any requested column beyond)."""
    rows = sorted({r for r in rows if isinstance(r, int) and 1 <= r <= snap["max_row"]})
    if rows:
        lo, hi = max(snap["header_row"] + 1, rows[0] - pad), min(snap["max_row"], rows[-1] + pad)
        if hi - lo + 1 > MAX_WINDOW_ROWS:
            body = sorted({x for r in rows for x in range(max(lo, r - 1), min(hi, r + 1) + 1)})[:MAX_WINDOW_ROWS]
        else:
            body = list(range(lo, hi + 1))
    else:
        body = list(range(snap["header_row"] + 1, min(snap["max_row"], snap["header_row"] + MAX_WINDOW_ROWS) + 1))
    shown_rows = sorted(set([snap["header_row"]] + body))
    col_set = set(range(1, min(snap["max_col"], MAX_WINDOW_COLS) + 1)) | {c for c in (cols or []) if isinstance(c, int) and 1 <= c <= snap["max_col"]}
    shown_cols = sorted(col_set)
    cells = {}
    for r in shown_rows:
        for c in shown_cols:
            coord = "%s%d" % (col_letter(c), r)
            if coord in snap["cells"]:
                v = snap["cells"][coord]
                cells[coord] = {"v": v[0], "t": v[1], "f": v[2]}
    return {"sheet": snap["sheet"], "header_row": snap["header_row"], "rows": shown_rows, "cols": [{"index": c, "letter": col_letter(c)} for c in shown_cols],
            "max_row": snap["max_row"], "max_col": snap["max_col"], "cells": cells}

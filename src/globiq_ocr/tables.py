"""Item tables: header detection, rows, cells and multi-page continuation (spec section 9, stage 7)."""
from __future__ import annotations

import re
import statistics
from dataclasses import dataclass, field

from .dictionary import LINE_FIELDS_FROM_COLUMNS, TABLE_COLUMNS
from .extract import Candidate, match_labels
from .types import Box, Line, Word

MIN_HEADER_COLUMNS = 3
ROW_GAP_STOP = 3.0  # x median row pitch: a larger vertical gap ends the table
_NUMERIC_COLS = {"quantity", "unit_price", "amount", "net_weight", "gross_weight", "package_count", "cbm"}
_TOTAL = re.compile(r"^(sub\s*-?total|grand\s+total|total)\b", re.I)


@dataclass
class Cell:
    column: str
    raw_text: str
    words: list[Word]
    box: Box


@dataclass
class Row:
    index: int
    role: str  # item | total | subtotal
    cells: dict[str, Cell]
    page: int

    @property
    def box(self) -> Box:
        return Box.union_of([c.box for c in self.cells.values()])


@dataclass
class Table:
    id: str
    pages: list[int]
    header: list[Cell]
    rows: list[Row] = field(default_factory=list)
    regions: dict[int, Box] = field(default_factory=dict)


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9#./() ]", "", s.lower())).strip()


_SYN = sorted(((_norm(s), col) for col, syns in TABLE_COLUMNS.items() for s in syns), key=lambda x: -len(x[0]))


def _column_for(text: str) -> str | None:
    t = _norm(text)
    t_noparen = re.sub(r"\s*\(.*?\)", "", t).strip()
    for syn, col in _SYN:
        if t == syn or t_noparen == syn:
            return col
    return None


def _rows_of(lines: list[Line]) -> list[list[Line]]:
    rows: list[list[Line]] = []
    for l in sorted(lines, key=lambda l: l.box.center[1]):
        if rows:
            ref = Box.union_of([x.box for x in rows[-1]])
            inter = min(ref.y1, l.box.y1) - max(ref.y0, l.box.y0)
            if inter >= 0.5 * min(ref.height, l.box.height):
                rows[-1].append(l)
                continue
        rows.append([l])
    return [sorted(r, key=lambda l: l.box.x0) for r in rows]


_MAX_SYN_WORDS = max(len(syn.split()) for syn, _ in _SYN)


def _header_cells_from_words(words: list[Word]) -> list[Cell]:
    """Split a header row into cells by matching column synonyms over consecutive words."""
    words = sorted(words, key=lambda w: w.box.x0)
    cells: list[Cell] = []
    used: set[str] = set()
    i = 0
    med_h = statistics.median(w.box.height for w in words) if words else 1.0
    while i < len(words):
        match = None
        for k in range(min(_MAX_SYN_WORDS + 1, len(words) - i), 0, -1):
            seg = words[i:i + k]
            if any(seg[j + 1].box.x0 - seg[j].box.x1 > 2.5 * med_h for j in range(k - 1)):
                continue
            col = _column_for(" ".join(w.text for w in seg))
            if col is not None and col not in used:
                match = (col, seg)
                break
        if match:
            col, seg = match
            # absorb a following unit suffix such as "(kg)"
            j = i + len(seg)
            if j < len(words) and re.fullmatch(r"\(.*\)", words[j].text):
                seg = seg + [words[j]]
            used.add(col)
            cells.append(Cell(col, " ".join(w.text for w in seg), seg, Box.union_of([w.box for w in seg])))
            i += len(seg)
            continue
        w = words[i]
        if cells and cells[-1].column.startswith("col:") and w.box.x0 - cells[-1].box.x1 <= 2.5 * med_h:
            prev = cells[-1]
            ws = prev.words + [w]
            text = prev.raw_text + " " + w.text
            cells[-1] = Cell("col:" + _norm(text).replace(" ", "_"), text, ws, Box.union_of([x.box for x in ws]))
        else:
            cells.append(Cell("col:" + _norm(w.text).replace(" ", "_"), w.text, [w], w.box))
        i += 1
    return cells


def _edit1(a: str, b: str) -> bool:
    if a == b:
        return True
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if abs(len(a) - len(b)) == 1:
        s, l = (a, b) if len(a) < len(b) else (b, a)
        return any(l[:i] + l[i + 1:] == s for i in range(len(l)))
    return False


def _fuzzy_column(text: str, used: set[str]) -> str | None:
    t = _norm(text)
    for syn, col in _SYN:
        if col not in used and len(syn) >= 3 and _edit1(t, syn):
            return col
    return None


def _find_header(rows: list[list[Line]]) -> tuple[int, list[Cell]] | None:
    for i, r in enumerate(rows):
        cells = _header_cells_from_words([w for l in r for w in l.words])
        if sum(not c.column.startswith("col:") for c in cells) >= MIN_HEADER_COLUMNS:
            # the row is a header: a misread cell (e.g. "Oty") may match a synonym within one character
            used = {c.column for c in cells}
            for k, c in enumerate(cells):
                if c.column.startswith("col:"):
                    col = _fuzzy_column(c.raw_text, used)
                    if col:
                        used.add(col)
                        cells[k] = Cell(col, c.raw_text, c.words, c.box)
            return i, cells
    return None


def _intervals(words: list[Word], med_h: float) -> list[tuple[float, float]]:
    """Occupied x-ranges of the table body; whitespace gutters separate columns."""
    iv = sorted((w.box.x0, w.box.x1) for w in words)
    out: list[list[float]] = []
    for a, b in iv:
        if out and a - out[-1][1] < 1.1 * med_h:  # narrower gaps sit inside a cell (e.g. around a dot)
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [(a, b) for a, b in out]


def _split_at_gutters(header: list[Cell], intervals: list[tuple[float, float]]) -> list[Cell]:
    """A header cell whose words straddle a body gutter is two headers printed close together."""
    gutters = [(intervals[i][1], intervals[i + 1][0]) for i in range(len(intervals) - 1)]
    out: list[Cell] = []
    for c in header:
        parts, cur = [], [c.words[0]] if c.words else []
        for a, b in zip(c.words, c.words[1:]):
            g0, g1 = a.box.x1, b.box.x0
            if any(min(g1, q1) > max(g0, q0) for q0, q1 in gutters):
                parts.append(cur)
                cur = [b]
            else:
                cur.append(b)
        if cur:
            parts.append(cur)
        if len(parts) <= 1:
            out.append(c)
            continue
        # split only if every part names a column that no other header cell already names
        others = {h.column for h in header if h is not c}
        cols = []
        for ws in parts:
            text = " ".join(w.text for w in ws)
            cols.append(_column_for(text) or _fuzzy_column(text, others))
        if any(col is None or col in others for col in cols) or len(set(cols)) != len(cols):
            out.append(c)
            continue
        for ws, col in zip(parts, cols):
            text = " ".join(w.text for w in ws)
            out.append(Cell(col, text, ws, Box.union_of([w.box for w in ws])))
    # keep column names unique: a later duplicate becomes a named-by-text column
    seen: set[str] = set()
    for k, c in enumerate(out):
        if c.column in seen:
            out[k] = Cell("col:" + _norm(c.raw_text).replace(" ", "_"), c.raw_text, c.words, c.box)
        seen.add(out[k].column)
    return out


def _assign(words: list[Word], header: list[Cell], intervals: list[tuple[float, float]]) -> dict[str, list[Word]]:
    """Assign each word to a column: by the gutter-delimited interval it sits in, then the header over it."""
    def overlap(a0, a1, b0, b1):
        return max(0.0, min(a1, b1) - max(a0, b0))

    def nearest(x: float, cands: list[Cell]) -> Cell:
        return min(cands, key=lambda h: 0 if h.box.x0 <= x <= h.box.x1 else min(abs(x - h.box.x0), abs(x - h.box.x1)))

    owners: list[list[Cell]] = []
    labelled = [any(overlap(a, b, h.box.x0, h.box.x1) > 0 for h in header) for a, b in intervals]
    for i, (a, b) in enumerate(intervals):
        over = [h for h in header if overlap(a, b, h.box.x0, h.box.x1) > 0]
        if not over:
            near = nearest((a + b) / 2, header)
            # if the nearest header already sits over another body column, this one has no readable header
            owns_other = any(labelled[j] and overlap(intervals[j][0], intervals[j][1], near.box.x0, near.box.x1) > 0
                             for j in range(len(intervals)) if j != i)
            if owns_other:
                over = [Cell(f"col:unlabelled_{i + 1}", "", [], Box(a, near.box.y0, b, near.box.y1))]
            else:
                over = [near]
        owners.append(over)
    out: dict[str, list[Word]] = {}
    for w in words:
        cx = w.box.center[0]
        idx = next((i for i, (a, b) in enumerate(intervals) if a - 1 <= cx <= b + 1), None)
        cands = owners[idx] if idx is not None else header
        h = cands[0] if len(cands) == 1 else min(cands, key=lambda c: abs(c.box.center[0] - cx))
        out.setdefault(h.column, []).append(w)
    return out


def _reading_sorted(ws: list[Word]) -> list[Word]:
    """Words grouped into visual lines by vertical overlap, then left to right."""
    rows: list[list[Word]] = []
    for w in sorted(ws, key=lambda w: w.box.center[1]):
        if rows:
            ref = Box.union_of([x.box for x in rows[-1]])
            inter = min(ref.y1, w.box.y1) - max(ref.y0, w.box.y0)
            if inter >= 0.4 * min(ref.height, w.box.height):
                rows[-1].append(w)
                continue
        rows.append([w])
    return [w for r in rows for w in sorted(r, key=lambda w: w.box.x0)]


def _make_cells(words_by_col: dict[str, list[Word]]) -> dict[str, Cell]:
    cells = {}
    for col, ws in words_by_col.items():
        ws = _reading_sorted(ws)
        cells[col] = Cell(col, " ".join(w.text for w in ws), ws, Box.union_of([w.box for w in ws]))
    return cells


def _same_columns(a: list[Cell], b: list[Cell]) -> bool:
    return [c.column for c in a] == [c.column for c in b]


def detect_tables(lines_per_page: list[list[Line]]) -> list[Table]:
    tables: list[Table] = []
    current: Table | None = None
    for page, lines in enumerate(lines_per_page):
        rows = _rows_of(lines)
        found = _find_header(rows)
        if found is None:
            current = None
            continue
        h, header = found
        if current is not None and _same_columns(current.header, header) and h <= 2:
            table = current
            table.pages.append(page)
        else:
            table = Table(f"t{len(tables) + 1}", [page], header)
            tables.append(table)
        label_boxes = [hit.box for hit in match_labels(lines) if hit.label_text.endswith(":")
                       or hit.line.text.rstrip().endswith(":")]
        x_min = min(c.box.x0 for c in header) - 2 * header[0].box.height
        x_max = max(c.box.x1 for c in header) + 4 * header[0].box.height
        heights = [l.box.height for l in rows[h]]
        med_h = statistics.median(heights)
        pitch = med_h * 1.8
        last_y = rows[h][0].box.y1
        body: list[tuple[list[Word], str]] = []
        seen_total = False
        for r in rows[h + 1:]:
            rbox = Box.union_of([l.box for l in r])
            if rbox.y0 - last_y > ROW_GAP_STOP * pitch:
                break
            if rbox.x0 < x_min or rbox.x1 > x_max:
                break
            if any(any(w.text.endswith(":") for w in l.words) for l in r) and \
                    any(rbox.intersection(b) > 0 for b in label_boxes):
                break
            m = _TOTAL.match(r[0].text)
            role = ("subtotal" if m and m.group(1).lower().startswith("sub") else "total") if m else "item"
            if role != "item":
                # a table total has a figure under a numeric column; otherwise it is a footer line
                numeric_x = [(h.box.x0, h.box.x1) for h in header if h.column in _NUMERIC_COLS]
                words_r = [w for l in r for w in l.words]
                if not any(any(a - med_h <= w.box.center[0] <= b + 2 * med_h for a, b in numeric_x)
                           and re.search(r"\d", w.text) for w in words_r[1:]):
                    break
            if role == "item" and seen_total:
                break
            seen_total = seen_total or role != "item"
            body.append(([w for l in r for w in l.words], role))
            last_y = rbox.y1
        intervals = _intervals([w for ws, _ in body for w in ws], med_h)
        header = _split_at_gutters(header, intervals)
        if table.pages == [page]:
            table.header = header
        start_index = len(table.rows)
        for words, role in body:
            cells = _make_cells(_assign(words, header, intervals))
            only_desc = set(cells) <= {"item_description", "item_code"} and "item_description" in cells
            if role == "item" and only_desc and len(table.rows) > start_index:
                prev = table.rows[-1].cells
                d = prev.get("item_description")
                ws = (d.words if d else []) + _reading_sorted(cells["item_description"].words)
                prev["item_description"] = Cell("item_description", " ".join(w.text for w in ws), ws,
                                                Box.union_of([w.box for w in ws]))
            else:
                n_items = sum(1 for x in table.rows if x.role == "item")
                table.rows.append(Row(n_items if role == "item" else -1, role, cells, page))
        page_rows = [x for x in table.rows if x.page == page]
        table.regions[page] = Box.union_of([c.box for c in header] + [x.box for x in page_rows])
        current = table
    for t in tables:
        k = 0
        for r in t.rows:
            if r.role == "item":
                r.index = k
                k += 1
    return tables


def line_item_candidates(tables: list[Table], pass_id: str) -> list[Candidate]:
    out: list[Candidate] = []
    for t in tables:
        header_text = {c.column: c.raw_text for c in t.header}
        for r in t.rows:
            if r.role != "item":
                continue
            for col, cell in r.cells.items():
                field = LINE_FIELDS_FROM_COLUMNS.get(col)
                if field is None:
                    continue
                out.append(Candidate(field, cell.raw_text, header_text.get(col), cell.words, r.page,
                                     "table_cell", pass_id, r.index))
    return out

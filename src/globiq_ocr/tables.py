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


def _find_header(rows: list[list[Line]]) -> tuple[int, list[Cell]] | None:
    for i, r in enumerate(rows):
        cells = _header_cells_from_words([w for l in r for w in l.words])
        if sum(not c.column.startswith("col:") for c in cells) >= MIN_HEADER_COLUMNS:
            return i, cells
    return None


def _assign(words: list[Word], header: list[Cell]) -> dict[str, list[Word]]:
    centers = [(h.box.x0 + h.box.x1) / 2 for h in header]
    bounds = [(centers[i] + centers[i + 1]) / 2 for i in range(len(centers) - 1)]
    # column i spans from the previous boundary to the next; first/last are open-ended
    out: dict[str, list[Word]] = {}
    for w in words:
        cx = w.box.x0 if w.box.width > 0 else w.box.center[0]
        # left edge for left-aligned columns, but a word starting before the header's left edge of the next
        # column still belongs to the current one
        idx = 0
        for i, h in enumerate(header):
            if w.box.center[0] >= h.box.x0 - 0.5 * h.box.height or (i and w.box.x0 >= bounds[i - 1]):
                idx = i
        out.setdefault(header[idx].column, []).append(w)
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
        pitch = statistics.median(heights) * 1.8
        last_y = rows[h][0].box.y1
        seen_total = False
        start_index = len(table.rows)
        for r in rows[h + 1:]:
            rbox = Box.union_of([l.box for l in r])
            if rbox.y0 - last_y > ROW_GAP_STOP * pitch:
                break
            if rbox.x0 < x_min or rbox.x1 > x_max:
                break
            if any(any(w.text.endswith(":") for w in l.words) for l in r) and \
                    any(rbox.intersection(b) > 0 for b in label_boxes):
                break
            words = [w for l in r for w in l.words]
            cells = _make_cells(_assign(words, header))
            first = min(cells.values(), key=lambda c: c.box.x0).raw_text
            m = _TOTAL.match(first)
            role = ("subtotal" if m and m.group(1).lower().startswith("sub") else "total") if m else "item"
            if role == "item" and seen_total:
                break
            if role != "item":
                seen_total = True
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
            last_y = rbox.y1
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

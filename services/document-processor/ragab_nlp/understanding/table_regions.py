"""U2b - Item-table regions (OI-22 fix).

Why: PyMuPDF's find_tables (Reading) finds only the ruled or shaded HEADER band of an item table. The item rows of the
documents read so far have no ruling lines, so before this module every item row, total and note came out `below_table`
(manual review finding 1). Here an item table is found from TEXT ANCHORS plus GEOMETRY, using only Reading's blocks:

  1. header band   blocks whose lines are column headings (config/label_vocabulary.json, kind column_header), on one
                   horizontal band; consecutive lines are joined when together they name a column ("Prix\\nunitaire").
                   A band is an item-table header only with >= MIN_COLUMNS distinct columns including a description column.
  2. body          the blocks below the header that overlap its horizontal extent, until the first of:
                   a summary/notes heading (field_label with a `section`, or section_label), the next header band,
                   a vertical gap larger than GAP_STOP, the footer or a page marker.
  3. rows          body blocks are grouped into horizontal bands. A band is a ROW when one of its blocks starts at the
                   table's left edge or holds a number-like line; otherwise it is DETAIL text of the preceding row (guide 6.3:
                   a free-text block under a row belongs to that row, it is not a new item).
  4. continuation  a table at the top of page n+1 with the same columns as the last table of page n, when that table
                   ended at the page end or a gap (not at a summary), is marked as its continuation; its repeated header
                   is a header, never an item (record_requirements line_item_row).

Nothing is invented: a page with no qualifying header band gets no item table, even if it has numbers in columns. The
module assigns cells to columns NOWHERE (that is Extraction's job, with ambiguity handling) and never reads a value.
Pages whose boxes are not PDF points (OCR pages, image pixels) are not processed in this version: thresholds are in points.

GAP_STOP, ROW_TOP_TOLERANCE, LEFT_EDGE_TOLERANCE and X_MARGIN are operational values chosen here from the train
documents' geometry (rows 22 pt apart, detail lines 13 pt below their row, summaries 27-32 pt below the last row),
not values from the project documents.
"""
import re

from matching_view import fold

MIN_COLUMNS = 3
REQUIRED_COLUMN = "col_description"
MAX_JOIN = 3                 # at most this many consecutive header lines are joined into one column heading
GAP_STOP = 24.0              # pt: a vertical gap larger than this after the last body block ends the table
ROW_TOP_TOLERANCE = 4.0      # pt: blocks starting this close to a band's top are on the row's first line
LEFT_EDGE_TOLERANCE = 8.0    # pt: a block starting this close to the header's left edge starts a row
X_MARGIN = 10.0              # pt: horizontal slack when deciding whether a block lies under the header
FOOTER_FROM = 0.94           # same value as zone_detector.FOOTER_FROM
_PAGE_MARKER = re.compile(r"^\s*(page|p\.?)\s*\d+\s*(/|of|sur)\s*\d+\s*$", re.IGNORECASE)
_NUMBER_LIKE = re.compile(r"\d")


def build_lexicon(vocabulary):
    columns, ends, prefixes = {}, {}, []
    for label in vocabulary["labels"]:
        kind, section = label["kind"], label.get("section")
        if kind == "column_header":
            for texts in label["texts"].values():
                for text in texts:
                    columns[fold(text)] = label["id"]
        elif kind == "section_label" or (kind == "field_label" and section):
            for texts in label["texts"].values():
                for text in texts:
                    ends[fold(text)] = (label["id"], section)
            for texts in label.get("prefix_texts", {}).values():
                for text in texts:
                    prefixes.append((fold(text), label["id"], section))
    return {"columns": columns, "ends": ends, "prefixes": prefixes}


def lines_of(block):
    return [ln.strip() for ln in (block.get("text") or "").splitlines() if ln.strip()]


def parse_header_lines(lines, columns):
    """[(column_id or None, raw label)] with the longest join of up to MAX_JOIN consecutive lines that names a column."""
    out, i = [], 0
    while i < len(lines):
        for k in range(min(MAX_JOIN, len(lines) - i), 0, -1):
            key = fold(" ".join(lines[i:i + k]))
            if key in columns:
                out.append((columns[key], "\n".join(lines[i:i + k])))
                i += k
                break
        else:
            out.append((None, lines[i]))
            i += 1
    return out


def section_of(line, lexicon):
    """(label_id, section) when a line is a summary/notes heading that ends an item table, else None."""
    view = fold(line)
    if view in lexicon["ends"]:
        return lexicon["ends"][view]
    for prefix, label_id, section in lexicon["prefixes"]:
        rest = view[len(prefix):].strip()
        if view.startswith(prefix + " ") and rest[:1].isdigit():
            return label_id, section
    return None


def number_like(line):
    """A short line that is mostly a number, amount, quantity or code (few letters): '1', '$2,319.99', '8,22 kg', 'HN-1024'."""
    letters = sum(ch.isalpha() for ch in line)
    return bool(_NUMBER_LIKE.search(line)) and letters <= 4


def _overlap_y(a, b):
    return min(a[3], b[3]) - max(a[1], b[1]) > 0.5 * min(a[3] - a[1], b[3] - b[1])


def _union(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def _ref(block):
    return {"block_order": block["order"], "first_line": (lines_of(block) or [""])[0], "bbox": list(block["bbox"])}


def _unit(page):
    return (page.get("coordinates") or {}).get("unit", "pdf_points")


def _header_bands(blocks, lexicon):
    parsed = {}
    for b in blocks:
        ls = lines_of(b)
        cols = parse_header_lines(ls, lexicon["columns"])
        matched = [c for c, _ in cols if c]
        if matched and len(matched) >= 0.6 * len(cols):
            parsed[b["order"]] = cols
    candidates = sorted((b for b in blocks if b["order"] in parsed), key=lambda b: (b["bbox"][1], b["bbox"][0]))
    used, bands = set(), []
    for b in candidates:
        if b["order"] in used:
            continue
        band = sorted((c for c in candidates if c["order"] not in used and _overlap_y(c["bbox"], b["bbox"])),
                      key=lambda c: c["bbox"][0])
        columns = [(cid, raw, c["order"]) for c in band for cid, raw in parsed[c["order"]]]
        ids = [cid for cid, _, _ in columns if cid]
        if len(set(ids)) < MIN_COLUMNS or REQUIRED_COLUMN not in ids:
            continue
        used.update(c["order"] for c in band)
        bands.append({"blocks": band, "columns": columns, "bbox": _union([c["bbox"] for c in band])})
    return bands


def _body(page, blocks, band, next_top, lexicon):
    hx0, hy0, hx1, hy1 = band["bbox"]
    header_orders = {b["order"] for b in band["blocks"]}
    height = page.get("height") or 1
    candidates = sorted((b for b in blocks if b["order"] not in header_orders
                         and (b["bbox"][1] + b["bbox"][3]) / 2 > hy1 and b["bbox"][1] < next_top
                         and b["bbox"][2] >= hx0 - X_MARGIN and b["bbox"][0] <= hx1 + X_MARGIN),
                        key=lambda b: (b["bbox"][1], b["bbox"][0]))
    body, bottom, end = [], hy1, None
    for b in candidates:
        ls = lines_of(b)
        if (ls and _PAGE_MARKER.match(ls[-1])) or b["bbox"][1] >= FOOTER_FROM * height:
            end = {"reason": "page_end", "block_order": b["order"], "label_id": None}
            break
        section = section_of(ls[0], lexicon) if ls else None
        if section:
            end = {"reason": "section_label", "block_order": b["order"], "label_id": section[0], "section": section[1]}
            break
        if b["bbox"][1] - bottom > GAP_STOP:
            end = {"reason": "vertical_gap", "block_order": b["order"], "label_id": None}
            break
        body.append(b)
        bottom = max(bottom, b["bbox"][3])
    if end is None:
        end = {"reason": "next_table_header" if next_top != float("inf") else "page_end", "block_order": None, "label_id": None}
    end["page_number"] = page["page_number"]
    return body, end


def _rows(body, header_x0):
    bands = []
    for b in sorted(body, key=lambda b: (b["bbox"][1], b["bbox"][0])):
        if bands and b["bbox"][1] < bands[-1]["y1"] - 1:
            bands[-1]["blocks"].append(b)
            bands[-1]["y1"] = max(bands[-1]["y1"], b["bbox"][3])
        else:
            bands.append({"blocks": [b], "top": b["bbox"][1], "y1": b["bbox"][3]})
    rows = []
    for band in bands:
        primary = sorted((b for b in band["blocks"] if b["bbox"][1] <= band["top"] + ROW_TOP_TOLERANCE), key=lambda b: b["bbox"][0])
        secondary = [b for b in band["blocks"] if b not in primary]
        starts_row = (any(b["bbox"][0] <= header_x0 + LEFT_EDGE_TOLERANCE for b in primary)
                      or any(number_like(line) for b in primary for line in lines_of(b)))
        if starts_row:
            rows.append({"kind": "row", "primary": primary, "details": sorted(secondary, key=lambda b: b["bbox"][1])})
        elif rows:
            rows[-1]["details"].extend(sorted(band["blocks"], key=lambda b: b["bbox"][1]))
        else:
            rows.append({"kind": "unattached_text", "primary": primary, "details": secondary})
    out = []
    for i, r in enumerate(rows):
        blocks = r["primary"] + r["details"]
        out.append({"row_index": i, "kind": r["kind"], "blocks": [_ref(b) for b in r["primary"]],
                    "detail_blocks": [_ref(b) for b in r["details"]], "bbox": _union([b["bbox"] for b in blocks])})
    return out


def find_item_tables(pages, lexicon):
    """Item tables of the given Reading pages (text_readable pages only), in page order."""
    tables = []
    for page in pages:
        if _unit(page) != "pdf_points":
            continue
        blocks = [b for b in page["blocks"] if b.get("type") == "text" and (b.get("text") or "").strip()]
        bands = sorted(_header_bands(blocks, lexicon), key=lambda band: band["bbox"][1])
        for i, band in enumerate(bands):
            next_top = bands[i + 1]["bbox"][1] if i + 1 < len(bands) else float("inf")
            body, end = _body(page, blocks, band, next_top, lexicon)
            rows = _rows(body, band["bbox"][0])
            column_ids = [cid for cid, _, _ in band["columns"]]
            previous = tables[-1] if tables else None
            continues = None
            if (i == 0 and previous and previous["page_number"] == page["page_number"] - 1
                    and [c["column"] for c in previous["columns"]] == column_ids
                    and previous["end"]["reason"] in ("page_end", "vertical_gap")):
                continues = previous["table_id"]
            boxes = [band["bbox"]] + [r["bbox"] for r in rows]
            overlap = [t.get("index", n) for n, t in enumerate(page.get("tables", []))
                       if _overlap_y(t["bbox"], band["bbox"])]
            tables.append({
                "table_id": f"p{page['page_number']}_t{i + 1}", "page_number": page["page_number"],
                "method": "column_header_anchors_and_geometry",
                "header": {"block_orders": [b["order"] for b in band["blocks"]], "bbox": band["bbox"]},
                "columns": [{"index": n, "column": cid, "label_raw": raw, "block_order": order}
                            for n, (cid, raw, order) in enumerate(band["columns"])],
                "rows": rows, "row_count": sum(1 for r in rows if r["kind"] == "row"),
                "bbox": _union(boxes), "end": end, "continues": continues,
                "find_tables_header_overlap": overlap, "coordinate_unit": "pdf_points"})
    return tables


def block_roles(tables):
    """{(page_number, block_order): {"table_id", "part"}} for every block that belongs to an item table."""
    roles = {}
    for t in tables:
        for order in t["header"]["block_orders"]:
            roles[(t["page_number"], order)] = {"type": "item_table", "table_id": t["table_id"], "part": "header"}
        for r in t["rows"]:
            for b in r["blocks"]:
                roles[(t["page_number"], b["block_order"])] = {"type": "item_table", "table_id": t["table_id"],
                                                              "part": "row" if r["kind"] == "row" else "unattached_text",
                                                              "row_index": r["row_index"]}
            for b in r["detail_blocks"]:
                roles[(t["page_number"], b["block_order"])] = {"type": "item_table", "table_id": t["table_id"],
                                                              "part": "detail", "row_index": r["row_index"]}
    return roles

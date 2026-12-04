"""E1 - Candidate discovery: printed headings paired with the value printed next to them.

Input: Understanding's label matches (kind field_label) and zones/regions, plus Reading's pages. For every heading
found outside item tables and page furniture, the value is looked for in this order (layouts seen in train documents):

  same_block_next_line   'Label\\nValue' in one block (sidebar and two-line layouts)
  block_below_label      the heading is a block of its own; the value is the block just under it in the same column
                         (header grids: NUMBER / DATE / ... with the values one row lower)
  right_of_label         a block to the right on the same line
  (none)                 heading without a value: kept as such (field_states FS7: it never takes a neighbour's value)

A value is the text EXACTLY as read (lines kept, nothing removed or converted). A candidate says which heading it came
from and where both are; it does not yet say which field it is (header_fields.py does that per document type).
Cell shapes (shape_of) are used only to decide which column/slot a text CAN fit; a shape never gives a meaning.
"""
import re

from matching_view import fold

VALUE_GAP = 18.0          # pt; a value block starts at most this far below its heading (train documents: 4-6 pt)
COLUMN_TOLERANCE = 15.0   # pt
RIGHT_MAX = 200.0         # pt
FURNITURE = ("footer", "page_marker", "repeated")

_MONEY_SYMBOL = re.compile(r"[$€£¥]")
_CODE3 = re.compile(r"(?:^|[\s(])([A-Z]{3})(?=[\s)]|$)")
_NUMBER = re.compile(r"^[+\-]?\d[\d\s.,'’]*$")
_PERCENT = re.compile(r"^[+\-]?\d[\d\s.,]*\s?%$")
_DASH = re.compile(r"^[\-–—]$")
_UNIT_TOKEN = re.compile(r"^[A-Za-z]{1,5}\.?$")
_RANGE = re.compile(r"^\d[\d.,]*\s*-\s*\d[\d.,]*$")          # '20 - 450' (first line of a wrapped packaging text)


def lines_of(block):
    return [ln.strip() for ln in (block.get("text") or "").splitlines() if ln.strip()]


def shape_of(text):
    """Set of shapes a cell text can have (see config/extraction_rules.json shapes_note)."""
    t = (text or "").strip()
    shapes = set()
    if not t:
        return shapes
    compact = t.replace(" ", "")
    if _DASH.match(t):
        shapes.add("dash")
    if _PERCENT.match(t):
        shapes.add("percent")
    if any(ch.isdigit() for ch in t) and (_MONEY_SYMBOL.search(t) or _CODE3.search(t)):
        stripped = _CODE3.sub(" ", _MONEY_SYMBOL.sub("", t)).strip()
        if _NUMBER.match(stripped):
            shapes.add("money")
    if _NUMBER.match(t):
        shapes.add("number")
    has_digit, has_alpha = any(ch.isdigit() for ch in t), any(ch.isalpha() for ch in t)
    all_digits = compact.isdigit()
    if (" " not in t and len(compact) >= 3 and has_digit and "money" not in shapes and "percent" not in shapes
            and (has_alpha or "-" in t or "/" in t or all_digits)):
        shapes.add("code")                           # 'AB-1001', 'PD-T852', and numeric codes such as '034'
    if _UNIT_TOKEN.match(t):
        shapes.add("unit_token")
    if _RANGE.match(t):
        shapes.add("range")
    if has_alpha and "code" not in shapes:          # an item code ('AB-1001') is not description text
        shapes.add("text")
    return shapes


def first_value_line(lines):
    """The value printed under/after a heading: its first line, joined with the next line when the first ends with a
    hyphen (a code broken at a hyphen, guide 6.3; the raw text keeps the line break). Returns (value, remaining lines)."""
    if not lines:
        return None, []
    i, value = 0, lines[0]
    while value.endswith("-") and i + 1 < len(lines):
        i += 1
        value = value + "\n" + lines[i]
    return value, lines[i + 1:]


def evidence(document_id, page, block, quote, zone_entry=None, method=None):
    return {"document_id": document_id, "document_version": None, "page_number": page["page_number"],
            "block_orders": [block["order"]], "block_no": block.get("block_no"), "quote": quote,
            "bbox": list(block["bbox"]), "location_precision": "block",
            "zone": (zone_entry or {}).get("zone"), "region": (zone_entry or {}).get("region", {}).get("type"),
            "text_source": block.get("source") or page.get("text_source") or "text_layer", "method": method}


def grid_heading(page_number, block, blocks, heading_only):
    """A heading-only block with at least two other heading-only blocks on the same horizontal band (a header grid:
    NUMBER | DATE | ORDER NO. | ...). Its value cell may wrap, so all the cell's lines are the value."""
    if block["order"] not in heading_only:
        return False
    x0, y0, x1, y1 = block["bbox"]
    siblings = [o for o in heading_only if o != block["order"] and o in blocks
                and min(blocks[o]["bbox"][3], y1) - max(blocks[o]["bbox"][1], y0) > 0.5 * min(blocks[o]["bbox"][3] - blocks[o]["bbox"][1], y1 - y0)]
    return len(siblings) >= 2


def _starts_with_label(page_number, block, label_starts):
    return (page_number, block["order"]) in label_starts


def find_candidates(reading, understanding):
    """List of heading/value candidates: {label_id, label_quote, label_residue, value_raw, method, evidence...}."""
    pages = {p["page_number"]: p for p in reading.get("pages", [])}
    out = []
    for upage in understanding.get("pages", []):
        page = pages[upage["page_number"]]
        blocks = {b["order"]: b for b in page["blocks"] if b.get("type") == "text" and (b.get("text") or "").strip()}
        zones = {e["block_order"]: e for e in upage["zones"]}
        label_starts, heading_only, block_label_lines = set(), set(), {}
        for m in upage["label_matches"]:
            first = fold((lines_of(blocks[m["block_order"]]) or [""])[0]) if m["block_order"] in blocks else ""
            if m["match"] == "block_exact" or fold(m["quote"]) == first:
                label_starts.add((upage["page_number"], m["block_order"]))
            if m["match"] == "block_exact" and m["kind"] == "field_label":
                heading_only.add(m["block_order"])          # field headings only: party headings head address blocks
            block_label_lines.setdefault(m["block_order"], set()).add(fold(m["quote"]))
        for m in upage["label_matches"]:
            if m["kind"] != "field_label" or m["block_order"] not in blocks:
                continue
            zone = zones.get(m["block_order"], {})
            if zone.get("zone") in FURNITURE or zone.get("region", {}).get("type") == "item_table":
                continue
            block = blocks[m["block_order"]]
            ls = lines_of(block)
            idx = next((i for i, ln in enumerate(ls) if ln == m["quote"] or fold(ln) == fold(m["quote"])), None)
            residue = None
            if m["match"] == "line_prefix":                       # 'Tax 8%' -> residue '8%' (kept raw, as printed)
                residue = m["quote"][len(re.match(r"^\D*", m["quote"]).group(0)):].strip() or None
            cand = {"label_id": m["label_id"], "label_quote": m["quote"], "label_residue": residue, "match": m["match"],
                    "page_number": page["page_number"], "label_block_order": block["order"],
                    "label_evidence": evidence(reading.get("document_id"), page, block, m["quote"], zone),
                    "value_raw": None, "method": None, "value_evidence": None, "alternatives": []}
            if m["match"] in ("line_exact", "line_prefix") and idx is not None and idx + 1 < len(ls):
                # 'Heading\nValue' block: every following line up to the next heading line is the value (a value wrapped
                # in a narrow column: 'Date\nFebruary 25,\n2025'); lines after another heading are not taken
                taken = []
                for ln in ls[idx + 1:]:
                    if fold(ln) in block_label_lines.get(block["order"], set()):
                        break
                    taken.append(ln)
                nxt, rest = ("\n".join(taken), ls[idx + 1 + len(taken):]) if taken else (None, ls[idx + 1:])
                if nxt is None:
                    out.append({**cand, "method": "label_without_value"})
                    continue
                cand["value_block_rest"] = rest or None             # further lines of the block are kept, not dropped
                cand.update(value_raw=nxt, method="same_block_next_line",
                            value_evidence=evidence(reading.get("document_id"), page, block, nxt, zone, "same_block_next_line"))
                out.append(cand)
                continue
            if m["match"] in ("line_exact", "line_prefix") and idx is not None and idx + 1 == len(ls) and len(ls) > 1:
                out.append({**cand, "method": "label_without_value"})          # last line of a block of labels
                continue
            lx0, ly0, lx1, ly1 = block["bbox"]
            near = []
            for order, b in blocks.items():
                if order == block["order"] or zones.get(order, {}).get("region", {}).get("type") == "item_table":
                    continue
                gap = b["bbox"][1] - ly1
                if -2 <= gap <= VALUE_GAP and abs(b["bbox"][0] - lx0) <= COLUMN_TOLERANCE and not _starts_with_label(page["page_number"], b, label_starts):
                    near.append((gap, abs(b["bbox"][0] - lx0), b, "block_below_label"))
            if not near:
                for order, b in blocks.items():
                    same_line = min(b["bbox"][3], ly1) - max(b["bbox"][1], ly0) > 0.5 * min(b["bbox"][3] - b["bbox"][1], ly1 - ly0)
                    if (order != block["order"] and same_line and 0 <= b["bbox"][0] - lx1 <= RIGHT_MAX
                            and not _starts_with_label(page["page_number"], b, label_starts)
                            and zones.get(order, {}).get("region", {}).get("type") != "item_table"):
                        near.append((b["bbox"][0] - lx1, 0.0, b, "right_of_label"))
            if not near:
                out.append({**cand, "method": "label_without_value"})
                continue
            near.sort(key=lambda t: (t[0], t[1]))
            gap, dx, b, method = near[0]
            if method == "block_below_label" and grid_heading(page["page_number"], block, blocks, heading_only):
                value, rest = "\n".join(lines_of(b)), []             # a header-grid cell: a wrapped value keeps all its lines
                cand["in_header_grid"] = True
            else:
                value, rest = first_value_line(lines_of(b))
            cand["value_block_rest"] = rest or None                 # e.g. a sentence printed under the payment terms
            cand.update(value_raw=value, method=method,
                        value_evidence=evidence(reading.get("document_id"), page, b, value, zones.get(b["order"]), method))
            ties = [t for t in near[1:] if abs(t[0] - gap) <= 2.0 and abs(t[1] - dx) <= 2.0]
            cand["alternatives"] = ["\n".join(lines_of(t[2])) for t in ties]
            out.append(cand)
    return out

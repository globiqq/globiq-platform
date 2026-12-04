"""U2 - Zone detection (geometry only, no ML, no meaning).

Labels every text block of a page with a *position-based* zone, using the block
boxes and table boxes that Reading produced:

  page_marker  text like "Page 2 / 3" (page furniture, not data)
  footer       below FOOTER_FROM of the page height
  repeated     the same block (same text, same position) on 2+ pages: repeated
               headers/letterhead, not data
  table        the block lies inside a table box found by Reading, or (OI-22 fix) belongs to an item table found by
               table_regions.py from column headings: header, rows and their detail lines
  above_table  on a page that has a table, above the first table
  below_table  on a page that has a table, below the last table (totals/summary
               candidates; geometry cannot say more)
  body         on a page without any table, or between two tables

`title_region` is a separate flag: the block starts in the top TITLE_UNTIL of the
page and is not inside a table. A document title is looked for only there.

The zone says WHERE a block is, never WHAT it means. Party blocks, totals and
items are not decided here (regions are added by pipeline.py from table_regions.py and party_roles.py). FOOTER_FROM / TITLE_UNTIL are operational
heuristics chosen here, not from the project documents.
"""
import re

TITLE_UNTIL = 0.40   # fraction of page height; titles were seen up to 0.33 in the train documents read so far
FOOTER_FROM = 0.94   # fraction of page height
_PAGE_MARKER = re.compile(r"^\s*(page|p\.?)\s*\d+\s*(/|of|sur)\s*\d+\s*$", re.IGNORECASE)


def _inside(bbox, box):
    cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    return box[0] <= cx <= box[2] and box[1] <= cy <= box[3]


def _unit(page):
    """Coordinate unit of a page's block boxes. A plain Reading page has no 'coordinates' field: its boxes are PDF points.
    OCR pages (merged by ocr_integration) say "image_pixels". Absolute positions are only ever compared inside one unit."""
    return (page.get("coordinates") or {}).get("unit", "pdf_points")


def _repeated_keys(pages):
    """Keys (text, rounded y, unit) that occur on at least two pages. The unit keeps pixels and points apart."""
    seen = {}
    for page in pages:
        keys = set()
        for b in page["blocks"]:
            if b.get("type") == "text" and (b.get("text") or "").strip():
                keys.add((" ".join(b["text"].split()).casefold(), round(b["bbox"][1] / 5), _unit(page)))
        for k in keys:
            seen[k] = seen.get(k, 0) + 1
    return {k for k, n in seen.items() if n >= 2}


def detect_zones(pages, item_tables=None):
    """pages: Reading page dicts (only pages that are text_readable). Returns {page_number: [zone entries]}.
    item_tables: optional output of table_regions.find_item_tables; without it the behaviour is the Phase 1 one."""
    repeated = _repeated_keys(pages) if len(pages) > 1 else set()
    item_tables = item_tables or []
    in_item_table = {(t["page_number"], order) for t in item_tables for order in t["header"]["block_orders"]}
    in_item_table |= {(t["page_number"], b["block_order"]) for t in item_tables for r in t["rows"]
                      for b in r["blocks"] + r["detail_blocks"]}
    result = {}
    for page in pages:
        height = page.get("height") or 1
        found = [t["bbox"] for t in page.get("tables", [])]                 # PyMuPDF find_tables boxes (Reading)
        tables = found + [t["bbox"] for t in item_tables if t["page_number"] == page["page_number"]]
        first_top = min((t[1] for t in tables), default=None)
        last_bottom = max((t[3] for t in tables), default=None)
        entries = []
        for b in page["blocks"]:
            if b.get("type") != "text" or not (b.get("text") or "").strip():
                continue
            text, bbox = b["text"], b["bbox"]
            key = (" ".join(text.split()).casefold(), round(bbox[1] / 5), _unit(page))
            in_table = (page["page_number"], b["order"]) in in_item_table or any(_inside(bbox, t) for t in found)
            if _PAGE_MARKER.match(text.strip()):
                zone = "page_marker"
            elif bbox[1] >= FOOTER_FROM * height:
                zone = "footer"
            elif key in repeated:
                zone = "repeated"
            elif in_table:
                zone = "table"
            elif tables and bbox[3] <= first_top:
                zone = "above_table"
            elif tables and bbox[1] >= last_bottom:
                zone = "below_table"
            else:
                zone = "body"
            entries.append({"block_order": b["order"], "zone": zone,
                            "title_region": bool(bbox[1] < TITLE_UNTIL * height and not in_table)})
        result[page["page_number"]] = entries
    return result

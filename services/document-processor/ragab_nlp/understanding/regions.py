"""Region of every block (OI-22): WHAT kind of document region a block belongs to, next to the position zone.

Region types, in order of precedence (the first that applies wins):
  item_table      header, row, detail or unattached_text of an item table (table_regions.py)
  page_furniture  footer, page marker or a block repeated on several pages (zone_detector.py)
  party           a party heading or the block linked to it (party_roles.py)
  issuer          the issuer candidate block (party_roles.py), when resolved or ambiguous
  document_title  a block carrying the document title in the title region
  summary         a block that starts with a summary heading (Subtotal, Total, Packages, Tax 8%, ...)
  section         a notes/signature heading (NOTES, PAYMENT TERMS, ...) or the block directly under it
  metadata        a block that starts with a header field heading (Number, Date, ...), the value block under a
                  heading-only block, or a block inside a find_tables box that is not an item table (the header grid)
  unassigned      none of the above: no evidence for a region, so none is claimed

A region says what a block is FOR; it reads no value and assigns no field. All references are block orders of the
Reading page, unchanged.
"""
from matching_view import fold
import table_regions

BELOW_GAP = 18.0       # pt; a value/content block starts at most this far below its heading (operational)
COLUMN_TOL = 15.0      # pt


def _inside(bbox, box):
    cx, cy = (bbox[0] + bbox[2]) / 2, (bbox[1] + bbox[3]) / 2
    return box[0] <= cx <= box[2] and box[1] <= cy <= box[3]


def assign_regions(pages, zones, matches, item_tables, parties):
    table_roles = table_regions.block_roles(item_tables)
    party_label = {(r["page_number"], r["label_block_order"]): r["region_id"] for r in parties["regions"]}
    party_value = {}
    for r in parties["regions"]:
        if r["value"]:
            party_value.setdefault((r["page_number"], r["value"]["block_order"]), []).append(r["region_id"])
    issuer = parties["issuer"]
    issuer_key = ((issuer["candidate"]["page_number"], issuer["candidate"]["block_order"])
                  if issuer["outcome"] in ("resolved", "ambiguous") and issuer["candidate"] else None)
    first_line_label = {}
    for m in matches:
        key = (m["page_number"], m["block_order"])
        first_line_label.setdefault(key, []).append(m)
    zone_entry = {(page, e["block_order"]): e for page, entries in zones.items() for e in entries}
    out = {}
    for page in pages:
        blocks = {b["order"]: b for b in page["blocks"] if b.get("type") == "text" and (b.get("text") or "").strip()}
        heading_kind = {}
        for order, b in blocks.items():
            first = fold((table_regions.lines_of(b) or [""])[0])
            for m in first_line_label.get((page["page_number"], order), []):
                if m["match"] == "block_exact" or fold(m["quote"]) == first:
                    heading_kind.setdefault(order, []).append(m)
        found = [t["bbox"] for t in page.get("tables", [])]
        regions = {}
        for order, b in blocks.items():
            key = (page["page_number"], order)
            zone = zone_entry.get(key, {})
            heads = heading_kind.get(order, [])
            region = None
            if key in table_roles:
                region = dict(table_roles[key])
            elif zone.get("zone") in ("footer", "page_marker", "repeated"):
                region = {"type": "page_furniture", "detail": zone["zone"]}
            elif key in party_label:
                region = {"type": "party", "part": "label", "region_id": party_label[key]}
            elif key in party_value:
                region = {"type": "party", "part": "value", "region_id": party_value[key][0], "also": party_value[key][1:]}
            elif key == issuer_key:
                region = {"type": "issuer", "outcome": issuer["outcome"]}
            elif any(m["kind"] == "document_title" for m in heads) and zone.get("title_region"):
                region = {"type": "document_title"}
            elif any(m.get("section") == "summary" for m in heads):
                region = {"type": "summary", "label_id": next(m["label_id"] for m in heads if m.get("section") == "summary")}
            elif any(m.get("section") in ("notes", "signatures") for m in heads):
                m = next(m for m in heads if m.get("section") in ("notes", "signatures"))
                region = {"type": "section", "section": m["section"], "part": "heading", "label_id": m["label_id"]}
            elif any(m["kind"] == "field_label" for m in heads):
                region = {"type": "metadata", "part": "label_value" if len(table_regions.lines_of(b)) > 1 else "label"}
            elif any(_inside(b["bbox"], box) for box in found):
                region = {"type": "metadata", "part": "grid_cell"}
            regions[order] = region
        # content under a heading-only block (a section text, or a header-grid value)
        for order, b in blocks.items():
            if regions[order] is not None:
                continue
            for h_order, h in blocks.items():
                hr = regions.get(h_order)
                if not hr or h_order == order or hr.get("part") not in ("heading", "label"):
                    continue
                gap = b["bbox"][1] - h["bbox"][3]
                if -2 <= gap <= BELOW_GAP and abs(b["bbox"][0] - h["bbox"][0]) <= COLUMN_TOL:
                    regions[order] = ({"type": "section", "section": hr["section"], "part": "content", "heading_block": h_order}
                                      if hr["type"] == "section" else {"type": "metadata", "part": "value", "heading_block": h_order})
                    break
        out[page["page_number"]] = {o: (r or {"type": "unassigned"}) for o, r in regions.items()}
    return out

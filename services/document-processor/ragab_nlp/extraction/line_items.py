"""E3 - Item rows: which cell belongs to which column, without shifting values silently.

Input: Understanding's item tables (header columns, rows with their blocks and detail blocks) and Reading's blocks.
Reading gives one box per BLOCK, not per line, so a cell's column cannot be read from its x position. Instead:

  1. cells     the lines of a row's blocks, blocks from left to right, lines in order. A line ending with '-' is joined
               with the next line of the same block (an item code broken at a hyphen, guide 6.3); the raw text keeps
               the line break.
  2. alignment every way of giving the cells, IN ORDER, to the columns, IN ORDER, such that every cell is used, a column
               gets at most one cell and each cell's shape fits its column (config/extraction_rules.json item_columns).
               Columns may stay empty: an empty cell prints nothing. Only when no such alignment exists, the description
               column may take several consecutive lines of one block (a wrapped description); `alignment_basis` says
               which of the two was needed.
  3. decision  a column whose cell is the same in EVERY possible alignment is resolved; otherwise it is ambiguous and
               the competing assignments are kept. No possible alignment -> the row is `unaligned` and its cells are
               kept raw, in order, with no column claimed.

  4. positions when several alignments remain, column START positions learned from the fully resolved rows of the
               same table narrow them: a block that starts where a known column starts begins in that column (Reading
               gives the box of each block, so a block's x0 is where its first cell starts). If nothing is learned, or
               the constraint would remove every alignment, nothing is narrowed.

So an empty cell can never move a value into its neighbour's column: if two columns could hold a value, both are
reported ambiguous. Detail blocks under a row are item_additional_description of that row, never a new item.
Repeated headers on continuation pages are headers (Understanding), never rows. Values are raw; nothing is converted.
"""
from candidate_matcher import evidence, lines_of, shape_of

MAX_ALIGNMENTS = 64


def _cells(row, blocks):
    cells = []
    for ref in row["blocks"]:
        block = blocks[ref["block_order"]]
        ls = lines_of(block)
        i = 0
        while i < len(ls):
            raw = ls[i]
            while raw.endswith("-") and i + 1 < len(ls):
                i += 1
                raw = raw + "\n" + ls[i]
            cells.append({"raw": raw, "shapes": shape_of(raw.replace("\n", "")), "block_order": block["order"]})
            i += 1
    return cells


def _fits(cell, spec):
    allowed = set(spec["shapes"])
    return "any" in allowed or bool(cell["shapes"] & allowed)


def _alignments(cells, columns, specs, allow_multi_line):
    results = []

    def walk(ci, ki, assigned):
        if len(results) >= MAX_ALIGNMENTS:
            return
        if ci == len(cells):
            results.append(dict(assigned))
            return
        if ki == len(columns):
            return
        spec = specs[ki]
        walk(ci, ki + 1, assigned)                                    # column ki stays empty
        if _fits(cells[ci], spec):
            end = ci + 1
            while True:
                assigned[ki] = (ci, end)
                walk(end, ki + 1, assigned)
                del assigned[ki]
                if not allow_multi_line or not spec.get("multi_line") or end >= len(cells) or cells[end]["block_order"] != cells[ci]["block_order"] \
                        or not _fits(cells[end], spec):
                    break
                end += 1

    walk(0, 0, {})
    # an item row has a description (record_requirements line_item_row): when some alignment fills the description
    # column, alignments that leave it empty are not kept
    desc = [ki for ki, c in enumerate(columns) if c["column"] == "col_description"]
    if desc and any(a.get(desc[0]) for a in results):
        results = [a for a in results if a.get(desc[0])]
    return results


def _column_spec(column, rules):
    spec = rules["item_columns"].get(column["column"] or "unknown", rules["item_columns"]["unknown"])
    return spec


def _field_for(spec, raw_shapes):
    if spec.get("field"):
        return spec["field"]
    for shape, field in (spec.get("by_shape") or {}).items():
        if shape in raw_shapes:
            return field
    return None


ANCHOR_TOLERANCE = 3.0   # pt; a block starting this close to a learned column start begins in that column


def _decided(aligns, n_columns):
    """{column index: (ci, end) or None} for the columns whose assignment is the same in every alignment."""
    out = {}
    for ki in range(n_columns):
        choices = {a.get(ki) for a in aligns}
        if len(choices) == 1:
            out[ki] = next(iter(choices))
    return out


def _learn_anchors(prepared):
    """Column start positions learned from the RESOLVED rows of the same table: for every block of such a row, the x0
    of the block is where its first cell's column starts. Only positions that point to one single column are kept."""
    seen = {}
    for item in prepared:
        if not item["aligns"]:
            continue
        decided = _decided(item["aligns"], item["n_columns"])
        if len(decided) != item["n_columns"]:
            continue                                            # only fully resolved rows teach positions
        for ki, span in decided.items():
            if span is None:
                continue
            cell = item["cells"][span[0]]
            if cell["first_in_block"]:
                seen.setdefault(round(cell["block_x0"]), set()).add(ki)
    return {x: next(iter(ks)) for x, ks in seen.items() if len(ks) == 1}


def _apply_anchors(item, anchors):
    """Keep only alignments where every block whose start matches a learned column start begins in that column."""
    if not anchors or len(item["aligns"]) < 2:
        return item["aligns"], False
    constraints = []
    for ci, cell in enumerate(item["cells"]):
        if not cell["first_in_block"]:
            continue
        hits = {k for x, k in anchors.items() if abs(x - cell["block_x0"]) <= ANCHOR_TOLERANCE}
        if len(hits) == 1:
            constraints.append((ci, next(iter(hits))))
    if not constraints:
        return item["aligns"], False
    kept = [a for a in item["aligns"] if all(a.get(k) is not None and a[k][0] == ci for ci, k in constraints)]
    return (kept, True) if kept else (item["aligns"], False)


def extract_rows(reading, understanding, rules):
    pages = {p["page_number"]: p for p in reading.get("pages", [])}
    zones = {(p["page_number"], e["block_order"]): e for p in understanding.get("pages", []) for e in p["zones"]}
    chains, by_id = [], {}
    for t in understanding.get("item_tables", []):
        if t.get("continues") and t["continues"] in by_id:
            chain = by_id[t["continues"]]
        else:
            chain = {"table_ids": [], "columns": t["columns"], "rows": [], "_prepared": []}
            chains.append(chain)
        chain["table_ids"].append(t["table_id"])
        by_id[t["table_id"]] = chain
        page = pages[t["page_number"]]
        blocks = {b["order"]: b for b in page["blocks"] if b.get("type") == "text"}
        specs = [_column_spec(c, rules) for c in t["columns"]]
        for row in t["rows"]:
            cells = _cells(row, blocks)
            seen_blocks = set()
            for c in cells:
                c["block_x0"] = blocks[c["block_order"]]["bbox"][0]
                c["first_in_block"] = c["block_order"] not in seen_blocks
                seen_blocks.add(c["block_order"])
            aligns, basis = [], None
            if row["kind"] == "row":
                aligns, basis = _alignments(cells, t["columns"], specs, False), "one_line_per_cell"
                if not aligns:
                    aligns, basis = _alignments(cells, t["columns"], specs, True), "wrapped_description_allowed"
            chain["_prepared"].append({"table": t, "row": row, "page": page, "blocks": blocks, "specs": specs, "cells": cells,
                                       "aligns": aligns, "basis": basis, "n_columns": len(t["columns"])})
    for chain in chains:
        anchors = _learn_anchors(chain["_prepared"])
        for item in chain.pop("_prepared"):
            aligns, narrowed = _apply_anchors(item, anchors)
            basis = (item["basis"] + ("+column_starts_learned_from_resolved_rows" if narrowed else "")) if item["basis"] else None
            chain["rows"].append(_finish_row(reading, zones, item, aligns, basis))
        chain["row_count"] = sum(1 for r in chain["rows"] if r["kind"] == "row")
        chain["column_ids"] = [c["column"] for c in chain["columns"]]
        chain["learned_column_starts"] = {str(x): chain["columns"][k]["column"] for x, k in sorted(anchors.items())}
    return chains


def _finish_row(reading, zones, item, aligns, basis):
    t, row, page, blocks, specs, cells = item["table"], item["row"], item["page"], item["blocks"], item["specs"], item["cells"]
    out_row = {"row_id": f"{t['table_id']}_r{row['row_index'] + 1}", "page_number": t["page_number"],
               "table_id": t["table_id"], "kind": row["kind"], "alignment": None, "alignment_count": len(aligns),
               "alignment_basis": basis if aligns else None,
               "cells": [], "unassigned_cells": [], "details": [], "fields": {}}
    if not aligns:
        out_row["alignment"] = "unaligned" if row["kind"] == "row" else "not_an_item_row"
        out_row["unassigned_cells"] = [{"raw": c["raw"], "evidence": evidence(reading.get("document_id"), page,
                                        blocks[c["block_order"]], c["raw"], zones.get((page["page_number"], c["block_order"])), "row_cell")}
                                       for c in cells]
    else:
        ambiguous = False
        for ki, column in enumerate(t["columns"]):
            choices = {a.get(ki) for a in aligns}
            spec = specs[ki]
            if choices == {None}:
                out_row["cells"].append({"column": column["column"], "column_label": column["label_raw"], "field_id": spec.get("field"),
                                         "raw_value": None, "state": "not_present", "note": "empty cell: nothing printed"})
                continue
            if len(choices) == 1:
                ci, end = next(iter(choices))
                raw = "\n".join(c["raw"] for c in cells[ci:end])
                block = blocks[cells[ci]["block_order"]]
                shapes = shape_of(raw.replace("\n", ""))
                state, note = "extracted", None
                if "dash" in shapes:
                    state, note = "not_present", "a printed dash: an empty cell, not a stated zero (guide 6.4)"
                out_row["cells"].append({"column": column["column"], "column_label": column["label_raw"],
                                         "field_id": _field_for(spec, shapes), "raw_value": raw, "state": state, "note": note,
                                         "evidence": evidence(reading.get("document_id"), page, block, raw,
                                                              zones.get((page["page_number"], block["order"])), "column_alignment")})
                continue
            ambiguous = True
            options = []
            for choice in sorted(choices, key=lambda c: (c is None, c)):
                options.append(None if choice is None else "\n".join(c["raw"] for c in cells[choice[0]:choice[1]]))
            out_row["cells"].append({"column": column["column"], "column_label": column["label_raw"], "field_id": spec.get("field"),
                                     "raw_value": None, "state": "ambiguous",
                                     "ambiguity_reason": "the cells do not match the columns one to one and this cell could belong to more than one column",
                                     "alternatives": options})
        out_row["alignment"] = "ambiguous" if ambiguous else "resolved"
    for ref in row["detail_blocks"]:
        block = blocks[ref["block_order"]]
        raw = "\n".join(lines_of(block))
        out_row["details"].append({"field_id": "item_additional_description", "raw_value": raw, "state": "extracted",
                                   "evidence": evidence(reading.get("document_id"), page, block, raw,
                                                        zones.get((page["page_number"], block["order"])), "detail_below_row")})
    for cell in out_row["cells"]:
        if cell.get("field_id"):
            out_row["fields"].setdefault(cell["field_id"], cell)
    return out_row

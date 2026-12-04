"""U5 - Party regions, party roles and semantic context (Understanding Phase 3).

Three separate steps, so a label is never confused with a role:

  1. regions  every party heading (label_vocabulary kind party_label) is linked to the block that holds its party:
              the rest of the same block ("Carrier\\nName"), else the nearest block just below it in the same column,
              else a block to its right on the same line. Two equally near candidates -> association "ambiguous".
  2. issuer   the party printing the document header WITHOUT a heading, chosen from evidence (a contact/address block
              next to it, a legal form such as Ltd/SAS, the same name printed elsewhere); position only limits where
              candidates are looked for. Fewer than two kinds of evidence -> not "resolved".
  3. roles    a commercial role (config/party_role_rules.json) comes ONLY from an explicit role heading (CONSIGNEE,
              SUPPLIER, VENDOR, ...) or from a document-type convention (guide 05 6.2, a proposal). Per role the outcome
              is resolved / ambiguous / unresolved / conflicting_evidence. An unresolved document type gives no
              convention-based role. Consignee is never the buyer; SHIP TO never gives a role; a manufacturer is not the
              supplier.

Every region and role candidate keeps page number, block order, the raw first line and the block box (Reading's
coordinates, PDF points; a line-level box does not exist in Reading's output, so the location is the block's box).
Nothing here extracts a field value: the name line is quoted so Extraction and evidence can use it.
"""
import json
import re
from pathlib import Path

from matching_view import fold

LABEL_KINDS = {"party_label", "field_label", "section_label", "column_header", "document_title", "supporting"}
_LOGO = re.compile(r"^[A-Z]{1,4}$")


def load_rules(path):
    rules = json.loads(Path(path).read_text(encoding="utf-8"))
    LEGAL_FORMS.update(rules["issuer_evidence"]["legal_forms"])
    return rules


def lines_of(block):
    return [ln.strip() for ln in (block.get("text") or "").splitlines() if ln.strip()]


def _blocks(page):
    return {b["order"]: b for b in page["blocks"] if b.get("type") == "text" and (b.get("text") or "").strip()}


def grid_heading(page_number, block, blocks, field_headings):
    """True when a heading-only block has at least two FIELD headings (NUMBER, DATE, ...: kind field_label, heading-only
    blocks) on the same horizontal band: a header grid (NUMBER | DATE | ... | CARRIER), whose value cell may wrap over
    several lines. A party heading next to other party headings (BILL TO | SHIP TO, VENDOR | DELIVER TO) heads an
    address block instead: its first line is the name."""
    heading_only = set(field_headings) | {block["order"]}
    x0, y0, x1, y1 = block["bbox"]
    siblings = [o for o in heading_only if o != block["order"] and o in blocks
                and min(blocks[o]["bbox"][3], y1) - max(blocks[o]["bbox"][1], y0) > 0.5 * min(blocks[o]["bbox"][3] - blocks[o]["bbox"][1], y1 - y0)]
    return block["order"] in heading_only and len(siblings) >= 2


def _labelled_blocks(matches):
    """{(page, block)}: blocks whose WHOLE text, or whose first line, is a known label of any kind."""
    out = set()
    for m in matches:
        if m["kind"] in LABEL_KINDS and m["match"] in ("block_exact", "line_exact", "line_prefix"):
            out.add((m["page_number"], m["block_order"], m["match"], fold(m["quote"])))
    return out


def _starts_with_label(page_number, block, labelled):
    first = fold((lines_of(block) or [""])[0])
    return any(p == page_number and o == block["order"] and (how == "block_exact" or q == first) for p, o, how, q in labelled)


LEGAL_FORMS = set()        # filled from config/party_role_rules.json issuer_evidence.legal_forms by load_rules


def name_lines(lines):
    """The party's name: the first line, plus the next line when that line holds ONLY legal-form words ('Ltd', 'SAS'):
    a name wrapped before its legal form ('Meridian Components & Co.' / 'Ltd'). Any other second line is an address or a
    tagline and is not taken. The raw text keeps the line break."""
    if not lines:
        return None
    words = fold(lines[1]).split() if len(lines) > 1 else []
    if words and all(w in LEGAL_FORMS for w in words):
        return lines[0] + "\n" + lines[1]
    return lines[0]


def _value_ref(block, lines, same_block=False):
    """first_line = the party's name text. In a 'Heading\\nName' block (same_block) every remaining line belongs to the
    value (a carrier name wrapped in a narrow column: 'Cargo\\nTransport 5'); in a block under a heading the first line
    is the name and the rest is the address."""
    name = "\n".join(lines) if same_block else name_lines(lines)
    return {"block_order": block["order"], "lines": lines, "first_line": name or None, "bbox": list(block["bbox"])}


def find_party_regions(pages, matches, rules, table_blocks=frozenset()):
    assoc = rules["association"]
    labelled = _labelled_blocks(matches)
    regions = []
    for m in matches:
        if m["kind"] != "party_label" or (m["page_number"], m["block_order"]) in table_blocks:
            continue
        page = next(p for p in pages if p["page_number"] == m["page_number"])
        blocks = _blocks(page)
        label_block = blocks[m["block_order"]]
        ls = lines_of(label_block)
        idx = next((i for i, ln in enumerate(ls) if fold(ln) == fold(m["quote"])), None)
        region = {"region_id": f"party_p{m['page_number']}_b{m['block_order']}_{m['label_id']}", "label_id": m["label_id"],
                  "label_quote": m["quote"], "page_number": m["page_number"], "label_block_order": m["block_order"],
                  "label_bbox": list(label_block["bbox"]), "text_source": m.get("text_source"),
                  "value": None, "method": None, "association": "no_value", "alternatives": []}
        if m["match"] == "line_exact" and idx is not None and idx + 1 < len(ls):
            rest = ls[idx + 1:]
            region.update(value=_value_ref(label_block, rest, same_block=True), method="same_block", association="resolved")
            regions.append(region)
            continue
        lx0, ly0, lx1, ly1 = label_block["bbox"]
        below = []
        for order, b in blocks.items():
            if order == label_block["order"] or (m["page_number"], order) in table_blocks:
                continue
            x0, y0, x1, y1 = b["bbox"]
            gap = y0 - ly1
            same_column = abs(x0 - lx0) <= assoc["column_tolerance_pt"]
            if -2 <= gap <= assoc["value_gap_pt"] and same_column and not _starts_with_label(m["page_number"], b, labelled):
                below.append((gap, abs(x0 - lx0), b))
        method = "block_below_label"
        if not below:
            for order, b in blocks.items():
                x0, y0, x1, y1 = b["bbox"]
                same_line = min(y1, ly1) - max(y0, ly0) > 0.5 * min(y1 - y0, ly1 - ly0)
                if (order != label_block["order"] and same_line and 0 <= x0 - lx1 <= assoc["right_of_label_max_pt"]
                        and not _starts_with_label(m["page_number"], b, labelled)):
                    below.append((x0 - lx1, 0.0, b))
            method = "right_of_label"
        if below:
            below.sort(key=lambda t: (t[0], t[1]))
            best = below[0]
            ties = [t for t in below[1:] if t[0] - best[0] <= assoc["tie_tolerance_pt"] and t[1] - best[1] <= assoc["tie_tolerance_pt"]]
            field_headings = {x["block_order"] for x in matches if x["page_number"] == m["page_number"]
                              and x["kind"] == "field_label" and x["match"] == "block_exact"}
            in_grid = grid_heading(m["page_number"], label_block, blocks, field_headings)
            region["in_header_grid"] = in_grid
            region.update(value=_value_ref(best[2], lines_of(best[2]), same_block=in_grid), method=method,
                          association="ambiguous" if ties else "resolved",
                          alternatives=[_value_ref(t[2], lines_of(t[2])) for t in ties])
        regions.append(region)
    return regions


def _has_contact(lines, markers):
    joined = " ".join(lines).casefold()
    return any(mk in joined for mk in markers) or bool(re.search(r"\b\d{4,6}\b", joined))


def find_issuer(pages, matches, regions, item_tables, zones, rules):
    """The header party printed without a heading, on the first readable page. Returns an outcome with evidence."""
    ev_rules = rules["issuer_evidence"]
    page = pages[0]
    blocks = _blocks(page)
    labelled = _labelled_blocks(matches)
    zone_of = {e["block_order"]: e for e in zones.get(page["page_number"], [])}
    limits = [r["label_bbox"][1] for r in regions if r["page_number"] == page["page_number"]]
    limits += [t["header"]["bbox"][1] for t in item_tables if t["page_number"] == page["page_number"]]
    limits += [t["bbox"][1] for t in page.get("tables", [])]
    limit = min(limits) if limits else 0.40 * (page.get("height") or 842)
    region_blocks = {r["value"]["block_order"] for r in regions if r["value"] and r["page_number"] == page["page_number"]}
    candidates = []
    for order, b in blocks.items():
        ls = lines_of(b)
        first = name_lines(ls) or ""
        if b["bbox"][1] >= limit or order in region_blocks or zone_of.get(order, {}).get("zone") in ("footer", "page_marker"):
            continue
        if _starts_with_label(page["page_number"], b, labelled) or _LOGO.match(first) or sum(ch.isdigit() for ch in first) >= 2:
            continue
        if any(mk in first.casefold() for mk in ev_rules["contact_markers"]):
            continue
        evidence = []
        words = fold(first).split()
        if words and words[-1] in ev_rules["legal_forms"]:
            evidence.append({"kind": "legal_form", "detail": words[-1]})
        nearby = [o for o, other in blocks.items()
                  if (o == order and _has_contact(ls[1:], ev_rules["contact_markers"]))
                  or (o != order and 0 <= other["bbox"][1] - b["bbox"][1] <= ev_rules["contact_search_below_pt"]
                      and other["bbox"][0] < b["bbox"][2] + 20 and other["bbox"][2] > b["bbox"][0] - 20
                      and _has_contact(lines_of(other), ev_rules["contact_markers"]))]
        if nearby:
            evidence.append({"kind": "contact_block_nearby", "block_orders": sorted(nearby)})
        elsewhere = [(p["page_number"], o) for p in pages for o, other in _blocks(p).items()
                     if (p["page_number"], o) != (page["page_number"], order) and fold(first) and fold(first) in fold(other["text"])]
        if elsewhere:
            evidence.append({"kind": "name_repeated_elsewhere", "where": [{"page_number": pn, "block_order": o} for pn, o in elsewhere[:5]]})
        candidates.append({"name_line": first, "page_number": page["page_number"], "block_order": order,
                           "bbox": list(b["bbox"]), "text_source": b.get("source") or page.get("text_source") or "text_layer",
                           "evidence": evidence})
    candidates.sort(key=lambda c: (-len({e["kind"] for e in c["evidence"]}), c["bbox"][1]))
    if not candidates or not candidates[0]["evidence"]:
        return {"outcome": "unresolved", "reason": "no header block with issuer evidence", "candidate": None,
                "alternatives": candidates[:3]}
    best = candidates[0]
    kinds = len({e["kind"] for e in best["evidence"]})
    rivals = [c for c in candidates[1:] if len({e["kind"] for e in c["evidence"]}) == kinds]
    if kinds >= 2 and not rivals:
        return {"outcome": "resolved", "reason": f"{kinds} kinds of evidence", "candidate": best, "alternatives": []}
    return {"outcome": "ambiguous", "reason": "fewer than two kinds of evidence" if kinds < 2 else "several candidates with the same evidence",
            "candidate": best, "alternatives": rivals[:3]}


def _norm_name(text):
    return " ".join(fold(text).split())


def assign_roles(regions, issuer, type_resolution, rules):
    detected = (type_resolution or {}).get("detected_type")
    convention = rules["type_conventions"].get(detected) if detected else None
    semantics = rules["label_semantics"]
    candidates = {role: [] for role in rules["roles"]}
    region_semantic = {}
    for r in regions:
        sem = semantics.get(r["label_id"], {"semantic": "unknown_party", "explicit_role": None})
        region_semantic[r["region_id"]] = sem["semantic"]
        entry = {"source": f"label:{r['label_id']}", "region_id": r["region_id"], "association": r["association"],
                 "name_line": r["value"]["first_line"] if r["value"] else None, "page_number": r["page_number"],
                 "block_order": r["value"]["block_order"] if r["value"] else None,
                 "bbox": r["value"]["bbox"] if r["value"] else None, "label_quote": r["label_quote"]}
        if sem.get("explicit_role"):
            candidates[sem["explicit_role"]].append({**entry, "basis": "explicit_role_label",
                                                     "rule": f"the heading '{r['label_quote']}' names the role"})
        elif convention and convention.get(r["label_id"]):
            candidates[convention[r["label_id"]]].append({**entry, "basis": "document_type_convention",
                                                          "rule": f"{detected}: {r['label_id']} -> {convention[r['label_id']]} ({convention['source']}, P)"})
    if convention and convention.get("issuer") and issuer["outcome"] in ("resolved", "ambiguous") and issuer["candidate"]:
        c = issuer["candidate"]
        candidates[convention["issuer"]].append({"source": "issuer", "region_id": "issuer", "association": issuer["outcome"],
                                                 "name_line": c["name_line"], "page_number": c["page_number"],
                                                 "block_order": c["block_order"], "bbox": c["bbox"], "label_quote": None,
                                                 "basis": "document_type_convention",
                                                 "rule": f"{detected}: issuer -> {convention['issuer']} ({convention['source']}, P)"})
    roles = {}
    for role, cands in candidates.items():
        if not cands:
            sources = [k for k, v in (convention or {}).items() if v == role and k not in ("source",)]
            reason = ("document type unresolved: no convention-based role" if not detected else
                      f"no explicit '{role}' heading and no {'/'.join(sources)} party found for the {detected} convention" if sources else
                      f"no explicit '{role}' heading and no {detected} convention for this role" if convention else
                      f"no explicit '{role}' heading; no convention is configured for {detected}")
            roles[role] = {"outcome": "unresolved", "reason": reason, "candidates": []}
            continue
        names = {_norm_name(c["name_line"]) for c in cands if c["name_line"]}
        if any(c["association"] == "ambiguous" or not c["name_line"] for c in cands):
            outcome, reason = "ambiguous", "a candidate region has no clear value block"
        elif len(names) > 1:
            outcome, reason = "conflicting_evidence", "candidates name different parties; neither is chosen"
        else:
            outcome, reason = "resolved", "; ".join(sorted({c["basis"] for c in cands}))
        roles[role] = {"outcome": outcome, "reason": reason, "candidates": cands}
    return roles, region_semantic


def document_references(matches):
    """References to OTHER documents (labels with refers_to), recorded where they are; values are read by Extraction."""
    return [{"label_id": m["label_id"], "refers_to": m.get("refers_to"), "page_number": m["page_number"],
             "block_order": m["block_order"], "quote": m["quote"]} for m in matches if m.get("refers_to")]


def understand_parties(pages, matches, item_tables, zones, type_resolution, rules, table_blocks=frozenset()):
    regions = find_party_regions(pages, matches, rules, table_blocks)
    issuer = find_issuer(pages, matches, regions, item_tables, zones, rules)
    roles, region_semantic = assign_roles(regions, issuer, type_resolution, rules)
    for r in regions:
        r["semantic"] = region_semantic[r["region_id"]]
    detected = (type_resolution or {}).get("detected_type")
    convention = rules["type_conventions"].get(detected) if detected else None
    issuer["semantic"] = (convention or {}).get("issuer_semantic") or ("issuer" if convention else "issuer_role_unknown")
    return {"basis": "P (config/party_role_rules.json; guide 05 6.2 sample table, not approved)",
            "document_type_used": detected, "regions": regions, "issuer": issuer, "roles": roles,
            "context": {"billing_party_regions": [r["region_id"] for r in regions if r["semantic"] == "billing_party"],
                        "delivery_party_regions": [r["region_id"] for r in regions if r["semantic"] == "delivery_party"],
                        "document_references": document_references(matches),
                        "seller_buyer_pair": ({"supplier_seller": roles["supplier_seller"]["outcome"], "buyer": roles["buyer"]["outcome"]})}}

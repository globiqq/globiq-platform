"""Manual inspection of ONE text-based PDF: Reading -> Understanding -> Extraction, with a visual HTML report.

For a person to look at, not an automated test. Everything shown is taken from the pipeline's actual output; nothing is
drawn by hand. The original PDF is opened read-only and never changed.

Input (one of):
  --pdf PATH                    a local PDF (not validated by Intake: Reading reads it directly)
  --dataset-doc STEM            a dataset document already downloaded on this machine, e.g. test__invoice__4459
                                (its Reading cache and its PDF in the OS temp folder; no network). Reading is RE-RUN on
                                the PDF; the cache only gives the document's identity and source reference.
  --from-dataset --config C --split S --offset N    Intake (network) -> Reading -> Understanding -> Extraction

Output folder (default: manual_review_output/<name>/ under the project root, outside ragab_nlp/):
  report.html          the pages with the detected regions, labels, party links and item rows drawn on top, legend,
                       and tables of blocks, labels, item tables and party roles (open it in any browser)
  reading.json         Reading's result (raw text, blocks with order and boxes, tables, page statuses)
  understanding.json   Understanding's result (zones, regions, labels, type, item tables, parties)
  extraction.json      Extraction 0.1's result (fields and item rows as printed, with references)
  party_roles.md       the party-role table also printed on the console

Coordinates: Reading's boxes are PDF points, origin top-left, in UNROTATED page space. They are drawn on a page image
rendered at --dpi (scale dpi/72). For a page with rotation 0 that is exact. For a rotated page the boxes and the rendered
image are in different spaces (OI-25, unresolved, not fixed here): no overlay is drawn on such a page and the report says why.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/inspect_document.py --dataset-doc test__invoice__4459
    python ragab_nlp/evaluation/manual_review/inspect_document.py --pdf pdfs_for_testing/pdf2.pdf
"""
import sys

sys.dont_write_bytecode = True

import argparse
import base64
import html
import json
import re
import tempfile
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]              # ragab_nlp/
PROJECT = ROOT.parent
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "extraction"))
import extraction_stage  # noqa: E402
import pipeline  # noqa: E402  (understanding/pipeline.py)
import reading_stage  # noqa: E402

CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
PDFS = Path(tempfile.gettempdir()) / "ragab_nlp_intake"

# legend: (category, colour, meaning)
LEGEND = [
    ("header", "#c0392b", "Document header: document title, issuer candidate"),
    ("metadata", "#7f8c8d", "Metadata: header field headings and their values, header grid cells"),
    ("party", "#1f4fd8", "Party region: party heading and the block linked to it (line between them)"),
    ("table_header", "#0b6e2a", "Item table: column header"),
    ("table_row", "#3cb44b", "Item table: item row (numbered)"),
    ("table_detail", "#17a2b8", "Item table: detail text of the row above"),
    ("summary", "#f39c12", "Totals / summary"),
    ("section", "#8e44ad", "Notes, payment terms, bank details, signatures"),
    ("footer", "#e91e9c", "Footer / page marker / text repeated on every page"),
    ("unknown", "#222222", "Unknown: no evidence for any region (dashed)"),
    ("ambiguous", "#d4a017", "Ambiguous: party link or issuer not resolved (thick dashed)"),
]
COLOURS = {k: c for k, c, _ in LEGEND}


def category(region):
    kind = region.get("type")
    if kind == "item_table":
        return {"header": "table_header", "detail": "table_detail"}.get(region.get("part"), "table_row")
    if kind in ("document_title", "issuer"):
        return "ambiguous" if region.get("outcome") == "ambiguous" else "header"
    return {"metadata": "metadata", "party": "party", "summary": "summary", "section": "section",
            "page_furniture": "footer"}.get(kind, "unknown")


def load_input(args):
    """(intake-like record, display name, source note)."""
    if args.pdf:
        path = Path(args.pdf)
        if not path.is_file():
            raise SystemExit(f"PDF not found: {path}")
        return reading_stage.local_pdf_record(path), path.stem, f"local file {path}"
    if args.dataset_doc:
        cached = CACHE / f"{args.dataset_doc}.json"
        if not cached.is_file():
            raise SystemExit(f"{args.dataset_doc}: no Reading cache in {CACHE}. Use --from-dataset --config ... --split ... --offset ... (network).")
        reading = json.loads(cached.read_text(encoding="utf-8"))
        pdf = PDFS / f"{reading['document_id']}.pdf"
        if not pdf.is_file():
            raise SystemExit(f"{args.dataset_doc}: the PDF {pdf} is not on this machine. Use --from-dataset (network).")
        record = {"stage": "intake", "status": "accepted", "failure": None, "document_id": reading["document_id"],
                  "source": reading["source"], "metadata": {"content_sha256": reading.get("intake_content_sha256")},
                  "pdf_path": str(pdf)}
        return record, args.dataset_doc, f"dataset document {args.dataset_doc} (PDF from the Intake folder, re-read now)"
    sys.path.insert(0, str(ROOT / "intake"))
    import intake_stage
    record = intake_stage.run_intake(args.config, args.split, args.offset)
    if record["status"] != "accepted":
        raise SystemExit(f"Intake did not accept the document: {record.get('failure')}")
    return record, f"{args.split}__{args.config}__{args.offset}", f"dataset via Intake: {args.config}/{args.split}/{args.offset}"


def run(record, declared_type=None, type_method="ml", models_dir=None):
    reading = reading_stage.read_document(record)
    understanding = pipeline.understand(reading, pipeline.load_config(type_method=type_method, models_dir=models_dir), declared_type)
    extraction = extraction_stage.extract(reading, understanding, extraction_stage.load_rules())
    return reading, understanding, extraction


# ------------------------------------------------------------------------------------------------ party-role table
def party_rows(understanding):
    """Rows of the party table: one per party region, the issuer, and every role that has a candidate or a reason."""
    parties = understanding.get("parties")
    if not parties:
        return []
    role_of = {}
    for role, r in parties["roles"].items():
        for c in r["candidates"]:
            role_of.setdefault(c["region_id"], []).append((role, r, c))
    rows = []
    for reg in parties["regions"] + [{"region_id": "issuer"}]:
        if reg["region_id"] == "issuer":
            iss = parties["issuer"]
            cand = iss.get("candidate")
            region_text = f"(issuer, no heading) {cand['name_line']!r}" if cand else "(issuer) none found"
            ref = f"p{cand['page_number']} b{cand['block_order']}" if cand else "-"
            ev = ", ".join(e["kind"] for e in cand["evidence"]) if cand else "-"
            assigned = role_of.get("issuer", [])
            if assigned:
                for role, r, c in assigned:
                    rows.append({"region": region_text, "role": role, "status": _status(r, c), "evidence": f"{ref}; {ev}",
                                 "reason": f"{c['rule']}; issuer {iss['outcome']}: {iss['reason']}"})
            else:
                rows.append({"region": region_text, "role": "-", "status": f"NO ROLE (issuer {iss['outcome']})",
                             "evidence": f"{ref}; {ev}", "reason": f"semantic: {iss.get('semantic')}; {iss['reason']}"})
            continue
        name = reg["value"]["first_line"] if reg["value"] else None
        region_text = f"{reg['label_quote']!r} -> {name!r}"
        ref = f"p{reg['page_number']} label b{reg['label_block_order']}" + (f", value b{reg['value']['block_order']}" if reg["value"] else "")
        assigned = role_of.get(reg["region_id"], [])
        if not assigned:
            rows.append({"region": region_text, "role": "-", "status": f"NO ROLE (region: {reg['semantic']}, link {reg['association']})",
                         "evidence": f"{ref}; {reg['method']}", "reason": "this heading names a region, not a commercial role"
                         + ("" if reg["association"] == "resolved" else f"; alternatives: {[a['first_line'] for a in reg['alternatives']]}")})
        for role, r, c in assigned:
            rows.append({"region": region_text, "role": role, "status": _status(r, c), "evidence": f"{ref}; {reg['method']}",
                         "reason": c["rule"] + ("" if r["outcome"] == "resolved" else f" | role {r['outcome']}: {r['reason']}")})
    for role, r in parties["roles"].items():
        if not r["candidates"]:
            rows.append({"region": "-", "role": role, "status": "UNRESOLVED", "evidence": "-", "reason": r["reason"]})
    return rows


def _status(role_result, cand):
    if role_result["outcome"] == "ambiguous":
        return "AMBIGUOUS"
    if role_result["outcome"] == "conflicting_evidence":
        return "CONFLICT (not chosen)"
    if cand["basis"] == "explicit_role_label":
        return "EXPLICIT (heading names the role)"
    return "CANDIDATE (type convention, proposal)"


def party_table_text(understanding):
    tr = understanding.get("type_resolution") or {}
    lines = [f"Document type: {tr.get('detected_type')} ({tr.get('status')}, {tr.get('reason')}); "
             f"declared check: {(tr.get('declared_type') or {}).get('check')}"
             + (f"; CONFLICT declared={tr['conflict']['declared']} detected={tr['conflict']['detected']}" if tr.get("conflict") else ""),
             "Roles are CANDIDATES produced by rules (config/party_role_rules.json, a proposal); none is a confirmed party identity.", "",
             "| Region | Detected Role | Status | Evidence | Reason |", "|---|---|---|---|---|"]
    for r in party_rows(understanding):
        lines.append("| " + " | ".join(str(r[k]).replace("|", "/").replace("\n", " / ") for k in ("region", "role", "status", "evidence", "reason")) + " |")
    return "\n".join(lines)


# ------------------------------------------------------------------------------------------------ HTML report
def _block_info(understanding):
    info = {}
    for page in understanding.get("pages", []):
        for z in page["zones"]:
            info[(page["page_number"], z["block_order"])] = {"zone": z["zone"], "title_region": z["title_region"],
                                                            "region": z.get("region", {"type": "unassigned"}), "labels": []}
        for m in page["label_matches"]:
            info[(page["page_number"], m["block_order"])]["labels"].append(m)
    return info


def build_html(name, source_note, pdf_path, reading, understanding, extraction, dpi=110):
    esc = html.escape
    info = _block_info(understanding)
    parties = understanding.get("parties") or {"regions": [], "issuer": {}, "roles": {}}
    scale = dpi / 72.0
    warnings, pages_html = [], []
    with pymupdf.open(pdf_path) as doc:
        for rpage in reading.get("pages", []):
            n = rpage["page_number"]
            page = doc[n - 1]
            png = base64.b64encode(page.get_pixmap(dpi=dpi).tobytes("png")).decode("ascii")
            w, h = page.rect.width * scale, page.rect.height * scale
            shapes, note = [], ""
            if rpage.get("rotation", 0):
                note = (f"Page {n} has rotation {rpage['rotation']}: Reading's boxes are in unrotated space and the image is the "
                        "displayed (rotated) page (OI-25, unresolved). NO overlay is drawn on this page; see the block table.")
                warnings.append(note)
            elif rpage["status"] != "text_readable":
                note = f"Page {n} is '{rpage['status']}' (needs_ocr={rpage.get('needs_ocr')}): not used by Understanding; nothing drawn."
                warnings.append(note)
            else:
                for b in rpage["blocks"]:
                    if b.get("type") != "text" or (n, b["order"]) not in info:
                        continue
                    bi = info[(n, b["order"])]
                    cat = category(bi["region"])
                    x0, y0, x1, y1 = [v * scale for v in b["bbox"]]
                    dash = ' stroke-dasharray="4,3"' if cat in ("unknown", "ambiguous") else ""
                    width = 2.5 if cat == "ambiguous" else (1 if cat == "unknown" else 1.6)
                    labels = ", ".join(f"{m['label_id']}" for m in bi["labels"])
                    tip = (f"page {n} block {b['order']} | zone {bi['zone']} | region {json.dumps(bi['region'])} | labels: {labels or '-'} | "
                           f"bbox {[round(v, 1) for v in b['bbox']]} | {b['text'].strip()[:120]}")
                    shapes.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{COLOURS[cat]}" '
                                  f'fill-opacity="0.08" stroke="{COLOURS[cat]}" stroke-width="{width}"{dash}><title>{esc(tip)}</title></rect>')
                    shapes.append(f'<text x="{x0:.1f}" y="{max(y0 - 1.5, 7):.1f}" font-size="7" fill="{COLOURS[cat]}">b{b["order"]}'
                                  f'{(" " + esc(labels)) if labels else ""}</text>')
                    if bi["region"].get("type") == "item_table" and bi["region"].get("part") == "row":
                        shapes.append(f'<text x="{x0 - 12:.1f}" y="{y0 + 8:.1f}" font-size="9" font-weight="bold" fill="{COLOURS[cat]}">'
                                      f'{bi["region"]["row_index"] + 1}</text>')
                for t in understanding.get("item_tables", []):
                    if t["page_number"] == n:
                        x0, y0, x1, y1 = [v * scale for v in t["bbox"]]
                        shapes.append(f'<rect x="{x0 - 3:.1f}" y="{y0 - 3:.1f}" width="{x1 - x0 + 6:.1f}" height="{y1 - y0 + 6:.1f}" fill="none" '
                                      f'stroke="{COLOURS["table_header"]}" stroke-width="1" stroke-dasharray="8,3"><title>item table '
                                      f'{t["table_id"]}: {t["row_count"]} rows, ends: {t["end"]["reason"]}</title></rect>')
                for reg in parties["regions"]:
                    if reg["page_number"] == n and reg["value"]:
                        lx, ly = reg["label_bbox"][0] * scale, reg["label_bbox"][3] * scale
                        vx, vy = reg["value"]["bbox"][0] * scale, reg["value"]["bbox"][1] * scale
                        colour = COLOURS["party"] if reg["association"] == "resolved" else COLOURS["ambiguous"]
                        shapes.append(f'<line x1="{lx:.1f}" y1="{ly:.1f}" x2="{vx:.1f}" y2="{vy:.1f}" stroke="{colour}" stroke-width="1.5"/>')
            pages_html.append(f'<h3>Page {n} <small>({esc(rpage["status"])}, rotation {rpage.get("rotation", 0)}, '
                              f'{rpage["width"]:.0f} x {rpage["height"]:.0f} pt)</small></h3>'
                              + (f'<p class="warn">{esc(note)}</p>' if note else "")
                              + f'<div class="page" style="width:{w:.0f}px;height:{h:.0f}px"><img src="data:image/png;base64,{png}" '
                                f'width="{w:.0f}" height="{h:.0f}"><svg width="{w:.0f}" height="{h:.0f}">{"".join(shapes)}</svg></div>')
    tr = understanding.get("type_resolution") or {}
    legend = "".join(f'<li><span class="sw" style="border-color:{c}"></span><b>{esc(k)}</b> {esc(m)}</li>' for k, c, m in LEGEND)
    block_rows = []
    for rpage in reading.get("pages", []):
        for b in rpage["blocks"]:
            bi = info.get((rpage["page_number"], b["order"]))
            if not bi:
                continue
            labels = "; ".join(f"{m['label_id']} ({m['kind']}, {m['match']})" for m in bi["labels"])
            block_rows.append(f'<tr><td>{rpage["page_number"]}</td><td>{b["order"]}</td><td>{[round(v, 1) for v in b["bbox"]]}</td>'
                              f'<td>{esc(bi["zone"])}</td><td style="color:{COLOURS[category(bi["region"])]}">{esc(json.dumps(bi["region"]))}</td>'
                              f'<td>{esc(labels)}</td><td><pre>{esc(b["text"].strip())}</pre></td></tr>')
    table_rows = []
    for t in understanding.get("item_tables", []):
        cols = " | ".join(f"{c['column']}:{c['label_raw']!r}" for c in t["columns"])
        table_rows.append(f'<tr><td>{t["table_id"]}</td><td>{t["page_number"]}</td><td>{[round(v, 1) for v in t["bbox"]]}</td>'
                          f'<td>{t["row_count"]}</td><td>{esc(t["end"]["reason"])}</td><td>{esc(str(t["continues"]))}</td><td>{esc(cols)}</td></tr>')
    item_rows = []
    for chain in extraction.get("items", []):
        for r in chain["rows"]:
            cells = "; ".join(f"{c['column']}={c.get('raw_value')!r}" + (f" ?{c.get('alternatives')}" if c["state"] == "ambiguous" else "")
                              for c in r["cells"]) or "unaligned: " + str([c["raw"] for c in r["unassigned_cells"]])
            item_rows.append(f'<tr><td>{esc(r["row_id"])}</td><td>{r["page_number"]}</td><td>{esc(str(r["alignment"]))}</td><td>{esc(cells)}</td></tr>')
    field_rows = []
    for fid, f in sorted(extraction.get("header_fields", {}).items()):
        ev = f["evidence"][0] if f.get("evidence") else None
        ref = f"p{ev['page_number']} b{ev['block_orders']}" if ev else "-"
        field_rows.append(f'<tr><td>{esc(fid)}</td><td>{esc(f["state"])}</td><td>{esc(repr(f.get("raw_value")))}</td><td>{esc(ref)}</td>'
                          f'<td>{esc(str(f.get("alternatives") or f.get("ambiguity_reason") or f.get("basis") or ""))}</td></tr>')
    party_html = "<table><tr><th>Region</th><th>Detected Role</th><th>Status</th><th>Evidence</th><th>Reason</th></tr>" + "".join(
        "<tr>" + "".join(f"<td>{esc(str(r[k]))}</td>" for k in ("region", "role", "status", "evidence", "reason")) + "</tr>"
        for r in party_rows(understanding)) + "</table>"
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Inspection {esc(name)}</title><style>
body{{font-family:Segoe UI,Arial,sans-serif;margin:16px;color:#111}} .page{{position:relative;border:1px solid #999;margin-bottom:24px}}
.page img,.page svg{{position:absolute;left:0;top:0}} table{{border-collapse:collapse;font-size:12px;margin-bottom:20px}}
td,th{{border:1px solid #bbb;padding:3px 5px;vertical-align:top}} pre{{margin:0;white-space:pre-wrap;font-size:11px}}
.warn{{color:#a00;font-weight:bold}} .sw{{display:inline-block;width:22px;height:10px;border:3px solid;margin-right:6px}}
ul.legend{{list-style:none;padding:0;columns:2}} .box{{background:#f4f4f4;padding:8px;border:1px solid #ddd}}</style></head><body>
<h1>Inspection report: {esc(name)}</h1>
<div class="box">Source: {esc(source_note)}<br>Document id: {esc(str(reading.get('document_id')))} | Reading status: {esc(str(reading.get('status')))} |
pages: {reading.get('page_count')}<br>Detected type: <b>{esc(str(tr.get('detected_type')))}</b> ({esc(str(tr.get('status')))}, {esc(str(tr.get('reason')))});
declared check: {esc(str((tr.get('declared_type') or {}).get('check')))}; language hint: {esc(str((understanding.get('language') or {}).get('hint')))}<br>
Understanding status: {esc(str(understanding.get('status')))} ({esc(str(understanding.get('reason')))}) | Extraction: {esc(str(extraction.get('status')))}<br>
Everything below is the pipeline's own output. Boxes: Reading's block boxes (PDF points, top-left origin) drawn at {dpi} dpi.
Hover a box for its page, block order, zone, region, labels and exact bbox.</div>
{''.join(f'<p class="warn">{esc(w)}</p>' for w in warnings)}
<h2>Legend</h2><ul class="legend">{legend}</ul>
<p>Each box is labelled <code>b&lt;block order&gt;</code> plus the ids of the labels found in it. Item rows are numbered on the left.
The dashed green frame is the whole item-table region. A line joins each party heading to the block linked to it.</p>
<h2>Pages</h2>{''.join(pages_html)}
<h2>Party roles</h2><p>Roles are rule-based CANDIDATES (config/party_role_rules.json, a proposal), never a confirmed party identity.</p>{party_html}
<h2>Item tables (Understanding)</h2><table><tr><th>id</th><th>page</th><th>bbox (pt)</th><th>rows</th><th>ends at</th><th>continues</th><th>columns</th></tr>{''.join(table_rows)}</table>
<h2>Item rows (Extraction 0.1, values as printed)</h2><table><tr><th>row</th><th>page</th><th>alignment</th><th>cells</th></tr>{''.join(item_rows)}</table>
<h2>Header fields (Extraction 0.1)</h2><table><tr><th>field</th><th>state</th><th>raw value</th><th>source</th><th>alternatives / reason</th></tr>{''.join(field_rows)}</table>
<h2>All blocks</h2><table><tr><th>page</th><th>block</th><th>bbox (pt)</th><th>zone</th><th>region</th><th>labels</th><th>text (raw)</th></tr>{''.join(block_rows)}</table>
</body></html>"""


def write_overlay_pngs(out, pdf_path, reading, understanding, dpi=110):
    """overlay_p<N>.png: the same boxes as the HTML, drawn with PyMuPDF on the page IN MEMORY (the PDF file is never
    saved or changed). For viewers without a browser. Rotated or unread pages get no overlay (see the HTML warnings)."""
    info = _block_info(understanding)
    parties = understanding.get("parties") or {"regions": []}
    written = []
    rgb = {k: tuple(int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)) for k, c in COLOURS.items()}
    with pymupdf.open(pdf_path) as doc:
        for rpage in reading.get("pages", []):
            n = rpage["page_number"]
            page = doc[n - 1]
            if not rpage.get("rotation", 0) and rpage["status"] == "text_readable":
                for b in rpage["blocks"]:
                    if b.get("type") == "text" and (n, b["order"]) in info:
                        bi = info[(n, b["order"])]
                        cat = category(bi["region"])
                        r = pymupdf.Rect(b["bbox"])
                        page.draw_rect(r, color=rgb[cat], width=2 if cat == "ambiguous" else 1.1,
                                       dashes="[3 2] 0" if cat in ("unknown", "ambiguous") else None)
                        tag = f"b{b['order']} " + ",".join(m["label_id"] for m in bi["labels"])
                        page.insert_text((r.x0, r.y0 - 1), tag.strip(), fontsize=4.5, color=rgb[cat])
                        if bi["region"].get("type") == "item_table" and bi["region"].get("part") == "row":
                            page.insert_text((r.x0 - 9, r.y0 + 7), str(bi["region"]["row_index"] + 1), fontsize=7, color=rgb[cat])
                for reg in parties["regions"]:
                    if reg["page_number"] == n and reg["value"]:
                        page.draw_line(pymupdf.Rect(reg["label_bbox"]).bl, pymupdf.Rect(reg["value"]["bbox"]).tl,
                                       color=rgb["party" if reg["association"] == "resolved" else "ambiguous"], width=1)
            path = out / f"overlay_p{n}.png"
            page.get_pixmap(dpi=dpi).save(str(path))
            written.append(path.name)
    return written


def summary_text(name, reading, understanding, extraction):
    tr = understanding.get("type_resolution") or {}
    lines = [f"== {name}: document {reading.get('document_id')}, {reading.get('page_count')} page(s), Reading {reading.get('status')}",
             f"   type: {tr.get('detected_type')} ({tr.get('status')}, {tr.get('reason')}); understanding {understanding.get('status')}; extraction {extraction.get('status')}"]
    counts = {}
    for page in understanding.get("pages", []):
        for z in page["zones"]:
            c = category(z.get("region", {}))
            counts[c] = counts.get(c, 0) + 1
    lines.append(f"   regions (blocks per category): {counts}")
    for t in understanding.get("item_tables", []):
        lines.append(f"   item table {t['table_id']} page {t['page_number']}: {t['row_count']} rows, ends at {t['end']['reason']}, "
                     f"continues {t['continues']}, bbox {[round(v) for v in t['bbox']]}")
    if not understanding.get("item_tables"):
        lines.append("   item tables: none found")
    for p in understanding.get("input", {}).get("pages_skipped", []):
        lines.append(f"   page {p['page_number']} skipped: {p['status']}")
    rot = [p["page_number"] for p in reading.get("pages", []) if p.get("rotation")]
    if rot:
        lines.append(f"   WARNING pages {rot} are rotated: no overlay drawn (OI-25)")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Inspect one PDF: Reading -> Understanding -> Extraction, with an HTML overlay report.")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf")
    src.add_argument("--dataset-doc")
    src.add_argument("--from-dataset", action="store_true")
    parser.add_argument("--config")
    parser.add_argument("--split", default="train", choices=("train", "validation", "test"))
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--declared-type", help="declared type to compare with, as the application would pass it")
    parser.add_argument("--out-dir", help="default: manual_review_output/<name> under the project root")
    parser.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"),
                        help="ml = primary classifier (default, needs the trained model); rules_baseline = experimental baseline")
    parser.add_argument("--models-dir", help="folder of the trained ML bundle (default: understanding/classification/ml/artifacts/primary)")
    parser.add_argument("--dpi", type=int, default=110)
    args = parser.parse_args()
    if args.from_dataset and not args.config:
        parser.error("--from-dataset needs --config")
    sys.stdout.reconfigure(encoding="utf-8")
    record, name, note = load_input(args)
    try:
        reading, understanding, extraction = run(record, args.declared_type, args.type_method, args.models_dir)
    except RuntimeError as err:   # MLClassifierUnavailable: no silent fallback
        raise SystemExit(f"ERROR: {err}")
    out = Path(args.out_dir) if args.out_dir else PROJECT / "manual_review_output" / re.sub(r"[^\w.-]", "_", name)
    out.mkdir(parents=True, exist_ok=True)
    for fname, obj in (("reading.json", reading), ("understanding.json", understanding), ("extraction.json", extraction)):
        (out / fname).write_text(json.dumps(obj, indent=1, ensure_ascii=False), encoding="utf-8")
    table = party_table_text(understanding)
    (out / "party_roles.md").write_text(f"# Party roles: {name}\n\n{table}\n", encoding="utf-8")
    (out / "report.html").write_text(build_html(name, note, record["pdf_path"], reading, understanding, extraction, args.dpi), encoding="utf-8")
    pngs = write_overlay_pngs(out, record["pdf_path"], reading, understanding, args.dpi)
    print(summary_text(name, reading, understanding, extraction))
    print()
    print(table)
    print(f"\nWritten: {out / 'report.html'}\n         {out / 'understanding.json'} | reading.json | extraction.json | party_roles.md | {' '.join(pngs)}")


if __name__ == "__main__":
    main()

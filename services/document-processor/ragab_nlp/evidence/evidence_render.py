"""Stage 06 - visual evidence inspection (a REVIEW AID, not authoritative evidence).

Everything drawn comes from a real reference in the pipeline output; nothing is drawn by hand and no box is invented. Same technique as
evaluation/manual_review/inspect_document.py (PyMuPDF, boxes in PDF points scaled by dpi/72, page drawn IN MEMORY / on a COPY, the original PDF is only opened read-only,
a rotated or non-text page gets no overlay because Reading's boxes are in unrotated space: OI-25 / OI-14), but driven by the per-field references instead of the per-region
classification. Boxes are BLOCK-level: they mark the whole text block that contains the value, not the value itself.

Safety rules: the PDF file must have the SHA-256 recorded in the evidence, otherwise nothing is drawn (a highlight on another file would mislead); invalid, missing and
not-required references get NO highlight; the output is always a NEW file, never the input.
"""
import sys

sys.dont_write_bytecode = True

import base64
import hashlib
import html
import json
from pathlib import Path

import pymupdf

GREEN, ORANGE, BLUE, PURPLE, TEAL, GREY = (0.0, 0.5, 0.2), (0.85, 0.45, 0.0), (0.1, 0.3, 0.8), (0.5, 0.2, 0.7), (0.0, 0.5, 0.55), (0.45, 0.45, 0.45)
HEX = {"location_verified": "#0b7a33", "location_partially_verified": "#d97400", "invalid_reference": "#c0392b", "missing_evidence": "#8e44ad", "not_required": "#7f8c8d", "not_available": "#7f8c8d"}
BLOCK_NOTE = "Boxes are BLOCK-level: they mark the whole text block that contains the value, not the value itself. This view is a review aid, not authoritative evidence."


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def page_drawable(rpage):
    """Same rule as inspect_document.py: no overlay on a rotated page or on a page that is not a plain text-layer page."""
    if rpage.get("rotation", 0):
        return False, f"rotation {rpage['rotation']}: Reading's boxes are in unrotated space (OI-25), nothing drawn"
    if rpage.get("status") != "text_readable":
        return False, f"page status '{rpage.get('status')}' (needs_ocr={rpage.get('needs_ocr')}): coordinates of non-text-layer pages are not agreed (OI-14), nothing drawn"
    return True, None


def digest_state(evidence, pdf_path):
    want = evidence.get("source_identity", {}).get("source_digest", {}).get("value")
    try:
        got = _sha256(pdf_path)
    except OSError as err:
        return False, f"the PDF could not be read: {err}", None
    if want is None:
        return False, "the evidence has no recorded digest: the PDF cannot be matched to it", got
    if got != want:
        return False, f"the PDF's SHA-256 {got} differs from the evidence's source digest {want}: no highlight is drawn on a different file", got
    return True, "PDF digest equals the evidence source digest", got


# ------------------------------------------------------------------------------------------------------------ box builders (one per stage)
def reading_boxes(reading):
    out = []
    for p in reading.get("pages", []):
        for b in p.get("blocks", []):
            if b.get("type") == "text":
                out.append({"page": p["page_number"], "bbox": b["bbox"], "label": f"b{b['order']}", "colour": BLUE, "dashed": False})
    return out


def _ev_list(ev):
    return [] if ev is None else (ev if isinstance(ev, list) else [ev])


def _group(boxes_in):
    """One box per distinct (page, bbox): labels joined, so many cells of one table row do not overprint each other.
    A label that belongs to a not-confirmed value gets a trailing '?'; the box outline is dashed only when EVERY value in it is not confirmed."""
    grouped = {}
    for b in boxes_in:
        k = (b["page"], tuple(round(v, 2) for v in b["bbox"]))
        g = grouped.setdefault(k, {"page": b["page"], "bbox": b["bbox"], "labels": {}, "colour": b["colour"]})
        g["labels"][b["label"]] = g["labels"].get(b["label"], True) and b.get("dashed", False)
        if b["colour"] == ORANGE:
            g["colour"] = ORANGE
    return [{"page": g["page"], "bbox": g["bbox"], "label": ", ".join(l + ("?" if d else "") for l, d in g["labels"].items()), "colour": g["colour"],
             "dashed": all(g["labels"].values())} for g in grouped.values()]


def extraction_boxes(extraction):
    out = []

    def add(ev, label):
        for r in _ev_list(ev):
            if isinstance(r, dict) and r.get("bbox") and isinstance(r.get("page_number"), int):
                out.append({"page": r["page_number"], "bbox": r["bbox"], "label": label, "colour": PURPLE, "dashed": False})
    for fid, f in (extraction.get("header_fields") or {}).items():
        add(f.get("evidence"), fid)
        for i in f.get("instances") or []:
            add(i.get("evidence"), fid)
    for chain in extraction.get("items") or []:
        for row in chain.get("rows", []):
            for c in row.get("cells", []) if row.get("kind") == "row" else []:
                add(c.get("evidence"), str(c.get("column", "")).replace("col_", ""))
    return _group(out)


def interpretation_boxes(interp):
    out = []

    def add(node, label):
        st = node.get("interpretation_status")
        val = node.get("interpreted_value")
        txt = f"{label}={val}" if st in ("interpreted", "passed_through") and val is not None else f"{label}<{st}>"
        for r in _ev_list(node.get("evidence")):
            if isinstance(r, dict) and r.get("bbox") and isinstance(r.get("page_number"), int):
                out.append({"page": r["page_number"], "bbox": r["bbox"], "label": txt[:40], "colour": TEAL, "dashed": st in ("ambiguous", "unsupported", "invalid")})
    for fid, f in (interp.get("header_fields") or {}).items():
        for i in f.get("instances") or [f]:
            add(i, fid)
    for chain in interp.get("items") or []:
        for row in chain.get("rows", []):
            for c in row.get("cells", []):
                add(c, str(c.get("field_id", "")).replace("col_", ""))
    return _group(out)


def evidence_boxes(evidence):
    """Only references that are verified or partially verified AND have a box. Invalid, missing, not-required: nothing is drawn."""
    out = []
    for r in evidence.get("records", []):
        if r["evidence_status"] not in ("location_verified", "location_partially_verified"):
            continue
        for ref in r["references"]:
            g = ref["as_given"]
            if ref["reference_status"] == "invalid_reference" or not isinstance(g, dict) or not g.get("bbox") or not isinstance(g.get("page_number"), int):
                continue
            out.append({"page": g["page_number"], "bbox": g["bbox"], "label": r["target"]["field_id"] if r["target"]["kind"] != "item_cell" else str(r["target"].get("column_id", "")).replace("col_", ""),
                        "colour": GREEN if ref["reference_status"] == "location_verified" else ORANGE,
                        "dashed": r["value_status"]["interpretation_status"] in ("ambiguous", "unsupported", "invalid") or r["value_status"]["extraction_state"] == "ambiguous"})
    return _group(out)


# ------------------------------------------------------------------------------------------------------------ annotated PDF COPY
def draw_boxes_pdf(pdf_path, reading, boxes, out_path, title, legend_lines):
    """Writes a NEW PDF: the pages of the original with the boxes drawn, plus one legend page. The input file is never changed."""
    if Path(out_path).resolve() == Path(pdf_path).resolve():
        raise ValueError("the annotated copy must be a different file from the original PDF")
    pages = {p["page_number"]: p for p in reading.get("pages", [])}
    skipped, drawn = [], 0
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with pymupdf.open(pdf_path) as doc:
        for n, rpage in pages.items():
            ok, why = page_drawable(rpage)
            if not ok and any(b["page"] == n for b in boxes):
                skipped.append(f"page {n}: {why}")
        for b in boxes:
            rpage = pages.get(b["page"])
            if rpage is None or not page_drawable(rpage)[0] or b["page"] > doc.page_count:
                continue
            page = doc[b["page"] - 1]
            r = pymupdf.Rect(b["bbox"])
            page.draw_rect(r, color=b["colour"], width=1.1, dashes="[3 2] 0" if b["dashed"] else None)
            page.insert_text((r.x0, max(r.y0 - 1.2, 5)), b["label"][:90], fontsize=4.5, color=b["colour"])
            drawn += 1
        legend = doc.new_page(width=595, height=842)
        text = title + "\n\n" + "\n".join(legend_lines) + "\n\n" + BLOCK_NOTE + "\n\nThis is an annotated COPY made for inspection. The original PDF is unchanged."
        legend.insert_textbox(pymupdf.Rect(40, 40, 555, 800), text, fontsize=9.5)
        doc.save(str(out_path), garbage=0)
    return {"written": str(out_path), "boxes_drawn": drawn, "skipped": skipped}


def write_reading_pdf(reading, pdf_path, out_path):
    return draw_boxes_pdf(pdf_path, reading, reading_boxes(reading), out_path, "Stage 02 Reading - every text block Reading found",
                          ["blue rectangle = one Reading text block; the label bN is its order number (the number Extraction cites as block_orders)"])


def write_extraction_pdf(extraction, reading, pdf_path, out_path):
    return draw_boxes_pdf(pdf_path, reading, extraction_boxes(extraction), out_path, "Stage 04 Extraction - the source reference of each extracted value",
                          ["purple rectangle = the block Extraction cites for the field(s) in the label", "labels are Extraction field ids (item cells: column names); one box can carry several"])


def write_interpretation_pdf(interp, reading, pdf_path, out_path):
    return draw_boxes_pdf(pdf_path, reading, interpretation_boxes(interp), out_path, "Stage 05 Interpretation - typed value at its (unchanged) source reference",
                          ["teal rectangle = the block cited; label = field=interpreted value, or field<status>", "dashed = ambiguous, unsupported or invalid (not a confirmed value)"])


def write_annotated_pdf(evidence, reading, pdf_path, out_path):
    ok, why, _ = digest_state(evidence, pdf_path)
    if not ok:
        return {"status": "refused", "reason": why, "written": None, "boxes_drawn": 0, "skipped": []}
    info = draw_boxes_pdf(pdf_path, reading, evidence_boxes(evidence), out_path, "Stage 06 Evidence - validated source locations",
                          ["GREEN = location_verified (page, block, box, quote and candidate agree with Reading)", "ORANGE = location_partially_verified (nothing failed, something could not be checked)",
                           "DASHED = the VALUE is ambiguous / unsupported / invalid: the location may be valid, the value is still not confirmed",
                           "invalid, missing and not-required references are NOT drawn (see the HTML report)", "location_verified is location support only, never value truth or approval"])
    info["status"] = "written"
    info["reason"] = why
    return info


# ------------------------------------------------------------------------------------------------------------ HTML report
def build_html_report(evidence, reading, pdf_path=None, dpi=110):
    esc = html.escape
    scale = dpi / 72.0
    ok, why = (False, "no PDF given: the page images are not shown")
    if pdf_path is not None:
        ok, why, _ = digest_state(evidence, pdf_path)
    pages_html, warnings = [], []
    if not ok:
        warnings.append(why)
    elif pdf_path is not None:
        boxes = evidence_boxes(evidence)
        by_page = {}
        for b in boxes:
            by_page.setdefault(b["page"], []).append(b)
        with pymupdf.open(pdf_path) as doc:
            for rpage in reading.get("pages", []):
                n = rpage["page_number"]
                page = doc[n - 1]
                png = base64.b64encode(page.get_pixmap(dpi=dpi).tobytes("png")).decode("ascii")
                w, h = page.rect.width * scale, page.rect.height * scale
                shapes, note = [], ""
                draw_ok, reason = page_drawable(rpage)
                if not draw_ok:
                    note = f"Page {n}: {reason}."
                    warnings.append(note)
                else:
                    for b in by_page.get(n, []):
                        x0, y0, x1, y1 = [v * scale for v in b["bbox"]]
                        col = "#0b7a33" if b["colour"] == GREEN else "#d97400"
                        dash = ' stroke-dasharray="5,3"' if b["dashed"] else ""
                        shapes.append(f'<rect x="{x0:.1f}" y="{y0:.1f}" width="{x1 - x0:.1f}" height="{y1 - y0:.1f}" fill="{col}" fill-opacity="0.08" stroke="{col}" stroke-width="1.6"{dash}>'
                                      f'<title>{esc(b["label"])} | block-level box {[round(v, 1) for v in b["bbox"]]}</title></rect>')
                        shapes.append(f'<text x="{x0:.1f}" y="{max(y0 - 1.5, 7):.1f}" font-size="7" fill="{col}">{esc(b["label"][:70])}</text>')
                pages_html.append(f'<h3>Page {n} <small>({esc(str(rpage["status"]))}, rotation {rpage.get("rotation", 0)}, {rpage["width"]:.0f} x {rpage["height"]:.0f} pt)</small></h3>'
                                  + (f'<p class="warn">{esc(note)}</p>' if note else "")
                                  + f'<div class="page" style="width:{w:.0f}px;height:{h:.0f}px"><img src="data:image/png;base64,{png}" width="{w:.0f}" height="{h:.0f}">'
                                    f'<svg width="{w:.0f}" height="{h:.0f}">{"".join(shapes)}</svg></div>')
    rows = []
    for i, r in enumerate(evidence.get("records", [])):
        t, c, v = r["target"], r["candidate"], r["value_status"]
        refs = [x["as_given"] for x in r["references"] if isinstance(x["as_given"], dict)]
        where = "; ".join(f"p{a.get('page_number')} b{a.get('block_orders')} {[round(q, 1) for q in a['bbox']] if a.get('bbox') else 'no box'}" for a in refs[:2]) or (f"page context p{r['page_context']['page_number']} (not evidence)" if r.get("page_context") else "-")
        checks = [f"{k['check']} {k['result']}: {k['detail']}" for ref in r["references"] for k in ref["checks"] if k["result"] in ("fail", "unavailable")]
        checks += [f"{k['check']} {k['result']}: {k['detail']}" for k in r["record_checks"] if k["result"] in ("fail", "unavailable")]
        allc = [f"{ref['reference_id']}: " + "; ".join(f"{k['check']}={k['result']}" for k in ref["checks"]) for ref in r["references"]] + ["record: " + "; ".join(f"{k['check']}={k['result']}" for k in r["record_checks"])]
        rows.append(f'<tr><td>{i + 1}</td><td><b>{esc(t["path"].split("/", 1)[1] if "/" in t["path"] else t["path"])}</b><br><small>{esc(t["kind"])}</small></td>'
                    f'<td><pre>{esc(str(c["raw_value"]))}</pre></td><td><pre>{esc(str(c["interpreted_value"]))}</pre></td>'
                    f'<td>{esc(str(v["extraction_state"]))}<br>{esc(str(v["interpretation_status"]))}</td>'
                    f'<td style="color:{HEX[r["evidence_status"]]}"><b>{esc(r["evidence_status"])}</b></td><td>{esc(r["location_precision"])}</td><td>{esc(where)}</td>'
                    f'<td><code>{esc(r["evidence_id"])}</code></td><td>{esc(" | ".join(checks)) or "all checks passed"}<details><summary>all checks</summary>{esc(" || ".join(allc))}</details></td></tr>')
    s = evidence.get("source_identity", {})
    sm = evidence.get("summary", {})
    head = (f'<h1>Evidence report - {esc(str(evidence.get("document_id")))}</h1>'
            f'<p><b>Source digest (SHA-256):</b> <code>{esc(str((s.get("source_digest") or {}).get("value")))}</code><br><b>evidence_source_version:</b> <code>{esc(str(s.get("evidence_source_version")))}</code> '
            f'| <b>application_document_version:</b> {esc(str(s.get("application_document_version")))} (not supplied in the MVP) | <b>file check:</b> {esc(str((s.get("source_file_check") or {}).get("status")))}</p>'
            f'<p><b>Status:</b> {esc(str(evidence.get("status")))} ({esc(str(evidence.get("reason")))}) | rules {esc(str(evidence.get("rules_version")))} | type {esc(str(evidence.get("document_identity", {}).get("document_type")))}</p>'
            f'<p><b>Evidence statuses:</b> {esc(json.dumps(sm.get("evidence_status", {})))} | failed checks: {esc(json.dumps(sm.get("failed_checks", {})))}</p>'
            f'<p class="note">{esc(BLOCK_NOTE)} <b>location_verified</b> = location support only; it does not mean the value is true, correct or approved. '
            f'Value status and evidence status are separate: an ambiguous value with a valid location is still ambiguous (dashed outline).</p>')
    warn = "".join(f'<p class="warn">{esc(w)}</p>' for w in warnings)
    css = ("body{font-family:Segoe UI,Arial,sans-serif;margin:18px;color:#222}.page{position:relative;border:1px solid #888;margin:6px 0}.page svg{position:absolute;left:0;top:0}"
           ".warn{background:#fff3cd;border:1px solid #e0b100;padding:6px}.note{background:#eef5ff;border:1px solid #9bb;padding:6px}table{border-collapse:collapse;font-size:12px}"
           "td,th{border:1px solid #bbb;padding:3px 6px;vertical-align:top}pre{margin:0;white-space:pre-wrap}th{background:#eee}small{color:#666}")
    table = ('<h2>Records</h2><table><tr><th>#</th><th>field / cell</th><th>raw value</th><th>interpreted</th><th>value status<br>(extraction / interpretation)</th><th>evidence status</th><th>precision</th>'
             '<th>source (page, block, box)</th><th>evidence id</th><th>failed / unavailable checks</th></tr>' + "".join(rows) + "</table>")
    return f'<!doctype html><html><head><meta charset="utf-8"><title>Evidence report</title><style>{css}</style></head><body>{head}{warn}{"".join(pages_html)}{table}</body></html>'


def write_report_files(evidence, reading, pdf_path, out_dir):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    stem = Path(pdf_path).stem
    (out / "evidence_report.html").write_text(build_html_report(evidence, reading, pdf_path), encoding="utf-8")
    info = {"html": str(out / "evidence_report.html")}
    info["annotated_pdf"] = write_annotated_pdf(evidence, reading, pdf_path, out / f"{stem}_evidence_annotated.pdf")
    return info

"""SIX-STAGE WALKTHROUGH: ONE PDF through Intake -> Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence, with a combined report.

For a graduation-discussion demonstration and for manual verification. The SAME PDF is used for all six stages (default: demo_pdfs/demo_B_purchase_order.pdf, a copy of a SYNTHETIC
dataset document). Every stage prints what it produced, writes its own file, evaluates REAL checks on that output (nothing is hard-coded to pass) and runs at least one NEGATIVE
scenario live. Annotated PDF copies / reports show where the data came from (the original PDF is never modified).

Stage 1 is LOCAL PDF VALIDATION ONLY: it calls Intake's file checks (intake_stage.validate_pdf_bytes) on a local file. It is NOT a dataset / network fetch (intake_stage.run_intake is not
used) and Stage 01 is not modified. Stage 3 uses the ACTIVE ML classifier; a missing model is an error, never a rules fallback.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_six_stage_walkthrough.py
    python ragab_nlp/evaluation/manual_review/run_six_stage_walkthrough.py --pdf ragab_nlp/evaluation/manual_review/demo_pdfs/demo_D_safe_refusal.pdf     # safe ML refusal path
    python ragab_nlp/evaluation/manual_review/run_six_stage_walkthrough.py --stage 4                                                                     # show only stage 4 (all are still run and written)
Output: evaluation/results/six_stage_walkthrough/<pdf name>/  (01_... to 06_... files, six_stage_report.html / .md / .json). The exit code is 0 only if every automatic check passes.
The manual-verification checklist in the report is deliberately left UNTICKED: it is for you to complete.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import html
import json
import tempfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]                      # ragab_nlp/
PROJECT = ROOT.parent
for sub in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence"):
    sys.path.insert(0, str(ROOT / sub))
sys.path.insert(0, str(HERE))
import evidence_render as RN  # noqa: E402
import evidence_stage as EV  # noqa: E402
import extraction_stage  # noqa: E402
import inspect_document as ID  # noqa: E402  (existing rendering tool, reused unchanged for the Understanding visuals)
import intake_stage  # noqa: E402
import interpretation_stage as I  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

DEFAULT_PDF = HERE / "demo_pdfs" / "demo_B_purchase_order.pdf"
REFUSAL_PDF = HERE / "demo_pdfs" / "demo_D_safe_refusal.pdf"
OUT_BASE = ROOT / "evaluation" / "results" / "six_stage_walkthrough"
MODEL, THRESHOLD = "tfidf-logreg-378bf20cb5e6", 0.26
TITLES = {1: "Intake (local PDF validation only)", 2: "Reading", 3: "Understanding (active ML classifier)", 4: "Extraction", 5: "Interpretation", 6: "Evidence"}


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(PROJECT))
    except ValueError:
        return str(p)


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=2, ensure_ascii=False), encoding="utf-8")


class Stage:
    def __init__(self, n):
        self.n, self.title = n, TITLES[n]
        self.what, self.command, self.lines, self.checks, self.negatives, self.files, self.inspect = "", "", [], [], [], [], []

    def ck(self, name, ok, detail=""):
        self.checks.append((name, bool(ok), str(detail)))

    def neg(self, name, ok, detail=""):
        self.negatives.append((name, bool(ok), str(detail)))

    def passed(self):
        return all(c[1] for c in self.checks + self.negatives)


def short(v, n=34):
    t = str(v).replace("\n", " / ")
    return t if len(t) <= n else t[: n - 1] + "…"


def loc(node):
    ev = node.get("evidence")
    ev = ev[0] if isinstance(ev, list) and ev else (ev if isinstance(ev, dict) else None)
    return f"p{ev['page_number']} b{ev['block_orders']}" if ev else "-"


# ------------------------------------------------------------------------------------------------------------ run the real chain
def run_chain(pdf, out):
    data = Path(pdf).read_bytes()
    r = {"pdf": Path(pdf), "data": data, "sha": hashlib.sha256(data).hexdigest(), "out": out}
    try:
        r["meta"], r["warnings"] = intake_stage.validate_pdf_bytes(data)
        r["intake_error"] = None
    except intake_stage.IntakeError as err:
        r["meta"], r["warnings"], r["intake_error"] = None, [], (err.code, err.message)
        return r
    r["cfg"] = pipeline.load_config()                                  # the ACTIVE ML classifier; RuntimeError if the model is missing (no fallback)
    r["rules"] = (extraction_stage.load_rules(), I.load_rules(), EV.load_rules())
    r["reading"] = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
    r["und"] = pipeline.understand(r["reading"], r["cfg"])
    r["ext"] = extraction_stage.extract(r["reading"], r["und"], r["rules"][0])
    r["ext_snapshot"] = json.dumps(r["ext"], sort_keys=True)           # to prove later that Interpretation and Evidence never modify the Extraction result
    r["interp"] = I.interpret(copy.deepcopy(r["ext"]), r["rules"][1])
    r["ev"] = EV.build_evidence(r["interp"], r["reading"], r["ext"], pdf_path=pdf, rules=r["rules"][2])
    return r


def expected_type(pdf):
    try:
        exp = json.loads((HERE / "demo_pdfs" / "demo_expected.json").read_text(encoding="utf-8"))
        e = exp.get(Path(pdf).name)
        return e.get("true_type") if e else None, (e or {}).get("expected_outcome")
    except (OSError, ValueError):
        return None, None


def refusal_chain():
    if not hasattr(refusal_chain, "r"):
        c = {"pdf": REFUSAL_PDF}
        c["cfg"] = pipeline.load_config()
        c["rules"] = (extraction_stage.load_rules(), I.load_rules(), EV.load_rules())
        c["reading"] = reading_stage.read_document(reading_stage.local_pdf_record(REFUSAL_PDF))
        c["und"] = pipeline.understand(c["reading"], c["cfg"])
        c["ext"] = extraction_stage.extract(c["reading"], c["und"], c["rules"][0])
        c["interp"] = I.interpret(copy.deepcopy(c["ext"]), c["rules"][1])
        c["ev"] = EV.build_evidence(c["interp"], c["reading"], c["ext"], pdf_path=REFUSAL_PDF, rules=c["rules"][2])
        refusal_chain.r = c
    return refusal_chain.r


# ------------------------------------------------------------------------------------------------------------ stage 1
def stage1(r):
    s = Stage(1)
    s.what = "Local file validation: is this a usable PDF? Records its size, page count and SHA-256 (the content fingerprint every later stage and the Evidence stage are bound to)."
    s.command = f"python ragab_nlp\\evaluation\\manual_review\\run_six_stage_walkthrough.py --pdf {rel(r['pdf'])} --stage 1   (Intake's own command line fetches dataset documents over the network; for a local file this runner calls intake_stage.validate_pdf_bytes)"
    name = r["pdf"].name
    if r["intake_error"]:
        s.ck("Intake accepts the file", False, f"{r['intake_error'][0]}: {r['intake_error'][1]}")
        s.lines.append(f"REJECTED by Intake's file checks: {r['intake_error']}")
        return s
    rec = reading_stage.local_pdf_record(r["pdf"])
    doc = {"stage": "intake (local validation only; NOT a dataset fetch)", "status": "accepted", "validated_by": "intake_stage.validate_pdf_bytes (file-level checks, no text read)",
           "file_name": name, "size_bytes": len(r["data"]), "content_sha256": r["sha"], "document_id": rec["document_id"], "page_count": r["meta"]["page_count"],
           "pdf_format": r["meta"]["pdf_format"], "is_encrypted": r["meta"]["is_encrypted"], "is_repaired": r["meta"]["is_repaired"], "warnings": r["warnings"],
           "note": "document_id = 'doc_' + first 12 hex of the SHA-256 of the bytes (local file). A dataset document's id is address-based instead (see the Intake docs)."}
    dump(r["out"] / "01_intake.json", doc)
    s.files.append(("Intake record", r["out"] / "01_intake.json"))
    s.lines += [f"file          : {name}   ({len(r['data'])} bytes)", f"accepted      : yes  (PDF {r['meta']['pdf_format']}, {r['meta']['page_count']} page(s), encrypted={r['meta']['is_encrypted']}, repaired={r['meta']['is_repaired']})",
                f"content SHA-256: {r['sha']}", f"document_id   : {doc['document_id']}", "mode          : LOCAL validation only (not a dataset/network fetch)"]
    s.ck("Intake's file checks accept the PDF", r["intake_error"] is None)
    s.ck("'%PDF-' header present in the first 1024 bytes", r["data"][:1024].find(b"%PDF-") >= 0)
    s.ck("recorded size equals the file size on disk", doc["size_bytes"] == r["pdf"].stat().st_size)
    s.ck("recorded SHA-256 equals an independent hash of the file", doc["content_sha256"] == sha(r["pdf"]))
    s.ck("document_id = doc_ + first 12 hex of the SHA-256", doc["document_id"] == "doc_" + r["sha"][:12])
    s.ck("at least one page, not encrypted", doc["page_count"] >= 1 and not doc["is_encrypted"])
    for label, data in (("empty file", b""), ("text file saved as .pdf", b"hello, this is not a PDF"), ("truncated PDF (first 400 bytes)", r["data"][:400])):
        try:
            intake_stage.validate_pdf_bytes(data)
            s.neg(f"NEGATIVE {label}: rejected", False, "it was accepted")
        except intake_stage.IntakeError as err:
            s.neg(f"NEGATIVE {label}: rejected", True, f"{err.code}: {err.message}")
    try:
        intake_stage.validate_pdf_bytes(r["data"], max_bytes=100)
        s.neg("NEGATIVE size limit (100 bytes): rejected", False, "accepted")
    except intake_stage.IntakeError as err:
        s.neg("NEGATIVE size limit (100 bytes): rejected", err.code == "file_too_large", f"{err.code}")
    s.inspect = ["Open 01_intake.json: status accepted, the SHA-256, the page count.", "Compare the SHA-256 with: Get-FileHash <pdf> -Algorithm SHA256 (PowerShell).", "Confirm the record says 'NOT a dataset fetch'."]
    return s


# ------------------------------------------------------------------------------------------------------------ stage 2
def stage2(r):
    s = Stage(2)
    s.what = "Raw page-by-page reading of the PDF text layer: text, text blocks with number and position, tables, page status. No cleaning, no meaning, no OCR."
    s.command = f"python ragab_nlp\\reading\\reading_stage.py --pdf {rel(r['pdf'])} --summary"
    rd = r["reading"]
    dump(r["out"] / "02_reading.json", rd)
    s.files.append(("Reading result (JSON)", r["out"] / "02_reading.json"))
    info = RN.write_reading_pdf(rd, r["pdf"], r["out"] / "02_reading_blocks_annotated.pdf")
    s.files.append(("Annotated PDF: every Reading block with its number", r["out"] / "02_reading_blocks_annotated.pdf"))
    sm = rd["summary"]
    s.lines.append(f"status {rd['status']}; {rd['page_count']} page(s); {sm['total_text_blocks']} text blocks; {sm['total_tables']} table(s); pages needing OCR {sm['pages_needing_ocr']}")
    for p in rd["pages"]:
        s.lines.append(f"page {p['page_number']}: {p['status']}, {p['width']:.0f} x {p['height']:.0f} pt, rotation {p['rotation']}, {p['non_space_chars']} characters, {len(p['blocks'])} blocks, {len(p['tables'])} table(s)")
    s.lines.append("first blocks (order  [x0, y0, x1, y1]  text):")
    for b in rd["pages"][0]["blocks"][:8]:
        s.lines.append(f"   b{b['order']:<3}{[round(v) for v in b['bbox']]}  {short(b['text'].strip(), 50)!r}")
    s.ck("Reading completed", rd["status"] == "completed", rd["status"])
    s.ck("page count equals Intake's", rd["page_count"] == r["meta"]["page_count"] == len(rd["pages"]))
    s.ck("content digest carried from Intake equals the file's SHA-256", rd["intake_content_sha256"] == r["sha"])
    s.ck("document_id equals Intake's", rd["document_id"] == "doc_" + r["sha"][:12])
    s.ck("every page is text_readable (no OCR needed)", all(p["status"] == "text_readable" for p in rd["pages"]), str([p["status"] for p in rd["pages"]]))
    inside = all(0 <= b["bbox"][0] < b["bbox"][2] <= p["width"] + 0.5 and 0 <= b["bbox"][1] < b["bbox"][3] <= p["height"] + 0.5 for p in rd["pages"] for b in p["blocks"])
    s.ck("every block has a box inside its page", inside)
    s.ck("block order numbers are 0..n-1 on every page", all([b["order"] for b in p["blocks"]] == list(range(len(p["blocks"]))) for p in rd["pages"]))
    s.ck("text was read (characters > 0 on every page)", all(p["non_space_chars"] > 0 for p in rd["pages"]))
    s.ck("Reading made no classification or extraction", not any(k in rd for k in ("document_type", "header_fields", "type_resolution")))
    s.ck("coordinate convention is stated (points, origin top-left, rotation not applied)", "points" in rd["reader"]["coordinates"] and "OI-14" in rd["reader"]["coordinates"])
    s.ck("annotated PDF written (blocks drawn)", info["boxes_drawn"] == sm["total_text_blocks"], f"{info['boxes_drawn']} boxes")
    rej = reading_stage.read_document({"status": "rejected", "failure": {"code": "not_a_pdf", "message": "demo"}, "document_id": "doc_x", "source": {}})
    s.neg("NEGATIVE document rejected by Intake: not_read, no page", rej["status"] == "not_read" and rej["pages"] == [] and rej["failure"]["code"] == "intake_not_accepted", f"{rej['status']} / {rej['failure']['code']}")
    tmp = Path(tempfile.mkdtemp(prefix="six_stage_")) / "fake.pdf"
    tmp.write_text("this is not a pdf", encoding="utf-8")
    bad = reading_stage.read_document(reading_stage.local_pdf_record(tmp))
    s.neg("NEGATIVE a text file named fake.pdf: Reading fails cleanly", bad["status"] == "failed" and bad["failure"]["code"] == "cannot_open_pdf", f"{bad['status']} / {(bad['failure'] or {}).get('code')}")
    s.inspect = ["Open 02_reading_blocks_annotated.pdf: every text block of the page has a blue rectangle and its number bN.", "These numbers are exactly what Extraction later cites as block_orders.",
                 "Look at 02_reading.json: pages[0].blocks[...] with order, bbox and text; note there is no meaning yet (no field names)."]
    return s


# ------------------------------------------------------------------------------------------------------------ stage 3
def stage3(r):
    s = Stage(3)
    s.what = "Decides what KIND of document this is with the active TF-IDF + Logistic Regression model; below the threshold it says 'unresolved' instead of guessing. Also finds zones, labels and party roles."
    s.command = f"python ragab_nlp\\understanding\\pipeline.py --pdf {rel(r['pdf'])} --summary"
    und, tr = r["und"], r["und"]["type_resolution"]
    dump(r["out"] / "03_understanding.json", und)
    s.files.append(("Understanding result (JSON)", r["out"] / "03_understanding.json"))
    vis = r["out"] / "03_understanding_visual"
    vis.mkdir(exist_ok=True)
    (vis / "report.html").write_text(ID.build_html(r["pdf"].name, "six-stage walkthrough", r["pdf"], r["reading"], und, r["ext"]), encoding="utf-8")
    pngs = ID.write_overlay_pngs(vis, r["pdf"], r["reading"], und)
    s.files += [("Understanding visual report (existing inspect_document tool, reused)", vis / "report.html"), ("Understanding overlay PNG(s)", vis / pngs[0])]
    ml = tr.get("ml") or {}
    s.lines += [f"method        : {tr['method']}   model {ml.get('model_version')}   threshold {tr['decision_rule']['min_probability']}",
                f"status        : {tr['status']}   detected type: {tr.get('detected_type')}   (reason: {tr.get('reason')})",
                f"confidence    : {ml.get('probability')}  (best class '{ml.get('predicted_type')}'; an UNCALIBRATED probability: calibrated={ml.get('probabilities_calibrated')})",
                "top 3         : " + ", ".join(f"{t} {p}" for t, p in (ml.get("top") or [])[:3])]
    want, outcome = expected_type(r["pdf"])
    s.ck("the classifier used is the ACTIVE ML model", tr["method"] == "ml_tfidf_logreg" and ml.get("model_version") == MODEL, f"{tr['method']} / {ml.get('model_version')}")
    s.ck(f"decision threshold is {THRESHOLD}", tr["decision_rule"]["min_probability"] == THRESHOLD)
    s.ck("probability reported and in [0, 1]", isinstance(ml.get("probability"), float) and 0 <= ml["probability"] <= 1)
    s.ck("probabilities are labelled uncalibrated", ml.get("probabilities_calibrated") is False)
    if tr["status"] == "unresolved":
        s.ck("unresolved because the probability is below the threshold (no guess made)", ml["probability"] < THRESHOLD and tr.get("detected_type") is None, tr.get("reason"))
    else:
        s.ck("resolved: probability is at or above the threshold", ml["probability"] >= THRESHOLD, str(ml["probability"]))
        s.ck("a document type is set", bool(tr.get("detected_type")), str(tr.get("detected_type")))
        if want:
            s.ck(f"detected type equals the demo's recorded true type '{want}'", tr.get("detected_type") == want, str(tr.get("detected_type")))
    s.ck("language / zones / party analysis present", bool(und.get("pages")) and und.get("parties") is not None)
    d = refusal_chain()
    dtr = d["und"]["type_resolution"]
    s.neg("NEGATIVE safe refusal: demo_D_safe_refusal.pdf is UNRESOLVED (no guessed type)", dtr["status"] == "unresolved" and dtr.get("detected_type") is None and dtr["ml"]["probability"] < THRESHOLD,
          f"{dtr['status']}: best guess {dtr['ml']['predicted_type']} p={dtr['ml']['probability']} < {THRESHOLD}")
    empty = Path(tempfile.mkdtemp(prefix="no_models_"))
    try:
        pipeline.load_config(models_dir=empty)
        s.neg("NEGATIVE missing model is an ERROR, never a rules fallback", False, "load_config succeeded")
    except RuntimeError as err:
        s.neg("NEGATIVE missing model is an ERROR, never a rules fallback", "NOT used instead" in str(err), str(err)[:110] + "...")
    s.inspect = ["Look at the 'status', 'detected type' and 'confidence' lines. Confidence is a score, not a calibrated probability, and is NOT a claim about real-world accuracy.", "Open 03_understanding_visual/report.html: zones and regions drawn on the page.",
                 "Run this script with --pdf ...demo_D_safe_refusal.pdf to see the refusal path end to end."]
    return s


# ------------------------------------------------------------------------------------------------------------ stage 4
def stage4(r):
    s = Stage(4)
    s.what = "Reads the requested fields as printed (raw text) and the item table rows, each with its source reference (page, block, quote, box). Ambiguity is kept as ambiguity."
    s.command = f"python ragab_nlp\\extraction\\extraction_stage.py --pdf {rel(r['pdf'])} --summary"
    ext = r["ext"]
    dump(r["out"] / "04_extraction.json", ext)
    s.files.append(("Extraction result (JSON)", r["out"] / "04_extraction.json"))
    info = RN.write_extraction_pdf(ext, r["reading"], r["pdf"], r["out"] / "04_extraction_annotated.pdf")
    s.files.append(("Annotated PDF: the source reference of each extracted value", r["out"] / "04_extraction_annotated.pdf"))
    s.lines.append(f"status {ext['status']} ({ext['reason']})  type={ext['document_identity'].get('document_type')}")
    if ext["status"] not in ("extracted", "partial"):
        s.lines.append("nothing extracted: safe refusal (the document type is unresolved or unsupported)")
        s.ck("Extraction refuses safely: no field, no item", ext["status"] == "type_unresolved" and not ext["header_fields"] and not ext["items"], ext["status"])
        s.ck("no annotated box (nothing was extracted)", info["boxes_drawn"] == 0)
        return _stage4_neg(s)
    hf = ext["header_fields"]
    s.lines.append("header fields (field  state  raw value  source):")
    for fid, f in hf.items():
        if f.get("instances"):
            for i in f["instances"]:
                s.lines.append(f"   {fid:<32}{'extracted':<11}{short(i.get('raw_value')):<36}{loc(i)}")
        else:
            s.lines.append(f"   {fid:<32}{f['state']:<11}{short(f.get('raw_value')):<36}{loc(f)}")
    rows = [row for ch in ext["items"] for row in ch["rows"] if row.get("kind") == "row"]
    s.lines.append(f"item rows: {len(rows)}  (alignment {[row['alignment'] for row in rows]})")
    for row in rows[:6]:
        s.lines.append(f"   {row['row_id']:<10}" + "  ".join(f"{c['column'].replace('col_', '')}={short(c.get('raw_value'), 22)!r}" for c in row["cells"] if c["state"] == "extracted"))
    cells = [c for row in rows for c in row["cells"]]
    amb = [c for c in cells if c["state"] == "ambiguous"]
    s.lines.append(f"ambiguous item cells: {len(amb)}" + ("  (no source reference exists for them: an Extraction 0.1 limit)" if amb else ""))
    s.ck("Extraction produced fields (status extracted / partial)", ext["status"] in ("extracted", "partial"))
    ext_states = [f["state"] for f in hf.values() if not f.get("instances")]
    s.ck("at least one header field extracted", "extracted" in ext_states or any(f.get("instances") for f in hf.values()))
    s.ck("every extracted header value has a source reference", all(bool(f.get("evidence")) for f in hf.values() if f["state"] == "extracted" and not f.get("instances")))
    s.ck("every extracted item cell has a source reference", all(c.get("evidence") for c in cells if c["state"] == "extracted"))
    s.ck("every reference has page, block, quote and box", all(isinstance(e, dict) and all(k in e for k in ("page_number", "block_orders", "quote", "bbox")) for f in hf.values() for e in (f.get("evidence") or []) if isinstance(e, dict)))
    s.ck("references are block-level (location_precision 'block')", all(e.get("location_precision") == "block" for f in hf.values() for e in (f.get("evidence") or [])))
    s.ck("ambiguous item cells carry NO reference (nothing invented)", all(not c.get("evidence") for c in amb))
    s.ck("document_id equals Reading's", ext["document_id"] == r["reading"]["document_id"])
    s.ck("annotated PDF written", info["boxes_drawn"] > 0, f"{info['boxes_drawn']} boxes")
    return _stage4_neg(s)


def _stage4_neg(s):
    d = refusal_chain()
    s.neg("NEGATIVE unresolved document: Extraction claims no field", d["ext"]["status"] == "type_unresolved" and not d["ext"]["header_fields"] and not d["ext"]["items"], f"demo_D -> {d['ext']['status']}")
    s.inspect = ["Open 04_extraction_annotated.pdf: purple boxes mark the block each value was read from; labels are the field names.", "In 04_extraction.json look at header_fields.<field>.raw_value and .evidence (page_number, block_orders, quote, bbox).",
                 "Values are RAW text exactly as printed (e.g. '£720.60'): Extraction does not convert them."]
    return s


# ------------------------------------------------------------------------------------------------------------ stage 5
def stage5(r):
    s = Stage(5)
    s.what = "Turns raw text into typed candidates (amounts, quantities, dates, tax rate, currency code, total weight) by named rules, keeping the raw value and the source reference. Never guesses: ambiguous stays ambiguous."
    s.command = f"python ragab_nlp\\interpretation\\interpretation_stage.py --pdf {rel(r['pdf'])} --summary"
    it, ext = r["interp"], r["ext"]
    dump(r["out"] / "05_interpretation.json", it)
    s.files.append(("Interpretation result (JSON)", r["out"] / "05_interpretation.json"))
    info = RN.write_interpretation_pdf(it, r["reading"], r["pdf"], r["out"] / "05_interpretation_annotated.pdf")
    s.files.append(("Annotated PDF: typed value at its unchanged source", r["out"] / "05_interpretation_annotated.pdf"))
    s.lines.append(f"status {it['status']} ({it['reason']})  rules {it['rules_version']}")
    if it["status"] != "interpreted":
        s.ck("Interpretation refuses safely (nothing was extracted)", it["status"] == "not_interpreted" and not it["header_fields"], it["status"])
        return _stage5_neg(s, r)
    c = it["context"]
    s.lines.append(f"context: decimal mark from unambiguous amounts {c['decimal_mark_from_unambiguous_amounts']!r}; numeric date order {c['numeric_date_order_by_separator']}")
    s.lines.append("header fields (field  status  raw -> interpreted  [rule]):")
    for fid, f in it["header_fields"].items():
        for i in f.get("instances") or [f]:
            s.lines.append(f"   {fid:<32}{i['interpretation_status']:<15}{short(i.get('raw_value'), 22)!r:<26}-> {short(i.get('interpreted_value'), 18):<20}[{i['rule_id']}]")
    s.lines.append(f"summary: header {it['summary']['header_fields']}; item cells {it['summary']['item_cells']}")
    all_nodes = [node for f in it["header_fields"].values() for node in (f.get("instances") or [f])] + [cell for ch in it["items"] for row in ch["rows"] for cell in row["cells"]]
    ext_recs = {}
    for fid, f in ext["header_fields"].items():
        if f.get("instances"):
            for i, inst in enumerate(f["instances"]):
                ext_recs[("h", fid, i)] = (inst.get("raw_value"), "extracted", inst.get("evidence"))
        else:
            ext_recs[("h", fid, None)] = (f.get("raw_value"), f.get("state"), f.get("evidence"))
    for ch in ext["items"]:
        for row in ch["rows"]:
            for cell in row.get("cells", []):
                ext_recs[("c", row["row_id"], cell["column"])] = (cell.get("raw_value"), cell.get("state"), cell.get("evidence"))
    same, n = 0, 0
    for fid, f in it["header_fields"].items():
        for i, node in enumerate(f.get("instances") or [f]):
            key = ("h", fid, i if f.get("instances") else None)
            n += 1
            same += (node["raw_value"], node["extraction_state"], node.get("evidence")) == ext_recs[key]
    for ch in it["items"]:
        for row in ch["rows"]:
            for node in row["cells"]:
                n += 1
                same += (node["raw_value"], node["extraction_state"], node.get("evidence")) == ext_recs[("c", row["row_id"], node["field_id"])]
    s.ck("every record keeps Extraction's raw value, state and reference unchanged", same == n and n > 0, f"{same}/{n}")
    s.ck("no ambiguous record carries an interpreted value", all(x.get("interpreted_value") is None for x in all_nodes if x["interpretation_status"] == "ambiguous"))
    s.ck("every record names a rule id and rule version", all(x.get("rule_id") and x.get("rule_version") == "interp-0.1.0" for x in all_nodes))
    s.ck("at least one value was interpreted by a rule", any(x["interpretation_status"] == "interpreted" for x in all_nodes))
    s.ck("a bare currency symbol is never turned into a code", all(x.get("interpreted_value") is None for x in all_nodes if x["field_id"] == "currency" and x["interpretation_status"] != "interpreted"))
    s.ck("deterministic: a second run is identical", json.dumps(I.interpret(copy.deepcopy(ext), r["rules"][1]), sort_keys=True) == json.dumps(it, sort_keys=True))
    I.interpret(ext, r["rules"][1])                                                  # run on the Extraction object ITSELF (not a copy) ...
    EV.build_evidence(it, r["reading"], ext, rules=r["rules"][2])                    # ... and let Evidence read it too
    s.ck("the Extraction result is unchanged after Interpretation and Evidence ran on it", json.dumps(ext, sort_keys=True) == r["ext_snapshot"])
    s.ck("annotated PDF written", info["boxes_drawn"] > 0, f"{info['boxes_drawn']} boxes")
    return _stage5_neg(s, r)


def _stage5_neg(s, r):
    try:
        I.interpret(r["reading"])
        s.neg("NEGATIVE Interpretation fed a Reading result: rejected", False, "accepted")
    except ValueError as err:
        s.neg("NEGATIVE Interpretation fed a Reading result: rejected", "Stage 04 Extraction" in str(err), str(err)[:100])
    d = refusal_chain()
    s.neg("NEGATIVE unresolved document: not_interpreted, no field", d["interp"]["status"] == "not_interpreted" and not d["interp"]["header_fields"], f"demo_D -> {d['interp']['status']}")
    s.inspect = ["Open 05_interpretation_annotated.pdf: teal boxes; labels show field=typed value, or field<status> for ambiguous/unsupported values (dashed).", "In 05_interpretation.json compare raw_value and interpreted_value of total_value; note the currency stays ambiguous.",
                 "The reference (evidence) is the SAME as in Extraction: Interpretation never invents or changes it."]
    return s


# ------------------------------------------------------------------------------------------------------------ stage 6
def stage6(r):
    s = Stage(6)
    s.what = "Checks every source reference against Reading (document, digest, page, block, box, quote, consistency with Extraction), gives each candidate a deterministic evidence id and draws the validated locations. Location support only: NOT 'true', NOT 'approved'."
    s.command = f"python ragab_nlp\\evidence\\evidence_stage.py --pdf {rel(r['pdf'])} --summary --report-dir <folder>"
    ev, rd = r["ev"], r["reading"]
    dump(r["out"] / "06_evidence.json", ev)
    s.files.append(("Evidence result (JSON)", r["out"] / "06_evidence.json"))
    before = sha(r["pdf"])
    rep = RN.write_report_files(ev, rd, r["pdf"], r["out"] / "06_evidence_visual")
    s.files += [("Evidence HTML report (page images, highlights, statuses, checks)", Path(rep["html"]))]
    ap = rep["annotated_pdf"]
    if ap.get("written"):
        s.files.append(("Annotated PDF: validated source locations", Path(ap["written"])))
    si = ev["source_identity"]
    s.lines += [f"status {ev['status']} ({ev['reason']})", f"source digest {si['source_digest']['value']}", f"evidence_source_version {si['evidence_source_version']}   application_document_version {si['application_document_version']} (not supplied)   file check: {si['source_file_check']['status']}"]
    s.lines += [f"{c['check']} {c['result']:<6}{c['detail']}" for c in ev["input_consistency"]]
    if ev["status"] != "evidenced":
        s.ck("Evidence refuses safely: no record, no id", ev["status"] == "not_evidenced" and ev["records"] == [] and ev["index"] == {}, ev["status"])
        s.ck("the document is still identified by its digest", si["source_digest"]["value"] == r["sha"])
        return _stage6_neg(s, r)
    sm = ev["summary"]
    s.lines.append(f"summary: {sm['records']} records; evidence_status {sm['evidence_status']}; {sm['references']} references ({sm['distinct_references']} distinct); failed checks {sm['failed_checks'] or 'none'}")
    s.lines.append("records (evidence id  field / cell  value status  evidence status  source):")
    for q in ev["records"]:
        label = q["target"]["path"].replace("header/", "").replace("item/", "")
        a = next((x["as_given"] for x in q["references"] if isinstance(x["as_given"], dict)), None)
        where = f"p{a['page_number']} b{a['block_orders']} {q['location_precision']}" if a else (f"page context p{q['page_context']['page_number']} (not evidence)" if q.get("page_context") else "-")
        s.lines.append(f"   {q['evidence_id']}  {short(label, 38):<40}{q['value_status']['interpretation_status']:<15}{q['evidence_status']:<28}{where}")
    s.lines.append("location_verified = source LOCATION support only (block level); it never means the value is true or approved.")
    s.ck("input consistency IC-1/IC-2/IC-3 pass", all(c["result"] == "pass" for c in ev["input_consistency"]), str([c["result"] for c in ev["input_consistency"]]))
    s.ck("evidence status 'evidenced'", ev["status"] == "evidenced")
    s.ck("no failed check on any reference", sm["failed_checks"] == {}, str(sm["failed_checks"]))
    s.ck("no invalid_reference record", "invalid_reference" not in sm["evidence_status"])
    s.ck("every record has a unique deterministic id in the index", len(ev["index"]) == len(ev["records"]) == len({q["evidence_id"] for q in ev["records"]}) and all(k.startswith("ev_") for k in ev["index"]))
    s.ck("every record is bound to this PDF's SHA-256", all(q["document"]["source_digest"] == r["sha"] for q in ev["records"]))
    s.ck("every reference is location_verified or location_partially_verified", all(x["reference_status"] in ("location_verified", "location_partially_verified") for q in ev["records"] for x in q["references"]))
    s.ck("value status and evidence status are kept separately in every record", all("interpretation_status" in q["value_status"] and q["evidence_status"] in EV.STATUSES for q in ev["records"]))
    s.ck("ambiguous values stay ambiguous (no interpreted value)", all(q["candidate"]["interpreted_value"] is None for q in ev["records"] if q["value_status"]["interpretation_status"] == "ambiguous"))
    s.ck("records without a reference have no box or quote", all('"bbox"' not in json.dumps(q) for q in ev["records"] if not q["references"]))
    s.ck("annotated PDF written and boxes drawn", ap.get("status") == "written" and ap["boxes_drawn"] > 0, f"{ap.get('boxes_drawn')} boxes")
    s.ck("the original PDF is byte-identical after annotation", sha(r["pdf"]) == before == r["sha"])
    return _stage6_neg(s, r)


def _stage6_neg(s, r):
    ev, rd = r["ev"], r["reading"]
    changed = Path(tempfile.mkdtemp(prefix="six_stage_")) / "changed.pdf"
    changed.write_bytes(r["data"] + b"\n% a later edit")
    chg = EV.build_evidence(copy.deepcopy(r["interp"]), copy.deepcopy(rd), copy.deepcopy(r["ext"]), pdf_path=changed)
    refs = [q for q in chg["records"] if q["references"]]
    if refs:
        s.neg("NEGATIVE a CHANGED PDF file: source-digest mismatch, every reference invalid", chg["source_identity"]["source_file_check"]["status"] == "digest_mismatch" and all(q["evidence_status"] == "invalid_reference" for q in refs),
              f"{len(refs)} records invalid; file check {chg['source_identity']['source_file_check']['status']}")
        s.neg("NEGATIVE the evidence never switches to the changed file", chg["source_identity"]["evidence_source_version"] == "sha256:" + r["sha"], chg["source_identity"]["evidence_source_version"][:30] + "...")
        info = RN.write_annotated_pdf(chg, rd, changed, changed.parent / "x_annotated.pdf")
        s.neg("NEGATIVE no highlight is drawn on the changed file", info["status"] == "refused" and not (changed.parent / "x_annotated.pdf").exists(), info["reason"][:90])
        def tamper(node):
            for e in (node["evidence"] if isinstance(node["evidence"], list) else [node["evidence"]]):
                e["quote"] = "999.99 (tampered)"
        name = next(f for f, v in r["ext"]["header_fields"].items() if v["state"] == "extracted" and v.get("evidence") and not v.get("instances"))
        ext2, int2 = copy.deepcopy(r["ext"]), copy.deepcopy(r["interp"])
        tamper(ext2["header_fields"][name]); tamper(int2["header_fields"][name])
        bad = EV.build_evidence(int2, copy.deepcopy(rd), ext2)
        q = next(x for x in bad["records"] if x["target"]["path"] == f"header/{name}")
        s.neg(f"NEGATIVE a tampered quote in '{name}': invalid_reference (EV-09)", q["evidence_status"] == "invalid_reference" and "EV-09" in [c["check"] for x in q["references"] for c in x["checks"] if c["result"] == "fail"], q["evidence_status"])
        first = ev["records"][0]
        s.neg("NEGATIVE asking for the evidence with a different (newer) digest: version_mismatch, no record", EV.resolve(ev, first["evidence_id"], expected_source_digest="f" * 64)["status"] == "version_mismatch")
    d = refusal_chain()
    s.neg("NEGATIVE unresolved document: not_evidenced, no record, no id", d["ev"]["status"] == "not_evidenced" and d["ev"]["records"] == [] and d["ev"]["index"] == {}, f"demo_D -> {d['ev']['status']}")
    s.inspect = ["Open 06_evidence_visual/*_evidence_annotated.pdf: GREEN boxes = location_verified (block level). Boxes are the WHOLE block holding the value. Dashed = the value itself is ambiguous.", "Open 06_evidence_visual/evidence_report.html: page image with highlights, then the table: raw value, interpreted value, value status, evidence status, evidence id, failed/unavailable checks.",
                 "Find the ambiguous currency: value status 'ambiguous', evidence status 'location_verified' - two different things.", "Records with evidence status not_required (field absent) or missing_evidence (no reference) have NO highlight by design."]
    return s


# ------------------------------------------------------------------------------------------------------------ report
def write_reports(stages, r, started):
    out = r["out"]
    total_checks = sum(len(s.checks) + len(s.negatives) for s in stages)
    ok_checks = sum(c[1] for s in stages for c in s.checks + s.negatives)
    overall = all(s.passed() for s in stages)
    data = {"generated_at": started, "pdf": rel(r["pdf"]), "sha256": r["sha"], "overall_automatic_checks": "PASS" if overall else "FAIL", "checks_passed": ok_checks, "checks_total": total_checks,
            "manual_verification": "NOT recorded - for the project owner to complete", "model": MODEL, "threshold": THRESHOLD,
            "stages": [{"n": s.n, "title": s.title, "what": s.what, "command": s.command, "result": "PASS" if s.passed() else "FAIL", "output": s.lines, "checks": [list(c) for c in s.checks],
                        "negative_scenarios": [list(c) for c in s.negatives], "files": [[a, rel(b)] for a, b in s.files], "inspect": s.inspect} for s in stages]}
    dump(out / "six_stage_report.json", data)
    md = [f"# Six-stage walkthrough report - {rel(r['pdf'])}", "", f"Generated {started} (this report only). Same PDF for all six stages. SHA-256 `{r['sha']}`. Synthetic data; no accuracy claim.", "",
          f"**Automatic checks: {'PASS' if overall else 'FAIL'} ({ok_checks}/{total_checks})**. **Manual verification: NOT recorded** - tick the checklist below yourself after running and inspecting.", "",
          "| Stage | Automatic result | Checks | Negative scenarios |", "|---|---|---|---|"]
    md += [f"| {s.n} {s.title} | {'PASS' if s.passed() else 'FAIL'} | {sum(c[1] for c in s.checks)}/{len(s.checks)} | {sum(c[1] for c in s.negatives)}/{len(s.negatives)} |" for s in stages]
    for s in stages:
        md += ["", f"## Stage {s.n} - {s.title}  [{'PASS' if s.passed() else 'FAIL'}]", "", f"**What it does:** {s.what}", "", f"**Run this stage alone:** `{s.command}`", "", "```"] + s.lines + ["```", "", "Checks:", ""]
        md += [f"- {'PASS' if ok else 'FAIL'} - {n}" + (f" ({d})" if d else "") for n, ok, d in s.checks] + ["", "Negative scenarios:", ""] + [f"- {'PASS' if ok else 'FAIL'} - {n}" + (f" ({d})" if d else "") for n, ok, d in s.negatives]
        md += ["", "Files:", ""] + [f"- {a}: `{rel(b)}`" for a, b in s.files] + ["", "What to inspect:", ""] + [f"- {x}" for x in s.inspect]
    md += ["", "## Manual verification checklist (deliberately UNTICKED)", ""] + [f"- [ ] Stage {s.n} {s.title}: I ran the command, opened the files, and the result matches what the report describes." for s in stages]
    md += ["- [ ] The same PDF was used throughout and its SHA-256 is identical in stages 1, 2 and 6.", "- [ ] I looked at the annotated PDFs and the highlighted blocks contain the values named in their labels.", "- [ ] I understand location_verified means location support only, not truth or approval.", "",
           "Signed / dated by the project owner (not by the assistant): ______________________"]
    (out / "six_stage_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    esc = html.escape
    body = [f"<h1>Six-stage walkthrough - {esc(rel(r['pdf']))}</h1><p>Generated {esc(started)} (this report only). Same PDF for all six stages. SHA-256 <code>{r['sha']}</code>. Synthetic data; no accuracy claim.</p>",
            f"<p class=\"{'ok' if overall else 'bad'}\"><b>Automatic checks: {'PASS' if overall else 'FAIL'} ({ok_checks}/{total_checks})</b> &nbsp; <b>Manual verification: NOT recorded</b> - tick the checklist at the end yourself.</p>",
            "<table><tr><th>Stage</th><th>Result</th><th>Checks</th><th>Negative scenarios</th></tr>" + "".join(
                f"<tr><td><a href='#s{s.n}'>{s.n} {esc(s.title)}</a></td><td class=\"{'ok' if s.passed() else 'bad'}\">{'PASS' if s.passed() else 'FAIL'}</td><td>{sum(c[1] for c in s.checks)}/{len(s.checks)}</td><td>{sum(c[1] for c in s.negatives)}/{len(s.negatives)}</td></tr>" for s in stages) + "</table>"]
    for s in stages:
        files = "".join(f"<li>{esc(a)}: <a href='{esc(str(Path(b).resolve().relative_to(out.resolve())).replace(chr(92), '/'))}'>{esc(Path(b).name)}</a></li>" for a, b in s.files)
        chk = "".join(f"<tr><td class=\"{'ok' if ok else 'bad'}\">{'PASS' if ok else 'FAIL'}</td><td>{esc(n)}</td><td>{esc(d)}</td></tr>" for n, ok, d in s.checks)
        neg = "".join(f"<tr><td class=\"{'ok' if ok else 'bad'}\">{'PASS' if ok else 'FAIL'}</td><td>{esc(n)}</td><td>{esc(d)}</td></tr>" for n, ok, d in s.negatives)
        body.append(f"<h2 id='s{s.n}'>Stage {s.n} - {esc(s.title)} <span class=\"{'ok' if s.passed() else 'bad'}\">[{'PASS' if s.passed() else 'FAIL'}]</span></h2><p><b>What it does:</b> {esc(s.what)}</p><p><b>Run alone:</b> <code>{esc(s.command)}</code></p>"
                    f"<pre>{esc(chr(10).join(s.lines))}</pre><h4>Checks</h4><table>{chk}</table><h4>Negative scenarios</h4><table>{neg}</table><h4>Files</h4><ul>{files}</ul><h4>What to inspect</h4><ul>{''.join(f'<li>{esc(x)}</li>' for x in s.inspect)}</ul>")
    items = [f"Stage {s.n} {s.title}: I ran the command, opened the files, and the result matches what the report describes." for s in stages] + [
        "The same PDF was used throughout and its SHA-256 is identical in stages 1, 2 and 6.", "I looked at the annotated PDFs and the highlighted blocks contain the values named in their labels.", "I understand location_verified means location support only, not truth or approval."]
    body.append("<h2>Manual verification checklist (deliberately unticked)</h2>" + "".join(f"<p><input type='checkbox'> {esc(i)}</p>" for i in items) + "<p>Signed / dated by the project owner (not by the assistant): ______________________</p>")
    css = "body{font-family:Segoe UI,Arial,sans-serif;margin:20px;max-width:1100px;color:#222}table{border-collapse:collapse;font-size:13px;margin:6px 0}td,th{border:1px solid #bbb;padding:3px 7px;vertical-align:top}pre{background:#f4f4f4;padding:8px;overflow:auto;font-size:12px}.ok{color:#0b7a33;font-weight:bold}.bad{color:#c0392b;font-weight:bold}code{background:#eee;padding:1px 4px}"
    (out / "six_stage_report.html").write_text(f"<!doctype html><html><head><meta charset='utf-8'><title>Six-stage walkthrough</title><style>{css}</style></head><body>{''.join(body)}</body></html>", encoding="utf-8")
    return overall, ok_checks, total_checks


def print_stage(s):
    print("\n" + "=" * 118)
    print(f"STAGE {s.n} - {s.title}   [{'PASS' if s.passed() else 'FAIL'}]")
    print("=" * 118)
    print(f"What it does : {s.what}")
    print(f"Run it alone : {s.command}")
    print("-" * 118)
    for ln in s.lines:
        print("  " + ln)
    print("  checks:")
    for n, ok, d in s.checks:
        print(f"    {'PASS' if ok else 'FAIL'}  {n}" + (f"   [{d}]" if d and not ok else ""))
    print("  negative scenarios:")
    for n, ok, d in s.negatives:
        print(f"    {'PASS' if ok else 'FAIL'}  {n}" + (f"   [{d}]" if d else ""))
    print("  output files:")
    for a, b in s.files:
        print(f"    {a}\n        {b}")
    print("  what to inspect:")
    for x in s.inspect:
        print(f"    - {x}")


def main():
    ap = argparse.ArgumentParser(description="Six-stage walkthrough: one PDF, all stages, one combined report.")
    ap.add_argument("--pdf", default=str(DEFAULT_PDF), help="the PDF to walk through (default demo_B_purchase_order.pdf)")
    ap.add_argument("--out", help="output folder (default evaluation/results/six_stage_walkthrough/<pdf name>)")
    ap.add_argument("--stage", type=int, choices=range(1, 7), help="print only this stage (all six are still run and written)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    pdf = Path(args.pdf)
    if not pdf.is_file():
        print(f"ERROR: PDF not found: {pdf}", file=sys.stderr)
        sys.exit(2)
    out = Path(args.out) if args.out else OUT_BASE / pdf.stem
    out.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    try:
        r = run_chain(pdf, out)
    except RuntimeError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)
    if r["intake_error"]:
        s = stage1(r)
        print_stage(s)
        print(f"\nThe walkthrough stops here: Intake rejected the file ({r['intake_error'][0]}). Later stages are not run.")
        sys.exit(1)
    stages = [stage1(r), stage2(r), stage3(r), stage4(r), stage5(r), stage6(r)]
    for s in stages:
        if args.stage in (None, s.n):
            print_stage(s)
    overall, ok_checks, total = write_reports(stages, r, started)
    print("\n" + "=" * 118)
    print(f"SIX-STAGE RESULT for {rel(pdf)}  (SHA-256 {r['sha'][:16]}...)")
    for s in stages:
        print(f"  Stage {s.n} {s.title:<42}{'PASS' if s.passed() else 'FAIL'}   checks {sum(c[1] for c in s.checks)}/{len(s.checks)}   negative scenarios {sum(c[1] for c in s.negatives)}/{len(s.negatives)}")
    print(f"  AUTOMATIC CHECKS: {'PASS' if overall else 'FAIL'} ({ok_checks}/{total})   model {MODEL}, threshold {THRESHOLD}")
    print("  MANUAL VERIFICATION: NOT recorded. These are the assistant's automatic checks on synthetic data; the checklist in the report is yours to tick.")
    print(f"  combined report : {out / 'six_stage_report.html'}\n                    {out / 'six_stage_report.md'}\n  all files       : {out}")
    sys.exit(0 if overall else 1)


if __name__ == "__main__":
    main()

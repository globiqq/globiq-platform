"""Stage 06 Evidence: executable DEMO RUNNER with real PASS/FAIL checks.

PART 1 (end-to-end, ids E-xx): the demo PDFs (evaluation/manual_review/demo_pdfs/, copies of SYNTHETIC dataset documents) go through the REAL chain
        PDF -> Intake (file validation) -> Reading -> Understanding (the ACTIVE ML classifier) -> Extraction -> Interpretation -> Evidence.
        For each valid document an HTML report and an ANNOTATED PDF COPY are written (the original is never modified).
PART 2 (tamper, ids T-xx): the REAL output for demo_B_purchase_order.pdf is copied in memory and ONE thing is damaged (a version, a digest, a page, a box, a quote, a row id ...).
        The Evidence stage must then report exactly that damage. The original files are untouched; nothing is written back.
PART 3 (visual, ids V-xx): what is and is not drawn on the annotated copies.

Every scenario prints what was given, the ACTUAL result and the EXPECTED result written in this file. Nothing is hard-coded to pass: a changed rule or model makes the affected check
FAIL. Exit code 0 only if every selected scenario passes. This proves the documented behaviour on synthetic documents; it is not an accuracy measurement and not manual acceptance.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_evidence_demo.py                 # everything
    python ragab_nlp/evaluation/manual_review/run_evidence_demo.py --part e2e      # or: tamper | visual
    python ragab_nlp/evaluation/manual_review/run_evidence_demo.py --only T-04     # one scenario
    python ragab_nlp/evaluation/manual_review/run_evidence_demo.py --list
Writes evaluation/results/evidence_demo/ (full run: evidence_demo_report.json and .md; per document: evidence.json, evidence_report.html, <name>_evidence_annotated.pdf).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for sub in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence"):
    sys.path.insert(0, str(ROOT / sub))
import evidence_render as RN  # noqa: E402
import evidence_stage as EV  # noqa: E402
import extraction_stage  # noqa: E402
import intake_stage  # noqa: E402
import interpretation_stage as I  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

DEMO_DIR = HERE / "demo_pdfs"
OUT = ROOT / "evaluation" / "results" / "evidence_demo"
MODEL = "tfidf-logreg-378bf20cb5e6"
B = "demo_B_purchase_order"
_CACHE = {}


# ------------------------------------------------------------------------------------------------------------ real chain (cached)
def chain(name):
    if name not in _CACHE:
        pdf = DEMO_DIR / f"{name}.pdf"
        if not _CACHE.get("_cfg"):
            _CACHE["_cfg"] = (pipeline.load_config(), extraction_stage.load_rules(), I.load_rules(), EV.load_rules())
        cfg, xr, ir, er = _CACHE["_cfg"]
        data = pdf.read_bytes()
        intake_meta, _ = intake_stage.validate_pdf_bytes(data)          # Intake's own file checks (local file: not a dataset fetch)
        rd = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
        und = pipeline.understand(rd, cfg)
        ext = extraction_stage.extract(rd, und, xr)
        interp = I.interpret(copy.deepcopy(ext), ir)
        ev = EV.build_evidence(interp, rd, ext, pdf_path=pdf, rules=er)
        _CACHE[name] = {"pdf": pdf, "sha": hashlib.sha256(data).hexdigest(), "intake": intake_meta, "reading": rd, "und": und, "ext": ext, "interp": interp, "ev": ev}
    return _CACHE[name]


def damaged(name, fn):
    """Evidence built from a DEEP COPY of the real output of `name` after fn(reading, ext, interp) damaged the copy. Returns (evidence, reading_copy)."""
    c = chain(name)
    rd, ext, interp = copy.deepcopy(c["reading"]), copy.deepcopy(c["ext"]), copy.deepcopy(c["interp"])
    kw = fn(rd, ext, interp) or {}
    return EV.build_evidence(interp, rd, ext, rules=_CACHE["_cfg"][3], **kw), rd


def hdr_ref(node):
    ev = node.get("evidence")
    return (ev[0] if isinstance(ev, list) else ev)


def both_total(fn):
    """damage the FIRST reference of total_value identically in Extraction and Interpretation (so only the check under test fails)"""
    def f(rd, ext, interp):
        for stage in (ext, interp):
            fn(hdr_ref(stage["header_fields"]["total_value"]), rd)
    return f


def rec(res, path):
    return next(r for r in res["records"] if r["target"]["path"] == path)


def failed(r):
    return sorted({c["check"] for x in r["references"] for c in x["checks"] if c["result"] == "fail"} | {c["check"] for c in r["record_checks"] if c["result"] == "fail"})


def unavailable(r):
    return sorted({c["check"] for x in r["references"] for c in x["checks"] if c["result"] == "unavailable"})


def detail(r, check):
    for x in r["references"]:
        for c in x["checks"]:
            if c["check"] == check and c["result"] != "pass":
                return c["detail"]
    for c in r["record_checks"]:
        if c["check"] == check and c["result"] != "pass":
            return c["detail"]
    return ""


class Run:
    def __init__(self):
        self.checks, self.lines = [], []

    def ck(self, name, ok, info=""):
        self.checks.append((name, bool(ok), info))

    def show(self, text):
        self.lines.append(text)


# ------------------------------------------------------------------------------------------------------------ PART 1: end-to-end
E2E = {   # name: (records, references, distinct references, evidence_status counts, headline)
    "demo_A1_invoice": (37, 35, 28, {"location_verified": 34, "not_required": 3}, "invoice headers and item rows"),
    "demo_A2_invoice": (37, 35, 28, {"location_verified": 34, "not_required": 3}, "second invoice layout"),
    B: (28, 27, 22, {"location_verified": 24, "not_required": 4}, "purchase order headers and item rows"),
    "demo_C1_packing_slip": (29, 26, 21, {"location_verified": 25, "not_required": 4}, "packing slip fields and item rows"),
    "demo_C2_packing_slip_wrapped": (38, 30, 24, {"location_verified": 29, "missing_evidence": 4, "not_required": 5}, "packing slip with wrapped (ambiguous) item cells"),
}


def run_e2e(name):
    r = Run()
    c = chain(name)
    ev, rd, interp, ext = c["ev"], c["reading"], c["interp"], c["ext"]
    n, refs, distinct, counts, _ = E2E[name]
    s = ev["summary"]
    r.show(f"input    : {name}.pdf  sha256 {c['sha'][:16]}...  Intake file checks: {c['intake']}")
    r.show(f"chain    : Reading ({rd['page_count']} page, {rd['summary']['total_text_blocks']} blocks) -> Understanding type={interp['document_identity'].get('document_type')} "
           f"(ML {c['und']['type_resolution']['ml']['model_version']}, p={c['und']['type_resolution']['ml']['probability']}) -> Extraction -> Interpretation -> Evidence")
    r.show(f"result   : {ev['status']}; {s['records']} records; evidence_status {s['evidence_status']}; references {s['references']} ({s['distinct_references']} distinct); failed checks {s['failed_checks'] or 'none'}")
    r.show(f"expected : {n} records; {counts}; {refs} references ({distinct} distinct); no failed check")
    r.ck("evidence status 'evidenced'", ev["status"] == "evidenced", ev["reason"])
    r.ck("record count", s["records"] == n, f"{s['records']} vs {n}")
    r.ck("evidence_status counts", s["evidence_status"] == counts, f"{s['evidence_status']} vs {counts}")
    r.ck("reference counts (total, distinct)", (s["references"], s["distinct_references"]) == (refs, distinct), f"{(s['references'], s['distinct_references'])}")
    r.ck("no failed check anywhere", s["failed_checks"] == {}, str(s["failed_checks"]))
    r.ck("every reference location_verified", all(x["reference_status"] == "location_verified" for q in ev["records"] for x in q["references"]))
    r.ck("source digest == SHA-256 of the file bytes", ev["source_identity"]["source_digest"]["value"] == hashlib.sha256(c["pdf"].read_bytes()).hexdigest())
    r.ck("file re-hash verified", ev["source_identity"]["source_file_check"]["status"] == "verified")
    r.ck("evidence_source_version = sha256:<digest>", ev["source_identity"]["evidence_source_version"] == "sha256:" + c["sha"])
    r.ck("application_document_version is null (not supplied)", ev["source_identity"]["application_document_version"] is None)
    r.ck("active ML model", c["und"]["type_resolution"]["ml"]["model_version"] == MODEL and c["und"]["type_resolution"]["method"] == "ml_tfidf_logreg")
    r.ck("every record has an id in the index", all(q["evidence_id"] in ev["index"] for q in ev["records"]) and len(ev["index"]) == len(ev["records"]))
    r.ck("candidates copied unchanged from Interpretation", all(q["candidate"]["raw_value"] == interp["header_fields"][q["target"]["field_id"]]["raw_value"] for q in ev["records"] if q["target"]["kind"] == "header_field"))
    r.ck("ambiguous values stay ambiguous", all(q["candidate"]["interpreted_value"] is None for q in ev["records"] if q["value_status"]["interpretation_status"] == "ambiguous"))
    d = OUT / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "evidence.json").write_text(json.dumps(ev, indent=2, ensure_ascii=False), encoding="utf-8")
    before = hashlib.sha256(c["pdf"].read_bytes()).hexdigest()
    info = RN.write_report_files(ev, rd, c["pdf"], d)
    pdf_out = Path(info["annotated_pdf"]["written"])
    r.show(f"files    : {d / 'evidence.json'} | {info['html']} | {pdf_out}   (boxes drawn: {info['annotated_pdf']['boxes_drawn']})")
    r.ck("annotated PDF copy written, original unchanged", pdf_out.exists() and hashlib.sha256(c["pdf"].read_bytes()).hexdigest() == before and pdf_out != c["pdf"])
    r.ck("boxes drawn == verified/partial references (grouped)", info["annotated_pdf"]["boxes_drawn"] == len(RN.evidence_boxes(ev)) > 0)
    r.ck("HTML report written", Path(info["html"]).exists() and ev["records"][0]["evidence_id"] in Path(info["html"]).read_text(encoding="utf-8"))
    if name == "demo_C2_packing_slip_wrapped":
        miss = [q for q in ev["records"] if q["evidence_status"] == "missing_evidence"]
        r.show("ambiguous : " + "; ".join(f"{q['target']['row_id']}/{q['target']['column_id']} -> {q['evidence_status']} (page context p{q['page_context']['page_number']}, no box, no quote)" for q in miss))
        r.ck("4 ambiguous wrapped cells are missing_evidence with identity kept",
             [q["target"]["path"] for q in miss] == ["item/p1_t1/p1_t1_r4/col_description", "item/p1_t1/p1_t1_r4/col_unit", "item/p1_t1/p1_t1_r5/col_description", "item/p1_t1/p1_t1_r5/col_unit"]
             and all(q["references"] == [] and q["value_status"]["interpretation_status"] == "ambiguous" for q in miss))
    if name == B:
        po, cur, tot = rec(ev, "header/po_number"), rec(ev, "header/currency"), rec(ev, "header/total_value")
        r.show(f"headers  : po_number {po['candidate']['raw_value']!r} {po['evidence_status']} {po['references'][0]['as_given']['page_number']}/{po['references'][0]['as_given']['block_orders']}; "
               f"total_value {tot['candidate']['raw_value']!r} -> {tot['candidate']['interpreted_value']} {tot['evidence_status']}; currency {cur['candidate']['raw_value']!r} value={cur['value_status']['interpretation_status']} evidence={cur['evidence_status']}")
        r.ck("po_number raw value and location", po["candidate"]["raw_value"] == "PO-2015-140148" and po["evidence_status"] == "location_verified")
        r.ck("currency: value ambiguous, location valid (separate statuses)", cur["value_status"]["interpretation_status"] == "ambiguous" and cur["evidence_status"] == "location_verified")
        cells = [q for q in ev["records"] if q["target"]["kind"] == "item_cell"]
        r.ck("item cells: 10 cells in rows r1, r2, table identity kept", len(cells) == 10 and {q["target"]["row_id"] for q in cells} == {"p1_t1_r1", "p1_t1_r2"} and all(q["target"]["table_id"] == "p1_t1" for q in cells))
        dups = [q for q in ev["records"] if len(q["references"]) > len(q["reference_ids"])]
        r.show("duplicates: " + ", ".join(f"{q['target']['path']} ({len(q['references'])} entries, {len(q['reference_ids'])} reference id)" for q in dups))
        r.ck("duplicate references are preserved (2 entries) and share one reference id", len(dups) > 0 and all(len(q["references"]) == 2 and len(q["reference_ids"]) == 1 and q["references"][0]["as_given"] == q["references"][1]["as_given"] for q in dups))
    return r


def run_refusal():
    r = Run()
    c = chain("demo_D_safe_refusal")
    ev, und = c["ev"], c["und"]
    r.show(f"input    : demo_D_safe_refusal.pdf (not a trade document the classifier supports)")
    r.show(f"actual   : Understanding {und['type_resolution']['status']} ({und['type_resolution'].get('reason')}; best guess {und['type_resolution']['ml']['predicted_type']} p={und['type_resolution']['ml']['probability']} < threshold 0.26)")
    r.show(f"           Evidence {ev['status']}: {ev['reason']}")
    r.show("expected : unresolved -> Extraction/Interpretation claim no field -> Evidence has no record (safe refusal), but the document itself is still identified by its digest")
    r.ck("Understanding unresolved by the ML classifier", und["type_resolution"]["status"] == "unresolved" and und["type_resolution"]["method"] == "ml_tfidf_logreg")
    r.ck("Evidence not_evidenced, no records, empty index", ev["status"] == "not_evidenced" and ev["records"] == [] and ev["index"] == {})
    r.ck("document still identified (digest recorded)", bool(ev["source_identity"]["source_digest"]["value"]) and ev["source_identity"]["source_file_check"]["status"] == "verified")
    return r


# ------------------------------------------------------------------------------------------------------------ PART 2: tamper (demo B)
def t_one(ref_fn, path, expect_status, expect_fail=None, expect_unavail=None, note=""):
    """scenario factory: damage total_value's reference and check the report for `path`"""
    def run():
        r = Run()
        res, _ = damaged(B, both_total(ref_fn)) if callable(ref_fn) else (None, None)
        q = rec(res, path)
        r.show(f"given    : {note}")
        r.show(f"actual   : {path}  evidence_status={q['evidence_status']}  failed={failed(q)}  unavailable={unavailable(q)}")
        for ch in (expect_fail or []) + (expect_unavail or []):
            r.show(f"           {ch}: {detail(q, ch)}")
        r.show(f"expected : {expect_status}" + (f"; {expect_fail} fails" if expect_fail else "") + (f"; {expect_unavail} unavailable" if expect_unavail else ""))
        r.ck(f"evidence_status == {expect_status}", q["evidence_status"] == expect_status, q["evidence_status"])
        if expect_fail is not None:
            r.ck(f"failed checks == {expect_fail}", failed(q) == expect_fail, str(failed(q)))
        if expect_unavail is not None:
            r.ck(f"unavailable checks == {expect_unavail}", unavailable(q) == expect_unavail, str(unavailable(q)))
        r.ck("other fields unaffected (po_number still location_verified)", rec(res, "header/po_number")["evidence_status"] == "location_verified")
        r.ck("value status untouched by the evidence damage", q["value_status"]["interpretation_status"] == "interpreted")
        return r
    return run


TOT = "header/total_value"


def t_digest_file():
    r = Run()
    c = chain(B)
    import tempfile
    tmp = Path(tempfile.mkdtemp(prefix="ev_demo_"))
    changed = tmp / "demo_B_changed.pdf"
    changed.write_bytes(c["pdf"].read_bytes() + b"\n% a later edit: one extra line changes the SHA-256")
    res = EV.build_evidence(copy.deepcopy(c["interp"]), copy.deepcopy(c["reading"]), copy.deepcopy(c["ext"]), pdf_path=changed)
    chk = res["source_identity"]["source_file_check"]
    r.show(f"given    : the pipeline output of {B}.pdf, but the PDF file offered is a CHANGED copy (extra bytes appended; the real file is untouched)")
    r.show(f"actual   : file check {chk['status']}; file sha256 {chk['computed_sha256'][:16]}... vs recorded {res['source_identity']['source_digest']['value'][:16]}...; "
           f"evidence_source_version still {res['source_identity']['evidence_source_version'][:23]}...")
    with_refs = [q for q in res["records"] if q["references"]]
    r.show(f"           {sum(q['evidence_status'] == 'invalid_reference' for q in with_refs)}/{len(with_refs)} records with references are invalid_reference (EV-02 fails); IC-3 {[x['result'] for x in res['input_consistency'] if x['check'] == 'IC-3']}")
    r.show("expected : digest_mismatch; every reference invalid; the evidence is NEVER migrated to the new file")
    r.ck("file check digest_mismatch", chk["status"] == "digest_mismatch")
    r.ck("all records with references are invalid_reference", len(with_refs) == 24 and all(q["evidence_status"] == "invalid_reference" and failed(q) == ["EV-02"] for q in with_refs))
    r.ck("evidence stays bound to the ORIGINAL digest", res["source_identity"]["evidence_source_version"] == "sha256:" + c["sha"] and all(q["document"]["source_digest"] == c["sha"] for q in res["records"]))
    r.ck("IC-3 fails", any(x["check"] == "IC-3" and x["result"] == "fail" for x in res["input_consistency"]))
    info = RN.write_annotated_pdf(res, c["reading"], changed, tmp / "x.pdf")
    r.ck("no highlight is drawn on the changed file", info["status"] == "refused" and not (tmp / "x.pdf").exists())
    r.ck("the real PDF is unchanged", hashlib.sha256(c["pdf"].read_bytes()).hexdigest() == c["sha"])
    shutil.rmtree(tmp, ignore_errors=True)
    return r


def t_digest_reading():
    r = Run()
    c = chain(B)
    res, _ = damaged(B, lambda rd, e, i: (rd.update(intake_content_sha256="0" * 64), {"pdf_path": c["pdf"]})[1])
    r.show("given    : Reading's recorded digest replaced by 000...0 while the real PDF is offered for re-hashing")
    r.show(f"actual   : file check {res['source_identity']['source_file_check']['status']}; {res['summary']['evidence_status']}")
    r.show("expected : digest_mismatch; every reference invalid")
    r.ck("file check digest_mismatch", res["source_identity"]["source_file_check"]["status"] == "digest_mismatch")
    r.ck("all references invalid", all(q["evidence_status"] == "invalid_reference" for q in res["records"] if q["references"]))
    return r


def t_missing_digest():
    r = Run()
    res, _ = damaged(B, lambda rd, e, i: rd.update(intake_content_sha256=None))
    q = rec(res, TOT)
    r.show("given    : Reading without a content digest")
    r.show(f"actual   : {res['reason']}; total_value {q['evidence_status']} unavailable={unavailable(q)}; evidence_source_version={res['source_identity']['evidence_source_version']}")
    r.show("expected : evidenced but nothing can be location_verified (not bound to an exact source): location_partially_verified")
    r.ck("no record is location_verified", all(x["evidence_status"] != "location_verified" for x in res["records"]))
    r.ck("total_value partially verified, EV-02 unavailable", q["evidence_status"] == "location_partially_verified" and "EV-02" in unavailable(q))
    return r


def t_other_document():
    r = Run()
    a, b = chain("demo_A1_invoice"), chain(B)
    res = EV.build_evidence(copy.deepcopy(a["interp"]), copy.deepcopy(b["reading"]), copy.deepcopy(a["ext"]))
    r.show("given    : the Interpretation/Extraction of demo_A1_invoice.pdf and the Reading of demo_B_purchase_order.pdf")
    r.show(f"actual   : {res['status']}: {res['reason']}   IC-1 {[x['result'] for x in res['input_consistency']]}")
    r.show("expected : rejected_inputs, no records")
    r.ck("rejected_inputs with no records", res["status"] == "rejected_inputs" and res["records"] == [])
    return r


def t_interp_altered_ref():
    r = Run()
    def f(rd, ext, interp):
        hdr_ref(interp["header_fields"]["total_value"])["quote"] = hdr_ref(interp["header_fields"]["total_value"])["quote"] + " "
    res, _ = damaged(B, f)
    q = rec(res, TOT)
    r.show("given    : Interpretation's copy of the total_value reference altered (a trailing space in the quote); Extraction's copy untouched")
    r.show(f"actual   : evidence_status={q['evidence_status']} failed={failed(q)}: {detail(q, 'EV-15')}")
    r.show("expected : invalid_reference, EV-15 (the reference was not preserved)")
    r.ck("invalid_reference by EV-15", q["evidence_status"] == "invalid_reference" and failed(q) == ["EV-15"])
    return r


def t_interp_altered_raw():
    r = Run()
    res, _ = damaged(B, lambda rd, e, i: i["header_fields"]["total_value"].update(raw_value="£999.99"))
    q = rec(res, TOT)
    r.show("given    : Interpretation's raw_value of total_value changed to '£999.99' (Extraction still holds '£720.60')")
    r.show(f"actual   : evidence_status={q['evidence_status']} failed={failed(q)}: {detail(q, 'EV-14')}")
    r.show("expected : invalid_reference, EV-14 (candidate differs from Extraction's)")
    r.ck("invalid_reference by EV-14 (and EV-13: quote no longer contains the raw value)", q["evidence_status"] == "invalid_reference" and "EV-14" in failed(q))
    return r


def t_row_identity():
    r = Run()
    def f(rd, ext, interp):
        interp["items"][0]["rows"][0]["row_id"] = "p1_t1_r99"
    res, _ = damaged(B, f)
    q = rec(res, "item/p1_t1/p1_t1_r99/col_quantity")
    r.show("given    : Interpretation's first item row renamed p1_t1_r99 (Extraction has no such row)")
    r.show(f"actual   : {q['target']['path']} evidence_status={q['evidence_status']} failed={failed(q)}: {detail(q, 'EV-16')}")
    r.show("expected : invalid_reference, EV-16 (row identity not preserved); the other rows are untouched")
    r.ck("invalid_reference with EV-16", q["evidence_status"] == "invalid_reference" and "EV-16" in failed(q))
    r.ck("row r2 untouched", all(x["evidence_status"] == "location_verified" for x in res["records"] if x["target"].get("row_id") == "p1_t1_r2"))
    return r


def t_cell_page():
    r = Run()
    def f(rd, ext, interp):
        for stage in (ext, interp):
            stage["items"][0]["rows"][0]["page_number"] = 2
    res, _ = damaged(B, f)
    q = rec(res, "item/p1_t1/p1_t1_r1/col_quantity")
    r.show("given    : the first row's page_number changed to 2 in both stages (its cells' references are on page 1)")
    r.show(f"actual   : evidence_status={q['evidence_status']} failed={failed(q)}: {detail(q, 'EV-16')}")
    r.show("expected : invalid_reference, EV-16 (the cell's reference page differs from its row's page)")
    r.ck("invalid_reference with EV-16", q["evidence_status"] == "invalid_reference" and "EV-16" in failed(q))
    return r


def t_missing_evidence():
    r = Run()
    def f(rd, ext, interp):
        for stage in (ext, interp):
            stage["header_fields"]["carrier"]["evidence"] = None
    res, _ = damaged(B, f)
    q = rec(res, "header/carrier")
    r.show("given    : the 'carrier' reference removed in both stages (the value 'United Package' stays extracted)")
    r.show(f"actual   : evidence_status={q['evidence_status']} precision={q['location_precision']} references={q['references']}")
    r.show("expected : missing_evidence; nothing is invented (no box, no quote); the field identity is kept")
    r.ck("missing_evidence", q["evidence_status"] == "missing_evidence" and q["location_precision"] == "none" and q["references"] == [])
    r.ck("no box or quote anywhere in the record", '"bbox"' not in json.dumps(q) and '"quote"' not in json.dumps(q))
    r.ck("value status unchanged (passed_through, raw kept)", q["candidate"]["raw_value"] == "United Package" and q["value_status"]["interpretation_status"] == "passed_through")
    return r


def t_ambiguous_valid_location():
    r = Run()
    q = rec(chain(B)["ev"], "header/currency")
    r.show("given    : the real 'currency' field of demo B: a bare '£' (rule Q4: no ISO code from a symbol), its block is cited")
    r.show(f"actual   : value_status={q['value_status']} evidence_status={q['evidence_status']} interpreted_value={q['candidate']['interpreted_value']}")
    r.show("expected : value stays ambiguous (no code invented) AND the location is verified: the two statuses are independent")
    r.ck("value ambiguous, evidence location_verified, no interpreted value", q["value_status"]["interpretation_status"] == "ambiguous" and q["evidence_status"] == "location_verified" and q["candidate"]["interpreted_value"] is None)
    return r


def t_scanned():
    r = Run()
    res, _ = damaged(B, lambda rd, e, i: rd["pages"][0].update(status="likely_scanned"))
    q = rec(res, TOT)
    r.show("given    : the Reading copy marks page 1 as 'likely_scanned' (simulates an OCR/scanned page; no OCR is implemented here)")
    r.show(f"actual   : total_value {q['evidence_status']} unavailable={unavailable(q)}: {detail(q, 'EV-05')}")
    r.show("expected : location_partially_verified (EV-05 unavailable, OI-14), nothing fails")
    r.ck("partially verified, EV-05 unavailable, no failure", q["evidence_status"] == "location_partially_verified" and unavailable(q) == ["EV-05"] and failed(q) == [])
    return r


def t_rotated():
    r = Run()
    res, rd = damaged(B, lambda rd, e, i: rd["pages"][0].update(rotation=90))
    q = rec(res, TOT)
    info = RN.write_annotated_pdf(res, rd, chain(B)["pdf"], OUT / "T-rotated_simulated_annotated.pdf")
    r.show("given    : the Reading copy marks page 1 as rotated by 90 degrees (simulation; the real page is not rotated)")
    r.show(f"actual   : total_value {q['evidence_status']} unavailable={unavailable(q)}: {detail(q, 'EV-11')}")
    r.show(f"           annotated copy: {info['boxes_drawn']} boxes drawn; skipped: {info['skipped']}")
    r.show("expected : location_partially_verified (EV-11, OI-25); NO overlay on the rotated page; the limitation is reported")
    r.ck("partially verified by EV-11, no failure", q["evidence_status"] == "location_partially_verified" and "EV-11" in unavailable(q) and failed(q) == [])
    r.ck("nothing drawn on the rotated page, reason reported", info["boxes_drawn"] == 0 and any("OI-25" in s for s in info["skipped"]))
    return r


def t_real_rotated():
    r = Run()
    c = chain(B)
    rot = OUT / "T-27_demo_B_rotated90.pdf"
    with pymupdf.open(c["pdf"]) as doc:                                   # a COPY of demo B whose page is marked rotated by 90 degrees (the original is untouched)
        doc[0].set_rotation(90)
        doc.save(str(rot))
    cfg, xr, ir, er = _CACHE["_cfg"]
    rd = reading_stage.read_document(reading_stage.local_pdf_record(rot))
    und = pipeline.understand(rd, cfg)
    ext = extraction_stage.extract(rd, und, xr)
    interp = I.interpret(copy.deepcopy(ext), ir)
    ev = EV.build_evidence(interp, rd, ext, pdf_path=rot, rules=er)
    info = RN.write_annotated_pdf(ev, rd, rot, OUT / "T-27_demo_B_rotated90_annotated.pdf")
    with_refs = [q for q in ev["records"] if q["references"]]
    r.show(f"given    : a REAL rotated copy of demo B ({rot}); the full chain runs on it")
    r.show(f"actual   : Reading rotation {rd['pages'][0]['rotation']}; type {und['type_resolution'].get('detected_type')}; Evidence {ev['status']}: {ev['summary']['evidence_status']}; unavailable checks {ev['summary']['unavailable_checks']}")
    r.show(f"           annotated copy: {info['boxes_drawn']} boxes drawn; {info['skipped']}")
    r.show("expected : every reference location_partially_verified (EV-11 unavailable, OI-25), none invalid, NO overlay on the rotated page, the limitation reported")
    r.ck("Reading reports rotation 90", rd["pages"][0]["rotation"] == 90)
    r.ck("every record with references is location_partially_verified", len(with_refs) > 0 and all(q["evidence_status"] == "location_partially_verified" and "EV-11" in unavailable(q) for q in with_refs))
    r.ck("no check fails (the limitation is 'cannot show', not 'wrong')", ev["summary"]["failed_checks"] == {})
    r.ck("nothing is drawn on the rotated page and OI-25 is reported", info["boxes_drawn"] == 0 and any("OI-25" in x for x in info["skipped"]))
    r.ck("the original demo PDF is unchanged", hashlib.sha256(c["pdf"].read_bytes()).hexdigest() == c["sha"])
    return r


def t_multi_block():
    r = Run()
    def mut(ref_, rd):
        blocks = rd["pages"][0]["blocks"]
        b1 = next(b for b in blocks if b["order"] == ref_["block_orders"][0])
        b2 = next(b for b in blocks if b["order"] == ref_["block_orders"][0] - 1)
        ref_.update(block_orders=[b2["order"], b1["order"]], block_no=None, bbox=[min(b1["bbox"][0], b2["bbox"][0]), min(b1["bbox"][1], b2["bbox"][1]), max(b1["bbox"][2], b2["bbox"][2]), max(b1["bbox"][3], b2["bbox"][3])])
    res, _ = damaged(B, both_total(mut))
    q = rec(res, TOT)
    r.show("given    : total_value's reference cites TWO neighbouring blocks with the union box")
    r.show(f"actual   : {q['evidence_status']} failed={failed(q)} unavailable={unavailable(q)}: {detail(q, 'EV-12')}")
    r.show("expected : location_partially_verified (EV-12): only the union can be verified, not which block holds the value")
    r.ck("partially verified, EV-12 unavailable, nothing failed", q["evidence_status"] == "location_partially_verified" and unavailable(q) == ["EV-12"] and failed(q) == [])
    return r


def t_ids():
    r = Run()
    c = chain(B)
    again = EV.build_evidence(copy.deepcopy(c["interp"]), copy.deepcopy(c["reading"]), copy.deepcopy(c["ext"]), pdf_path=c["pdf"])
    ev = c["ev"]
    other, _ = damaged(B, lambda rd, e, i: rd.update(intake_content_sha256="ab" * 32))
    same = json.dumps(ev, sort_keys=True) == json.dumps(again, sort_keys=True)
    r.show(f"actual   : second run identical: {same}; ids in this result {len(ev['index'])}; example {rec(ev, TOT)['evidence_id']}")
    r.show(f"           same document with another recorded digest shares {len(set(ev['index']) & set(other['index']))} ids")
    r.show("expected : identical JSON for identical input (no timestamps); a different source digest gives entirely different ids")
    r.ck("deterministic: two runs byte-identical", same)
    r.ck("different source digest -> no id in common", not set(ev["index"]) & set(other["index"]) and len(other["index"]) == len(ev["index"]))
    r.ck("ids unique within the document", len({x["evidence_id"] for x in ev["records"]}) == len(ev["records"]))
    r.ck("no timestamp in the evidence output", "processed_at" not in json.dumps(ev))
    return r


def t_resolve():
    r = Run()
    c = chain(B)
    ev = c["ev"]
    eid = rec(ev, TOT)["evidence_id"]
    ok = EV.resolve(ev, eid, expected_source_digest=c["sha"], expected_document_id=c["reading"]["document_id"])
    newer = EV.resolve(ev, eid, expected_source_digest="f" * 64)
    missing = EV.resolve(ev, "ev_0000000000000000")
    r.show(f"actual   : resolve({eid}) with the right digest -> {ok['status']} ({ok['index']['target_path']}, pages {ok['index']['pages']}, {ok['index']['evidence_status']})")
    r.show(f"           with another (newer) digest -> {newer['status']}: {newer.get('reason')}   unknown id -> {missing['status']}")
    r.show("expected : resolved / version_mismatch (no record returned, never switched) / not_found")
    r.ck("right digest resolves to document, version, field and location", ok["status"] == "resolved" and ok["index"]["source_digest"] == c["sha"] and ok["index"]["target_path"] == TOT)
    r.ck("another digest -> version_mismatch and no record", newer["status"] == "version_mismatch" and "record" not in newer)
    r.ck("unknown id -> not_found", missing["status"] == "not_found")
    return r


def t_two_sides():
    r = Run()
    a, b = chain("demo_A1_invoice")["ev"], chain(B)["ev"]
    ia, ib = rec(a, "header/total_value")["evidence_id"], rec(b, "header/total_value")["evidence_id"]
    ra, rb = EV.resolve(a, ia), EV.resolve(b, ib)
    r.show(f"actual   : side 1 {ia} -> {ra['index']['document_id']} {ra['index']['source_digest'][:12]}... {ra['index']['target_path']}")
    r.show(f"           side 2 {ib} -> {rb['index']['document_id']} {rb['index']['source_digest'][:12]}... {rb['index']['target_path']}")
    r.show("expected : two independent ids, each resolving to its own document, exact version, field and location; NO comparison, NO finding, NO match is produced")
    r.ck("ids differ and each resolves", ia != ib and ra["status"] == rb["status"] == "resolved")
    r.ck("different documents and digests", ra["index"]["document_id"] != rb["index"]["document_id"] and ra["index"]["source_digest"] != rb["index"]["source_digest"])
    def keys(o, acc):
        if isinstance(o, dict):
            for k, v in o.items():
                acc.add(k)
                keys(v, acc)
        elif isinstance(o, list):
            for v in o:
                keys(v, acc)
        return acc
    forbidden = {"finding", "findings", "match", "matches", "matched", "discrepancy", "comparison", "approved", "human_reviewed_value"}
    r.ck("no comparison, finding, match or approval key exists in either result", not (keys({"r": a["records"], "i": a["index"]}, set()) | keys({"r": b["records"], "i": b["index"]}, set())) & forbidden)
    return r


# ------------------------------------------------------------------------------------------------------------ PART 3: visual
def v_invalid_not_drawn():
    r = Run()
    c = chain(B)
    res, rd = damaged(B, both_total(lambda ref_, _rd: ref_.update(bbox=[ref_["bbox"][0] - 30, ref_["bbox"][1] - 40, ref_["bbox"][2] - 30, ref_["bbox"][3] - 40])))
    q = rec(res, TOT)
    info = RN.write_annotated_pdf(res, rd, c["pdf"], OUT / "V-invalid_box_not_drawn_annotated.pdf")
    good = RN.write_annotated_pdf(c["ev"], c["reading"], c["pdf"], OUT / "V-all_valid_annotated.pdf")
    labels = [b["label"] for b in RN.evidence_boxes(res)]
    r.show(f"given    : total_value's box moved 30 pt left and 40 pt up in both stages (inside the page, but not the block's box)  -> {OUT / 'V-invalid_box_not_drawn_annotated.pdf'}")
    r.show(f"actual   : total_value {q['evidence_status']} failed={failed(q)}; boxes drawn {info['boxes_drawn']} (the valid document draws {good['boxes_drawn']}); labels mention total_value: {any('total_value' in l for l in labels)}")
    r.show("expected : the invalid reference is NOT highlighted; every other valid field still is")
    r.ck("total_value invalid by EV-08", q["evidence_status"] == "invalid_reference" and failed(q) == ["EV-08"])
    r.ck("no box labelled total_value", not any("total_value" in l for l in labels))
    r.ck("fewer boxes than the valid document, but not zero", 0 < info["boxes_drawn"] < good["boxes_drawn"])
    return r


def v_ambiguous_dashed():
    r = Run()
    c = chain(B)
    boxes = RN.evidence_boxes(c["ev"])
    cur = [b for b in boxes if "currency" in b["label"]]
    with pymupdf.open(OUT / "V-all_valid_annotated.pdf") if (OUT / "V-all_valid_annotated.pdf").exists() else pymupdf.open(c["pdf"]) as doc:
        n_draw = len(doc[0].get_drawings())
    r.show(f"actual   : the box holding the ambiguous currency is labelled {cur[0]['label']!r} (solid because total_value in the same block is confirmed); boxes on the page: {len(boxes)}; vector drawings on page 1 of the annotated copy: {n_draw}")
    r.show("expected : an ambiguous value is marked '?' in its label; a box is dashed only when EVERY value in it is not confirmed")
    r.ck("ambiguous currency labelled with '?'", bool(cur) and "currency?" in cur[0]["label"])
    solo = [b for b in boxes if b["dashed"]]
    r.ck("dashed boxes exist only for blocks whose values are all unconfirmed", all(all(l.endswith("?") for l in b["label"].split(", ")) for b in solo))
    return r


def v_original_untouched():
    r = Run()
    shas = {n: hashlib.sha256((DEMO_DIR / f"{n}.pdf").read_bytes()).hexdigest() for n in list(E2E) + ["demo_D_safe_refusal"]}
    exp = json.loads((DEMO_DIR / "demo_expected.json").read_text(encoding="utf-8"))
    r.show("actual   : SHA-256 of every demo PDF now vs the digest stored in demo_expected.json")
    r.show("expected : identical (annotated output is always a new file)")
    r.ck("all demo PDFs byte-identical to their recorded digests", all(exp[f"{n}.pdf"]["sha256"] == s for n, s in shas.items()), str({n: s[:10] for n, s in shas.items()}))
    return r


def v_rotated_reported():
    return t_rotated()


SCENARIOS = [
    # id, part, feature, builder
    *[(f"E-{k}", "e2e", E2E[n][4], (lambda n=n: run_e2e(n))) for k, n in zip(("A1", "A2", "B", "C1", "C2"), E2E)],
    ("E-D", "e2e", "safe ML refusal: unresolved type gives no evidence records", run_refusal),
    ("T-01", "tamper", "wrong version named by a reference", t_one(lambda ref_, rd: ref_.update(document_version="2"), TOT, "invalid_reference", ["EV-03"], None, "total_value's reference names document_version '2' (both stages)")),
    ("T-02", "tamper", "source digest mismatch: a changed PDF file is offered", t_digest_file),
    ("T-03", "tamper", "wrong digest recorded in Reading (checked against the real file)", t_digest_reading),
    ("T-04", "tamper", "missing page", t_one(lambda ref_, rd: ref_.update(page_number=9), TOT, "invalid_reference", ["EV-04"], None, "total_value's reference cites page 9 (the document has 1 page)")),
    ("T-05", "tamper", "missing block", t_one(lambda ref_, rd: ref_.update(block_orders=[999]), TOT, "invalid_reference", ["EV-06"], None, "total_value's reference cites block 999 (page 1 has far fewer)")),
    ("T-06", "tamper", "invalid coordinates: box outside the page", t_one(lambda ref_, rd: ref_.update(bbox=[10, 10, 9999, 20]), TOT, "invalid_reference", ["EV-07", "EV-08"], None, "total_value's box is [10, 10, 9999, 20] (the page is 595 pt wide)")),
    ("T-07", "tamper", "box moved inside the page (not the block's box)", t_one(lambda ref_, rd: ref_.update(bbox=[ref_["bbox"][0] - 30, ref_["bbox"][1] - 40, ref_["bbox"][2] - 30, ref_["bbox"][3] - 40]), TOT, "invalid_reference", ["EV-08"], None, "total_value's box shifted 30 pt left and 40 pt up (still inside the page)")),
    ("T-08", "tamper", "quote mismatch: quote not found in the block", t_one(lambda ref_, rd: ref_.update(quote="£999.99"), TOT, "invalid_reference", ["EV-09", "EV-13"], None, "total_value's quote changed to '£999.99'")),
    ("T-09", "tamper", "reference to another document", t_one(lambda ref_, rd: ref_.update(document_id="doc_000000000000"), TOT, "invalid_reference", ["EV-01"], None, "total_value's reference names doc_000000000000")),
    ("T-10", "tamper", "no fake precision: a 'word'-level claim cannot be verified", t_one(lambda ref_, rd: ref_.update(location_precision="word"), TOT, "location_partially_verified", [], ["EV-10"], "total_value's reference claims location_precision 'word' (Reading has block boxes only)")),
    ("T-11", "tamper", "optional quote missing", t_one(lambda ref_, rd: ref_.pop("quote"), TOT, "location_partially_verified", [], ["EV-09"], "total_value's quote removed (the quote is optional in the contract)")),
    ("T-12", "tamper", "optional box missing: explicit location unavailable", t_one(lambda ref_, rd: ref_.update(bbox=None), TOT, "location_partially_verified", [], ["EV-07", "EV-08"], "total_value's box removed (location unavailable)")),
    ("T-13", "tamper", "missing evidence on an extracted value", t_missing_evidence),
    ("T-14", "tamper", "ambiguous value with a valid location stays ambiguous", t_ambiguous_valid_location),
    ("T-15", "tamper", "Interpretation altered a reference (not preserved)", t_interp_altered_ref),
    ("T-16", "tamper", "Interpretation altered the raw value", t_interp_altered_raw),
    ("T-17", "tamper", "row identity not preserved (unknown row id)", t_row_identity),
    ("T-18", "tamper", "cell reference page differs from its row's page", t_cell_page),
    ("T-19", "tamper", "scanned / OCR page limitation (simulated)", t_scanned),
    ("T-20", "tamper", "rotated page limitation (simulated)", t_rotated),
    ("T-21", "tamper", "reference spanning several blocks", t_multi_block),
    ("T-22", "tamper", "Reading without a digest: nothing can be location_verified", t_missing_digest),
    ("T-23", "tamper", "inputs of two different documents are rejected", t_other_document),
    ("T-24", "tamper", "deterministic evidence ids bound to the content digest", t_ids),
    ("T-25", "tamper", "comparison-ready lookup: evidence id -> document, version, field, location; never switches version", t_resolve),
    ("T-26", "tamper", "two sides referenced independently, no comparison made", t_two_sides),
    ("T-27", "tamper", "REAL rotated page (a rotated copy of demo B): partially verified, no overlay", t_real_rotated),
    ("V-1", "visual", "invalid reference is not highlighted", v_invalid_not_drawn),
    ("V-2", "visual", "ambiguous value is marked, not presented as confirmed", v_ambiguous_dashed),
    ("V-3", "visual", "rotated page: no overlay, limitation reported", v_rotated_reported),
    ("V-4", "visual", "original PDFs are byte-identical after every annotation", v_original_untouched),
]


def execute(sc):
    sid, part, feature, fn = sc
    try:
        run = fn()
        error = None
    except Exception as exc:                                                       # a crash is a FAIL with its message, never a silent pass
        run, error = Run(), f"{type(exc).__name__}: {exc}"
        run.ck("scenario ran without an exception", False, error)
    ok = all(c[1] for c in run.checks)
    return {"id": sid, "part": part, "feature": feature, "passed": ok, "checks": [{"name": n, "ok": o, "detail": d} for n, o, d in run.checks], "lines": run.lines, "error": error}


def print_result(res):
    n_ok = sum(c["ok"] for c in res["checks"])
    print(f"\n[{'PASS' if res['passed'] else 'FAIL'}] {res['id']}  {res['feature']}   (checks {n_ok}/{len(res['checks'])})")
    for ln in res["lines"]:
        print("   " + ln)
    for c in res["checks"]:
        if not c["ok"]:
            print(f"   FAILED: {c['name']}  {c['detail']}")


def main():
    ap = argparse.ArgumentParser(description="Stage 06 Evidence demo runner (real checks).")
    ap.add_argument("--part", choices=("all", "e2e", "tamper", "visual"), default="all")
    ap.add_argument("--only", help="run one scenario id, e.g. T-04")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--out", help="output folder (default evaluation/results/evidence_demo)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    global OUT
    if args.out:
        OUT = Path(args.out)
    if args.list:
        for sid, part, feature, _ in SCENARIOS:
            print(f"{sid:<6}{part:<8}{feature}")
        return
    sel = [s for s in SCENARIOS if (s[0] == args.only if args.only else (args.part == "all" or s[1] == args.part))]
    if not sel:
        print(f"no scenario matches {args.only or args.part}", file=sys.stderr)
        sys.exit(2)
    OUT.mkdir(parents=True, exist_ok=True)
    try:
        chain(B)                                  # loads the active ML model; a missing model is an error here, never a fallback
    except RuntimeError as err:
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)
    results = []
    for sc in sel:
        res = execute(sc)
        results.append(res)
        print_result(res)
    passed = sum(r["passed"] for r in results)
    checks = sum(len(r["checks"]) for r in results)
    ok_checks = sum(c["ok"] for r in results for c in r["checks"])
    print(f"\nRESULT: {passed}/{len(results)} scenarios PASS ({ok_checks}/{checks} checks)   model {MODEL}, threshold 0.26   -- synthetic data, not an accuracy measurement, not manual acceptance")
    print(f"output folder: {OUT}")
    if not args.only and args.part == "all":
        report = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "scenarios": results, "passed": passed, "total": len(results), "checks_passed": ok_checks, "checks_total": checks}
        (OUT / "evidence_demo_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        md = ["# Stage 06 Evidence demo report", "", f"Generated {report['generated_at']} (this report only; the evidence output itself has no timestamps). Synthetic data; not an accuracy measurement; not manual acceptance.", "",
              f"**{passed}/{len(results)} scenarios PASS ({ok_checks}/{checks} checks)**", "", "| id | part | feature | result | checks |", "|---|---|---|---|---|"]
        md += [f"| {r['id']} | {r['part']} | {r['feature']} | {'PASS' if r['passed'] else 'FAIL'} | {sum(c['ok'] for c in r['checks'])}/{len(r['checks'])} |" for r in results]
        (OUT / "evidence_demo_report.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    sys.exit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()

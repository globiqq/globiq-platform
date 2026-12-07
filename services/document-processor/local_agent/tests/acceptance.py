"""Phase 07 acceptance scenarios: REAL execution of the Local Document Agent (real seven-stage chain per document in a subprocess, real Stage 08 engine, real Stage 09 advisory adapter).

No scenario loads a pre-generated Stage 08 output: every PDF is processed by the existing NLP stages inside the run. A scenario records its inputs (labels and SHA-256), the expected behaviour
(written before the run), the actual output and every assertion with its pass/fail state. `run_all()` returns the whole matrix; `write_evidence()` stores it (no absolute paths, no clock).
"""
import json
import shutil
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from local_agent import orchestrator as ORC  # noqa: E402
from local_agent import samples as SAMPLES  # noqa: E402
from local_agent import settings  # noqa: E402
from local_agent.store import RunStore, StoreError  # noqa: E402

FIXTURES = settings.FIXTURES_DIR


class Scenario:
    def __init__(self, sid, title, requirement, expected):
        self.sid, self.title, self.requirement, self.expected = sid, title, requirement, expected
        self.inputs, self.actual, self.assertions, self.evidence, self.limitations = [], {}, [], [], []

    def check(self, name, condition, detail=""):
        self.assertions.append({"assertion": name, "passed": bool(condition), "detail": str(detail)[:300]})
        return bool(condition)

    def record_run(self, state, run_dir, label):
        for role in ("first", "second"):
            d = state["documents"][role]
            self.inputs.append({"label": label, "role": role, "document": d["display_name"], "sha256": d["sha256"]})

    @property
    def passed(self):
        return bool(self.assertions) and all(a["passed"] for a in self.assertions)

    def as_dict(self):
        return {"id": self.sid, "title": self.title, "requirement": self.requirement, "expected": self.expected, "inputs": self.inputs, "actual": self.actual,
                "assertions": self.assertions, "passed": self.passed, "evidence": self.evidence, "limitations": self.limitations}


class Harness:
    """A private workspace + orchestrator per harness; every helper returns the final run state."""

    def __init__(self, base=None, **orch_kwargs):
        self.base = Path(base or tempfile.mkdtemp(prefix="la_acc_", dir=tempfile.gettempdir()))
        self.store = RunStore(self.base / "ws")
        self.orch = ORC.Orchestrator(self.store, **orch_kwargs)

    def sample_run(self, first, second, pair=None, declare=True, strict=False):
        req = {"sources": {"first": {"kind": "sample", "id": first}, "second": {"kind": "sample", "id": second}}, "pair_id": pair,
               "relationship": "declared_synthetic" if declare else "unresolved", "synthetic_attestation": True if declare else None, "strict_units": strict}
        run_id = self.orch.create_run(req)
        state = self.orch.execute(run_id)
        return run_id, state, self.store.run_dir(run_id)

    def mixed_run(self, first, second, declare=True, pair=None):
        """first/second: ("sample", id) or ("bytes", data, name)."""
        sources = {}
        for role, spec in (("first", first), ("second", second)):
            if spec[0] == "sample":
                sources[role] = {"kind": "sample", "id": spec[1]}
            else:
                sources[role] = {"kind": "upload", "id": self.store.stage_upload(spec[1], spec[2])["upload_id"]}
        req = {"sources": sources, "pair_id": pair, "relationship": "declared_synthetic" if declare else "unresolved", "synthetic_attestation": True if declare else None}
        run_id = self.orch.create_run(req)
        state = self.orch.execute(run_id)
        return run_id, state, self.store.run_dir(run_id)

    def close(self):
        shutil.rmtree(self.base, ignore_errors=True)


def findings_of(run_dir):
    c = RunStore.read_json(Path(run_dir) / "comparison.json")
    return (c or {}).get("findings") or [], c


def by_rule(findings):
    return {f["finding_id"]: f for f in findings}


def finish(sc, state, run_dir, h):
    cmp_state = state["comparison"]
    sc.actual.update(run_state=state["state"], outcome=state["outcome"]["code"], comparison_state=cmp_state["state"], result_category=cmp_state["result_category"], refusal_codes=cmp_state["refusal_codes"],
                     advisory=state["advisory"]["state"], documents={r: {"processing_outcome": (state["documents"][r]["output"] or {}).get("processing_outcome"), "document_type": (state["documents"][r]["output"] or {}).get("document_type"),
                                                                       "stages": {s["stage"]: s["native_status"] for s in state["documents"][r]["processing"]["stages"]}} for r in ("first", "second")},
                     report_content_digest=state["report"]["content_digest"])
    ev = Path(sc.evidence_dir) if getattr(sc, "evidence_dir", None) else None
    return ev


# ============================================================================================================================ scenarios
def s01_matching(h):
    sc = Scenario("S01", "Two compatible documents with matching values", "required scenario 1", "Invoice + Packing Slip (same transaction, same quantities): category matched_within_checked_scope; no MISMATCH finding.")
    run_id, st, rd = h.sample_run("inv_base", "ps_base", "invoice_packing_slip")
    sc.record_run(st, rd, "IP01")
    f, c = findings_of(rd)
    sc.check("both documents processed by all seven stages", all((st["documents"][r]["output"] or {}).get("processing_outcome") == "processed" for r in ("first", "second")))
    sc.check("comparison compared", st["comparison"]["state"] == "compared", st["comparison"]["state"])
    sc.check("category is matched_within_checked_scope", st["comparison"]["result_category"] == "matched_within_checked_scope", st["comparison"]["result_category"])
    sc.check("no finding is a MISMATCH", not [x for x in f if x["outcome"] == "MISMATCH"])
    sc.check("the quantity finding IP-12:BK-R201 is MATCH", by_rule(f).get("IP-12:BK-R201", {}).get("outcome") == "MATCH")
    sc.check("relationship is an assumption, never verified", c["relationship"]["independently_verified"] is False and c["relationship"]["mode"] == "synthetic_fixture_assumed")
    sc.check("advisory built and non-authoritative", st["advisory"]["state"] == "built")
    finish(sc, st, rd, h)
    return sc, rd


def s02_golden(h):
    sc = Scenario("S02", "Golden path: Invoice quantity 10 versus Packing Slip quantity 9 (IP03)", "required scenario 2 / golden path",
                  "Real processing of both PDFs, Stage 08 outcome potential_mismatch with IP-12:BK-R201 = MISMATCH (invoice 10, packing slip 9, SKU BK-R201); never forced to MATCH.")
    run_id, st, rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
    sc.record_run(st, rd, "IP03_invoice_packing_quantity_discrepancy")
    f, c = findings_of(rd)
    q = by_rule(f).get("IP-12:BK-R201")
    manifest = json.loads((FIXTURES / "manifests" / "IP03_invoice_packing_quantity_discrepancy.json").read_text(encoding="utf-8-sig"))
    digests = {d["role"]: d["sha256"] for d in manifest["documents"]}
    sc.check("document digests equal the manifest digests", all(st["documents"][r]["sha256"] == digests[r] for r in ("first", "second")))
    sc.check("seven stages ran for both documents", all([s["ran"] for s in st["documents"][r]["processing"]["stages"]] == [True] * 7 for r in ("first", "second")))
    sc.check("Output processed for both", all(st["documents"][r]["output"]["processing_outcome"] == "processed" for r in ("first", "second")))
    sc.check("document types are invoice and packing_slip", (st["documents"]["first"]["output"]["document_type"], st["documents"]["second"]["output"]["document_type"]) == ("invoice", "packing_slip"))
    sc.check("comparison outcome is potential_mismatch", st["comparison"]["result_category"] == "potential_mismatch", st["comparison"]["result_category"])
    sc.check("IP-12:BK-R201 exists and is MISMATCH", q is not None and q["outcome"] == "MISMATCH", (q or {}).get("outcome"))
    if q:
        a, b = q["sides"]["A"], q["sides"]["B"]
        sc.check("invoice raw 10 / packing slip raw 9", (a["raw_value"], b["raw_value"]) == ("10", "9"), (a["raw_value"], b["raw_value"]))
        sc.check("normalized 10 versus 9", (q["normalized"]["A"], q["normalized"]["B"]) == ("10", "9"))
        sc.check("SKU is BK-R201", q["item_key"] == "BK-R201")
        sc.check("both sides carry evidence ids with a verified location", all(s["evidence_id"] and s["evidence_status"] == "location_verified" and s["location"]["page_number"] == 1 for s in (a, b)))
        sc.check("reason code QUANTITY_DIFFERS", "QUANTITY_DIFFERS" in q["reason_codes"])
    sc.check("the second finding HL-K330 is a MATCH (genuine result for the other item)", by_rule(f).get("IP-12:HL-K330", {}).get("outcome") == "MATCH")
    adv = RunStore.read_json(Path(rd) / "advisory.json")
    sc.check("advisory built from the real comparison", adv is not None and adv["advisory_contract"]["version"] == "stage09-advisory/1")
    if adv:
        sc.check("advisory is non-authoritative and binds no Backend version", adv["authority"]["granted_authority"] == "NONE" and all(d["backend_binding"]["document_version_id"] is None for d in adv["documents"]))
    sc.check("report.json and report.md exist", (Path(rd) / "report.json").is_file() and (Path(rd) / "report.md").is_file())
    sc.check("the source PDF and the Stage 06 evidence report are available per document", all(st["files"][k] for k in ("first.source.pdf", "second.source.pdf", "first.evidence_report.html", "second.evidence_report.html")))
    finish(sc, st, rd, h)
    return sc, rd


def s03_partial(h):
    sc = Scenario("S03", "Partial shipment (IP04)", "required scenario 3", "Invoice 10 versus packing slip with ordered/shipped/backordered: REQUIRES_REVIEW (never MATCH, never silently MISMATCH).")
    run_id, st, rd = h.sample_run("inv_base", "ps_partial", "invoice_packing_slip")
    sc.record_run(st, rd, "IP04")
    f, c = findings_of(rd)
    q = by_rule(f).get("IP-12:BK-R201")
    sc.check("compared", st["comparison"]["state"] == "compared")
    sc.check("category potential_mismatch", st["comparison"]["result_category"] == "potential_mismatch", st["comparison"]["result_category"])
    sc.check("IP-12:BK-R201 is REQUIRES_REVIEW", q is not None and q["outcome"] == "REQUIRES_REVIEW", (q or {}).get("outcome"))
    sc.check("human review is flagged as needed by the engine", c["overall_assessment"]["human_review_needed"] is True)
    finish(sc, st, rd, h)
    return sc, rd


def s04_missing_ambiguous(h):
    sc = Scenario("S04", "Missing and ambiguous fields (IP06 and G09)", "required scenario 4", "Missing link references -> MISSING_VALUE and insufficient_data; ambiguous dates stay AMBIGUOUS (no value invented).")
    run_id, st, rd = h.sample_run("inv_base", "ps_no_link_refs", "invoice_packing_slip")
    sc.record_run(st, rd, "IP06")
    f, c = findings_of(rd)
    sc.check("IP-01 and IP-02 are MISSING_VALUE", by_rule(f).get("IP-01", {}).get("outcome") == "MISSING_VALUE" and by_rule(f).get("IP-02", {}).get("outcome") == "MISSING_VALUE")
    sc.check("category insufficient_data", st["comparison"]["result_category"] == "insufficient_data", st["comparison"]["result_category"])
    miss = by_rule(f).get("IP-01", {})
    sc.check("a missing side is absent, not zero or empty text", miss and miss["sides"]["B"]["present"] is False and miss["sides"]["B"]["raw_value"] is None)
    run2, st2, rd2 = h.sample_run("grn_ambiguous_dates", "po_base", "grn_po")
    sc.inputs.append({"label": "G09", "role": "first", "document": "grn_ambiguous_dates.pdf", "sha256": st2["documents"]["first"]["sha256"]})
    sc.inputs.append({"label": "G09", "role": "second", "document": "po_base.pdf", "sha256": st2["documents"]["second"]["sha256"]})
    f2, _ = findings_of(rd2)
    sc.check("G09: the ambiguous dates stay AMBIGUOUS", by_rule(f2).get("GP-04", {}).get("outcome") == "AMBIGUOUS" and by_rule(f2).get("GP-05", {}).get("outcome") == "AMBIGUOUS")
    finish(sc, st, rd, h)
    sc.actual["second_run_category"] = st2["comparison"]["result_category"]
    return sc, rd


def s05_unsupported(h):
    sc = Scenario("S05", "Unsupported document pair (credit note + purchase order; purchase order + invoice)", "required scenario 5", "The engine refuses: PAIR_NOT_CONFIGURED; no field is compared; no pair is invented.")
    run_id, st, rd = h.sample_run("cn_full", "po_base")
    sc.record_run(st, rd, "U02")
    sc.check("comparison refused", st["comparison"]["state"] == "refused", st["comparison"]["state"])
    sc.check("refusal code PAIR_NOT_CONFIGURED", "PAIR_NOT_CONFIGURED" in st["comparison"]["refusal_codes"], st["comparison"]["refusal_codes"])
    f, c = findings_of(rd)
    sc.check("no findings and no result category", f == [] and st["comparison"]["result_category"] is None)
    sc.check("the outcome is COMPARISON_REFUSED, not a failure of processing", st["outcome"]["code"] == "COMPARISON_REFUSED")
    run2, st2, rd2 = h.sample_run("po_base", "inv_base")
    sc.check("purchase order + invoice is refused too (G12)", st2["comparison"]["state"] == "refused" and "PAIR_NOT_CONFIGURED" in st2["comparison"]["refusal_codes"])
    run3, st3, rd3 = h.sample_run("inv_base", "ps_base", "grn_po")
    sc.check("a pair id that does not fit the two types is refused (PAIR_TYPES_MISMATCH)", st3["comparison"]["state"] == "refused" and "PAIR_TYPES_MISMATCH" in st3["comparison"]["refusal_codes"], st3["comparison"]["refusal_codes"])
    finish(sc, st, rd, h)
    return sc, rd


def s06_classifier_refusal(h):
    sc = Scenario("S06", "Classifier refusal (non-trade document, score below the threshold)", "required scenario 6", "Understanding refuses (no guess, no rules fallback); Output says not_processed; the comparison is refused with DOCUMENT_NOT_PROCESSED; the refusal is shown, not hidden.")
    run_id, st, rd = h.sample_run("REFUSED_DEMO_D", "po_base", "grn_po")
    sc.record_run(st, rd, "G11")
    o = st["documents"]["first"]["output"]
    sc.check("the refused document is not_processed", o["processing_outcome"] == "not_processed", o["processing_outcome"])
    sc.check("no document type was assigned", o["document_type"] is None)
    sc.check("score is below the (unchanged) threshold 0.26 and not calibrated", o["classifier_score"] is not None and o["classifier_score"] < o["classifier_threshold"] == 0.26 and o["classifier_calibrated"] is False, (o["classifier_score"], o["classifier_threshold"]))
    sc.check("no candidates were manufactured", o["candidates"] == 0)
    sc.check("comparison refused with DOCUMENT_NOT_PROCESSED", st["comparison"]["state"] == "refused" and "DOCUMENT_NOT_PROCESSED" in st["comparison"]["refusal_codes"], st["comparison"]["refusal_codes"])
    sc.check("the other document was still processed independently", st["documents"]["second"]["output"]["processing_outcome"] == "processed")
    finish(sc, st, rd, h)
    return sc, rd


def _pdf_with_pages(n):
    import pymupdf
    doc = pymupdf.open()
    for i in range(n):
        doc.new_page().insert_text((72, 72), "Synthetic page %d" % (i + 1))
    data = doc.tobytes()
    doc.close()
    return data


def _encrypted_pdf():
    import pymupdf
    doc = pymupdf.open()
    doc.new_page().insert_text((72, 72), "Synthetic secret")
    data = doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256, owner_pw="o", user_pw="u")
    doc.close()
    return data


def s07_invalid_pdf(h):
    sc = Scenario("S07", "Invalid PDF inputs", "required scenario 7", "Each invalid input is rejected by the EXISTING Intake rules (or the documented local bound) with a stable code; nothing downstream runs; the comparison is refused; no result is manufactured.")
    cases = [("text file named .pdf", b"this is not a pdf", "fake.pdf", "not_a_pdf"), ("PDF header with garbage body", b"%PDF-1.7\n" + b"\x00garbage" * 40, "broken.pdf", "corrupted_pdf"),
             ("password-protected PDF", _encrypted_pdf(), "locked.pdf", "encrypted_pdf")]
    for label, data, name, code in cases:
        run_id, st, rd = h.mixed_run(("bytes", data, name), ("sample", "po_base"), pair="grn_po")
        d = st["documents"]["first"]
        intake = json.loads((Path(rd) / "first" / "01_intake.json").read_text(encoding="utf-8"))
        sc.inputs.append({"label": label, "role": "first", "document": name, "sha256": d["sha256"]})
        sc.check("%s: Intake rejected it with %s" % (label, code), intake["status"] == "rejected" and intake["failure"]["code"] == code, intake.get("failure"))
        sc.check("%s: no later stage ran" % label, [s["ran"] for s in d["processing"]["stages"]][1:6] == [False] * 5, [s["native_status"] for s in d["processing"]["stages"]])
        sc.check("%s: Output reports failed, zero candidates" % label, d["output"]["processing_outcome"] == "failed" and d["output"]["candidates"] == 0)
        sc.check("%s: comparison refused (DOCUMENT_NOT_PROCESSED)" % label, st["comparison"]["state"] == "refused" and "DOCUMENT_NOT_PROCESSED" in st["comparison"]["refusal_codes"])
        sc.check("%s: the uploaded bytes were not modified" % label, d["sha256"] == __import__("hashlib").sha256(data).hexdigest())
    # empty, oversize: refused before any run is created
    for label, data, code in (("empty file", b"", "EMPTY_UPLOAD"), ("file over the size limit", b"%PDF-" + b"0" * (settings.MAX_UPLOAD_BYTES + 1), "UPLOAD_TOO_LARGE")):
        try:
            h.store.stage_upload(data, "x.pdf")
            sc.check("%s is refused at upload" % label, False)
        except StoreError as err:
            sc.check("%s is refused at upload (%s)" % (label, code), err.code == code, err.code)
    # page cap (a local bound applied on top of Intake)
    saved = settings.MAX_PAGES
    settings.MAX_PAGES = 2
    try:
        run_id, st, rd = h.mixed_run(("bytes", _pdf_with_pages(3), "long.pdf"), ("sample", "po_base"), pair="grn_po")
    finally:
        settings.MAX_PAGES = saved
    intake = json.loads((Path(rd) / "first" / "01_intake.json").read_text(encoding="utf-8"))
    sc.check("a PDF over the local page limit is rejected as too_many_pages", intake["status"] == "rejected" and intake["failure"]["code"] == "too_many_pages", intake.get("failure"))
    finish(sc, st, rd, h)
    sc.limitations.append("Structure checks are exactly the existing Intake rules (header, open, encryption, first page). Malware scanning and deep PDF sanitising are not performed; documents are only parsed in a bounded subprocess.")
    return sc, rd


def s08_missing_evidence(h):
    sc = Scenario("S08", "Missing evidence / unavailable overlays", "required scenario 8", "A missing evidence file is reported as unavailable (never fabricated); an absent value has no evidence id; the metadata that exists is still shown.")
    run_id, st, rd = h.sample_run("inv_base", "ps_no_link_refs", "invoice_packing_slip")
    sc.record_run(st, rd, "IP06")
    f, _ = findings_of(rd)
    miss = by_rule(f).get("IP-01", {})
    side_b = (miss.get("sides") or {}).get("B") or {}
    sc.check("a value that is absent has no evidence id and no location (nothing fabricated)", bool(miss) and side_b.get("present") is False and side_b.get("evidence_id") is None and not side_b.get("location"), side_b)
    shutil.rmtree(Path(rd) / "first" / "06_evidence_visual")
    view = h.orch.run_view(run_id)
    sc.check("the deleted overlay is reported unavailable by the run view", view["run"]["files"]["first.evidence_report.html"] is False and view["run"]["files"]["first.evidence_annotated.pdf"] is False)
    sc.check("the other document's overlay is still available", view["run"]["files"]["second.evidence_report.html"] is True)
    try:
        h.orch.file_path(run_id, "first.evidence_report.html")
        sc.check("serving the missing overlay is refused", False)
    except ORC.RunError as err:
        sc.check("serving the missing overlay is refused (FILE_UNAVAILABLE)", err.code == "FILE_UNAVAILABLE", err.code)
    sc.check("the evidence metadata (ids, page, block) is still in the comparison", any(x["sides"]["A"]["evidence_id"] for x in f))
    finish(sc, st, rd, h)
    sc.limitations.append("Evidence boxes are block-level only and are drawn by the existing Stage 06; this scenario does not test overlay rendering accuracy.")
    return sc, rd


def s09_tamper(h):
    sc = Scenario("S09", "Tampered source digest", "required scenario 9", "A fixture whose bytes differ from the manifest digest is never used; a Stage 07 output edited after processing is refused by the engine; a declaration bound to other digests is invalid.")
    # (a) tampered bundled sample
    tmp = Path(tempfile.mkdtemp(prefix="la_tamper_", dir=tempfile.gettempdir()))
    try:
        shutil.copytree(FIXTURES / "manifests", tmp / "manifests")
        (tmp / "pdfs").mkdir()
        shutil.copyfile(FIXTURES / "pdfs" / "inv_base.pdf", tmp / "pdfs" / "inv_base.pdf")
        data = bytearray((tmp / "pdfs" / "inv_base.pdf").read_bytes())
        data[-20] ^= 0xFF
        (tmp / "pdfs" / "inv_base.pdf").write_bytes(bytes(data))
        cat = SAMPLES.load_catalogue(tmp)
        try:
            SAMPLES.read_sample(cat, "inv_base", tmp)
            sc.check("a tampered sample is refused", False)
        except SAMPLES.SampleError as err:
            sc.check("a tampered sample is refused (SAMPLE_DIGEST_MISMATCH)", err.code == "SAMPLE_DIGEST_MISMATCH", err.code)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    # (b) output edited after processing
    run_id, st, rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
    sc.record_run(st, rd, "IP03")
    out_path = Path(rd) / "first" / "07_output.json"
    out = json.loads(out_path.read_text(encoding="utf-8"))
    out["source_identity"]["source_digest"]["value"] = "0" * 64
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    state = h.store.read_state(rd)
    state["comparison"] = {"state": "not_run", "exit_code": None, "result_category": None, "comparison_id": None, "refusal_codes": [], "detail": None}
    h.orch._compare(rd, state)
    sc.check("a tampered Stage 07 output is not compared", state["comparison"]["state"] in ("refused", "error"), state["comparison"]["state"])
    sc.check("the engine names an input problem (not a silent success)", state["comparison"]["result_category"] is None, state["comparison"]["refusal_codes"])
    # (c) declaration bound to other digests
    decl = h.orch._declaration(h.store.read_state(rd))
    sc.check("the declaration is bound to exactly the two SHA-256 digests of the run", sorted(d["sha256"] for d in decl["documents"]) == sorted(st["documents"][r]["sha256"] for r in ("first", "second")))
    finish(sc, st, rd, h)
    sc.actual["after_tamper"] = {"comparison_state": state["comparison"]["state"], "refusal_codes": state["comparison"]["refusal_codes"]}
    return sc, rd


def s10_unresolved(h):
    sc = Scenario("S10", "Unresolved relationship", "required scenario 10", "Without a declared relationship the engine refuses (RELATIONSHIP_UNRESOLVED); the documents are still processed; nothing is linked by their contents; a declaration without the synthetic attestation is refused up front.")
    run_id, st, rd = h.sample_run("grn_base", "po_base", "grn_po", declare=False)
    sc.record_run(st, rd, "G13")
    sc.check("both documents processed", all(st["documents"][r]["output"]["processing_outcome"] == "processed" for r in ("first", "second")))
    sc.check("comparison refused with RELATIONSHIP_UNRESOLVED", st["comparison"]["state"] == "refused" and "RELATIONSHIP_UNRESOLVED" in st["comparison"]["refusal_codes"], st["comparison"]["refusal_codes"])
    sc.check("no findings", findings_of(rd)[0] == [])
    try:
        h.orch.create_run({"sources": {"first": {"kind": "sample", "id": "grn_base"}, "second": {"kind": "sample", "id": "po_base"}}, "relationship": "declared_synthetic"})
        sc.check("a declared relationship without the attestation is refused", False)
    except ORC.RunError as err:
        sc.check("a declared relationship without the attestation is refused (ATTESTATION_REQUIRED)", err.code == "ATTESTATION_REQUIRED", err.code)
    finish(sc, st, rd, h)
    return sc, rd


def s11_uom(h):
    sc = Scenario("S11", "Different units of measure (IP05)", "required scenario 11", "EA versus BOX: NOT_COMPARABLE; no conversion; category not_comparable.")
    run_id, st, rd = h.sample_run("inv_uom_ea", "ps_uom_box", "invoice_packing_slip")
    sc.record_run(st, rd, "IP05")
    f, _ = findings_of(rd)
    q = by_rule(f).get("IP-12:BK-R201", {})
    sc.check("quantity finding is NOT_COMPARABLE", q.get("outcome") == "NOT_COMPARABLE", q.get("outcome"))
    sc.check("category not_comparable", st["comparison"]["result_category"] == "not_comparable", st["comparison"]["result_category"])
    sc.check("the conversion policy is 'never'", (q.get("comparison_basis") or {}).get("conversion") == "never")
    finish(sc, st, rd, h)
    return sc, rd


STUB_DIR = HERE / "stubs"


def s12_malformed_comparison(h_unused):
    sc = Scenario("S12", "Missing or malformed comparison output", "required scenario 12", "A comparison that crashes, writes garbage, writes a structurally wrong result or writes nothing is reported as an error; no advisory is built and no result is served.")
    for name, script in (("not JSON", "compare_garbage.py"), ("valid JSON, wrong structure", "compare_wrong_structure.py"), ("exit code 2", "compare_exit2.py"), ("exit 0 but no file", "compare_nofile.py")):
        h = Harness(compare_script=STUB_DIR / script)
        try:
            run_id, st, rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
            sc.inputs.append({"label": "stub comparison: " + name, "role": "both", "document": "inv_base.pdf + ps_short9.pdf", "sha256": st["documents"]["first"]["sha256"][:16] + " + " + st["documents"]["second"]["sha256"][:16]})
            sc.check("%s: comparison state is error" % name, st["comparison"]["state"] == "error", st["comparison"]["state"])
            sc.check("%s: outcome COMPARISON_ERROR" % name, st["outcome"]["code"] == "COMPARISON_ERROR", st["outcome"]["code"])
            sc.check("%s: no advisory built, no comparison served" % name, st["advisory"]["state"] == "not_built" and not (Path(rd) / "advisory.json").exists() and not (Path(rd) / "comparison.json").exists())
            sc.check("%s: the documents' own processing results are still reported" % name, all(st["documents"][r]["output"]["processing_outcome"] == "processed" for r in ("first", "second")))
            sc.actual[name] = st["comparison"]["state"]
        finally:
            h.close()
    sc.limitations.append("The comparison engine is replaced by stub scripts ONLY in this scenario, to prove the orchestrator's handling of a bad engine; every other scenario uses the real engine.")
    return sc, None


def s13_deterministic(h):
    sc = Scenario("S13", "Repeat processing and deterministic results", "required scenario 13", "The same two PDFs and the same declaration give identical output ids, comparison id, advisory and report content digest in two independent runs.")
    r1, st1, rd1 = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
    r2, st2, rd2 = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
    sc.record_run(st1, rd1, "run 1")
    sc.record_run(st2, rd2, "run 2")
    sc.check("the two runs have different run ids", r1 != r2)
    sc.check("output ids equal", all(st1["documents"][r]["output"]["output_id"] == st2["documents"][r]["output"]["output_id"] for r in ("first", "second")))
    sc.check("comparison ids equal", st1["comparison"]["comparison_id"] == st2["comparison"]["comparison_id"] and st1["comparison"]["comparison_id"])
    a1, a2 = RunStore.read_json(Path(rd1) / "advisory.json"), RunStore.read_json(Path(rd2) / "advisory.json")
    sc.check("advisory documents are identical", a1 == a2 and a1 is not None)
    sc.check("report content digests equal", st1["report"]["content_digest"] == st2["report"]["content_digest"] and st1["report"]["content_digest"])
    sc.check("the same relationship declaration (case id) is produced", h.orch._declaration(h.store.read_state(rd1))["case_id"] == h.orch._declaration(h.store.read_state(rd2))["case_id"])
    finish(sc, st1, rd1, h)
    return sc, rd1


def s14_failed_stage(h_unused):
    sc = Scenario("S14", "Failed processing stage", "required scenario 14", "A stage failure, a worker crash and a timeout are each reported against the document; no processed result is manufactured; the comparison is not run.")
    for name, script, expect_stage in (("stage error in extraction", "worker_fail_extraction.py", "extraction"), ("worker dies without a status file", "worker_crash.py", "unknown")):
        h = Harness(worker_script=STUB_DIR / script)
        try:
            run_id, st, rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
            d = st["documents"]["first"]
            sc.inputs.append({"label": "stub worker: " + name, "role": "first", "document": d["display_name"], "sha256": d["sha256"]})
            sc.check("%s: the document is failed at %s" % (name, expect_stage), d["processing"]["state"] == "failed" and d["processing"]["failed_stage"] == expect_stage, (d["processing"]["state"], d["processing"]["failed_stage"]))
            sc.check("%s: no Output result was manufactured" % name, d["output"] is None)
            sc.check("%s: the comparison was not run" % name, st["comparison"]["state"] == "not_run" and st["outcome"]["code"] == "DOCUMENT_PROCESSING_FAILED")
            sc.check("%s: no advisory" % name, st["advisory"]["state"] == "not_built")
        finally:
            h.close()
    # a REAL timeout of the REAL worker
    h = Harness()
    saved = settings.WORKER_TIMEOUT_S
    settings.WORKER_TIMEOUT_S = 0.5
    try:
        run_id, st, rd = h.sample_run("inv_base", "ps_short9", "invoice_packing_slip")
    finally:
        settings.WORKER_TIMEOUT_S = saved
        h.close()
    d = st["documents"]["first"]
    sc.check("a real worker killed by the timeout is reported as failed (Timeout)", d["processing"]["state"] == "failed" and (d["processing"]["error"] or {}).get("type") == "Timeout", d["processing"]["error"])
    sc.check("a timed-out document has no Output and the comparison is not run", d["output"] is None and st["comparison"]["state"] == "not_run")
    sc.limitations.append("A failing worker is simulated by stub scripts (extraction failure, crash); the timeout case uses the real worker. A missing ML model is not simulated because the model folder is part of the repository.")
    return sc, None


SCENARIOS = [s01_matching, s02_golden, s03_partial, s04_missing_ambiguous, s05_unsupported, s06_classifier_refusal, s07_invalid_pdf, s08_missing_evidence, s09_tamper, s10_unresolved, s11_uom,
             s12_malformed_comparison, s13_deterministic, s14_failed_stage]


def run_all(only=None, evidence_dir=None):
    """-> list of scenario dicts. `evidence_dir`: copy each scenario's report files there (relative evidence paths are recorded)."""
    h = Harness()
    out = []
    try:
        for fn in SCENARIOS:
            if only and fn.__name__.split("_")[0].upper() not in only:
                continue
            sc, rd = fn(h)
            if evidence_dir and rd:
                dest = Path(evidence_dir) / sc.sid
                dest.mkdir(parents=True, exist_ok=True)
                for name in ("report.md", "report.json") if sc.sid in ("S02",) else ("report.md",):
                    if (Path(rd) / name).is_file():
                        shutil.copyfile(Path(rd) / name, dest / name)
                        sc.evidence.append("evidence/%s/%s" % (sc.sid, name))
            out.append(sc.as_dict())
    finally:
        h.close()
    return out


def fixture_sweep():
    """All 34 bundled scenarios through the REAL local workflow, compared with the NLP engineer's declared expectations (written before the engine ran)."""
    h = Harness()
    rows = []
    try:
        for m in sorted((FIXTURES / "manifests").glob("*.json")):
            if m.name == "FIXTURE_INDEX.json":
                continue
            man = json.loads(m.read_text(encoding="utf-8-sig"))
            docs = {d["role"]: d["doc_id"] for d in man["documents"]}
            declare = "RELATIONSHIP_UNRESOLVED" not in (man["expected"].get("refusal_codes") or [])
            _, st, rd = h.sample_run(docs["first"], docs["second"], man.get("pair_id") if man.get("pair_id") else None, declare=declare)
            f, _c = findings_of(rd)
            outcomes = {x["finding_id"]: x["outcome"] for x in f}
            exp = man["expected"]
            exp_ok = (st["comparison"]["state"] == ("compared" if exp["eligibility"] == "eligible" else "refused") and (st["comparison"]["result_category"] == exp["category"])
                      and all(outcomes.get(k) == v for k, v in (exp.get("finding_outcomes") or {}).items()) and all(c in st["comparison"]["refusal_codes"] for c in exp.get("refusal_codes") or []))
            rows.append({"case_id": man["case_id"], "pair_id": man.get("pair_id"), "expected_category": exp["category"], "actual_category": st["comparison"]["result_category"], "comparison_state": st["comparison"]["state"],
                         "refusal_codes": st["comparison"]["refusal_codes"], "expected_finding_outcomes": exp.get("finding_outcomes"), "actual_finding_outcomes": {k: outcomes.get(k) for k in (exp.get("finding_outcomes") or {})},
                         "as_expected": bool(exp_ok)})
    finally:
        h.close()
    return rows


def write_evidence(out_dir, results, sweep=None):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    doc = {"schema": "local-agent-acceptance/1", "scenarios": results, "fixture_sweep": sweep}
    (out_dir / "acceptance_results.json").write_text(json.dumps(doc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return doc


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description="Run the Phase 07 acceptance scenarios against the real local workflow.")
    ap.add_argument("--evidence-dir")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--sweep", action="store_true")
    a = ap.parse_args()
    res = run_all([x.upper() for x in a.only] if a.only else None, a.evidence_dir)
    sweep = fixture_sweep() if a.sweep else None
    if a.evidence_dir:
        write_evidence(a.evidence_dir, res, sweep)
    for r in res:
        print("%-4s %-6s %s (%d/%d assertions)" % (r["id"], "PASS" if r["passed"] else "FAIL", r["title"], sum(x["passed"] for x in r["assertions"]), len(r["assertions"])))
        for x in r["assertions"]:
            if not x["passed"]:
                print("       FAILED:", x["assertion"], "|", x["detail"])
    if sweep is not None:
        print("fixture sweep: %d/%d as expected" % (sum(r["as_expected"] for r in sweep), len(sweep)))
        for r in sweep:
            if not r["as_expected"]:
                print("   NOT AS EXPECTED:", r["case_id"], r["expected_category"], "->", r["actual_category"], r["refusal_codes"])
    sys.exit(0 if all(r["passed"] for r in res) else 1)

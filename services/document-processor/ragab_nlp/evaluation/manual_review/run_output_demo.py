"""Stage 07 Output: executable DEMO RUNNER with real PASS/FAIL checks (scenario ids OUT-Txx, the ids of the Stage 07 test matrix).

PART 1 (end-to-end, ids OUT-T01..T09, T15..T18, T24..T25): the demo PDFs (evaluation/manual_review/demo_pdfs/, copies of SYNTHETIC dataset documents) go through the REAL chain
        PDF -> Intake -> Reading -> Understanding (the ACTIVE ML classifier) -> Extraction -> Interpretation -> Evidence -> Output.
PART 2 (damage, ids OUT-T10..T14, T19, T23, T26..T29): the REAL results are copied in memory and ONE thing is damaged (another PDF offered, a quote, a rotated page, a scanned page,
        two documents mixed, a file edited after it was produced ...). Output must then report exactly that damage. Originals are untouched; nothing is written back.

Every scenario prints what was given and the ACTUAL result; the EXPECTED result is written in this file. Nothing is hard-coded to pass: a changed rule or model makes the affected check FAIL.
Exit code 0 only if every selected scenario passes. This proves the documented behaviour on synthetic documents; it is not an accuracy measurement and it is NOT manual acceptance.

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_output_demo.py                 # everything
    python ragab_nlp/evaluation/manual_review/run_output_demo.py --part e2e      # or: damage
    python ragab_nlp/evaluation/manual_review/run_output_demo.py --only OUT-T10  # one scenario
    python ragab_nlp/evaluation/manual_review/run_output_demo.py --list
Writes evaluation/results/output_demo/ (per document: 07_output.json, 07_output_summary.md, 06_evidence_visual/; full run: output_demo_report.json and .md).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import json
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pymupdf

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PROJECT = ROOT.parent
for sub in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence", "output"):
    sys.path.insert(0, str(ROOT / sub))
sys.path.insert(0, str(ROOT / "tests" / "evidence"))
import evidence_stage as EV  # noqa: E402
import interpretation_stage as I  # noqa: E402
import output_stage as O  # noqa: E402
import output_summary as S  # noqa: E402

DEMO = HERE / "demo_pdfs"
OUT = ROOT / "evaluation" / "results" / "output_demo"
PY = sys.executable
RULES = O.load_rules()
DOCS = ["demo_A1_invoice", "demo_A2_invoice", "demo_B_purchase_order", "demo_C1_packing_slip", "demo_C2_packing_slip_wrapped"]
CHAINS = {}


def rel(p):
    try:
        return str(Path(p).resolve().relative_to(PROJECT))
    except ValueError:
        return str(p)


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def dumps(x):
    return json.dumps(x, indent=2, ensure_ascii=False)


def chain(name):
    """The real chain for one demo PDF, once; writes 07_output.json + 07_output_summary.md + the Stage 06 report files (existing renderer) under output_demo/<name>/."""
    if name not in CHAINS:
        d = OUT / name
        d.mkdir(parents=True, exist_ok=True)
        r = O.run_chain_pdf(DEMO / f"{name}.pdf", report_dir=d / "06_evidence_visual" if name != "demo_D_safe_refusal" else None, artifact_base=d)
        (d / "07_output.json").write_text(dumps(r["output"]) + "\n", encoding="utf-8")
        (d / "07_output_summary.md").write_text(S.render_summary(r["output"]), encoding="utf-8")
        CHAINS[name] = r
    return CHAINS[name]


def cands(out):
    return O._all_candidates(out["header_fields"], out["item_tables"])


def cand(out, path):
    return next(c for c in cands(out) if c["target"]["path"] == path)


def codes(out):
    return [e["code"] for e in out["errors"]]


def cli(*args):
    p = subprocess.run([PY, str(ROOT / "output" / "output_stage.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=str(PROJECT))
    return p.returncode, p.stdout, p.stderr


class Scenario:
    def __init__(self, sid, title, part, given, expected):
        self.id, self.title, self.part, self.given, self.expected = sid, title, part, given, expected
        self.lines, self.checks = [], []

    def say(self, text):
        self.lines.append(text)

    def ck(self, name, ok, detail=""):
        self.checks.append((name, bool(ok), str(detail)))

    def passed(self):
        return bool(self.checks) and all(c[1] for c in self.checks)


# ------------------------------------------------------------------------------------------------------------ PART 1: end to end
def summarise_doc(s, name):
    out = chain(name)["output"]
    a = out["attention"]
    s.say(f"outcome {out['output_status']['processing_outcome']}; binding {out['output_status']['source_binding']}; type {out['classification']['document_type']} (uncalibrated score {(out['classification']['score'] or {}).get('value')})")
    s.say(f"{a['candidates']} candidates (header {a['header_candidates']}, item cells {a['item_cells']} in {a['item_rows']} rows); evidence {a['by_evidence_status']}; needing attention {len(a['needs_attention'])}; output_id {out['output_id']}")
    return out


def common_checks(s, name, out, ev):
    s.ck("processing_outcome is 'processed'", out["output_status"]["processing_outcome"] == "processed", out["output_status"]["processing_outcome"])
    s.ck("candidate count equals Evidence's record count", out["attention"]["candidates"] == ev["summary"]["records"], f"{out['attention']['candidates']} / {ev['summary']['records']}")
    s.ck("evidence status counts equal Evidence's summary", out["attention"]["by_evidence_status"] == ev["summary"]["evidence_status"], str(out["attention"]["by_evidence_status"]))
    s.ck("no OUT-V check failed", not [c for c in out["consistency_checks"] if c["result"] == "fail"], str({c["check"]: c["result"] for c in out["consistency_checks"]}))
    s.ck("the document validates against the out-0.1 schema", O.validate_schema(out) == [])
    s.ck("native stage statuses are all present and normal", list(out["output_status"]["stage_statuses"].values()) == ["accepted", "completed", "understood", "extracted", "interpreted", "evidenced"])
    s.ck("human_review is null and there is no success/approval key", out["output_status"]["human_review"] is None and O.forbidden_key_paths(out, RULES) == [])
    s.ck("07_output.json and 07_output_summary.md were written", (OUT / name / "07_output.json").is_file() and (OUT / name / "07_output_summary.md").is_file())


def t01(s):
    out = summarise_doc(s, "demo_B_purchase_order")
    ev = chain("demo_B_purchase_order")["evidence"]
    common_checks(s, "demo_B_purchase_order", out, ev)
    s.ck("28 candidates: 24 location_verified, 4 not_required", out["attention"]["candidates"] == 28 and out["attention"]["by_evidence_status"] == {"location_verified": 24, "not_required": 4})
    s.ck("the model, threshold and 'uncalibrated' are reported", out["classification"]["model_version"] == "tfidf-logreg-378bf20cb5e6" and out["classification"]["score"]["threshold"] == 0.26 and out["classification"]["score"]["calibrated"] is False)


def t02(s):
    for name in ("demo_A1_invoice", "demo_A2_invoice"):
        out = summarise_doc(s, name)
        common_checks(s, name, out, chain(name)["evidence"])
        s.ck(f"{name}: 37 candidates (34 location_verified, 3 not_required)", out["attention"]["candidates"] == 37 and out["attention"]["by_evidence_status"] == {"location_verified": 34, "not_required": 3})
        s.ck(f"{name}: type is invoice", out["classification"]["document_type"] == "invoice")


def t03(s):
    out = summarise_doc(s, "demo_C1_packing_slip")
    common_checks(s, "demo_C1_packing_slip", out, chain("demo_C1_packing_slip")["evidence"])
    s.ck("29 candidates (25 location_verified, 4 not_required)", out["attention"]["candidates"] == 29 and out["attention"]["by_evidence_status"] == {"location_verified": 25, "not_required": 4})
    s.ck("type is packing_slip (NOT renamed to a Backend family)", out["classification"]["document_type"] == "packing_slip" and "PACKING_LIST" not in json.dumps(out))


def t04(s):
    out = summarise_doc(s, "demo_C2_packing_slip_wrapped")
    miss = [c for c in cands(out) if c["evidence"]["evidence_status"] == "missing_evidence"]
    s.say(f"missing_evidence cells: {[c['target']['path'] for c in miss]}")
    s.ck("exactly four candidates are missing_evidence", len(miss) == 4)
    s.ck("none of them has a reference, box or quote (nothing fabricated)", all(c["evidence"]["references"] == [] and "bbox" not in json.dumps(c["evidence"]) and c["evidence"]["location_precision"] == "none" for c in miss))
    s.ck("none offers navigation; page context is labelled 'NOT evidence'", all(c["navigation"]["available"] is False and "NOT evidence" in c["evidence"]["page_context"]["meaning"] for c in miss))
    s.ck("each keeps its ambiguity and alternatives", all(c["extraction_state"] == "ambiguous" and c["interpreted"]["value"] is None and c["interpreted"]["alternatives"] for c in miss))
    s.ck("the document is still 'processed' (processing is not judgement)", out["output_status"]["processing_outcome"] == "processed")
    s.ck("the four are listed under attention", {c["evidence_id"] for c in miss} <= {n["evidence_id"] for n in out["attention"]["needs_attention"]})


def t05(s):
    r = chain("demo_D_safe_refusal")
    out = r["output"]
    cl = out["classification"]
    s.say(f"outcome {out['output_status']['processing_outcome']}: {out['output_status']['reason']}")
    s.say(f"best guess '{cl['predicted_type']}' score {cl['score']['value']} < threshold {cl['score']['threshold']} -> document_type {cl['document_type']}")
    s.ck("outcome is not_processed", out["output_status"]["processing_outcome"] == "not_processed")
    s.ck("zero candidates, zero unmapped labels, zero Evidence records", out["attention"]["candidates"] == 0 and out["header_fields"] == [] and out["item_tables"] == [] and out["not_covered"]["unmapped_candidates"] == [] and r["evidence"]["records"] == [])
    s.ck("TYPE_UNRESOLVED is reported", "TYPE_UNRESOLVED" in codes(out))
    s.ck("document_type is null; the uncalibrated best guess and top-3 are shown as a guess", cl["document_type"] is None and cl["status"] == "unresolved" and len(cl["alternatives"]) == 3 and cl["score"]["value"] < cl["score"]["threshold"])
    s.ck("no rules fallback: the method is still the ML model", cl["method"] == "ml_tfidf_logreg" and cl["model_version"] == "tfidf-logreg-378bf20cb5e6")
    s.ck("the document is identified by its digest but nothing is claimed", out["source_identity"]["source_digest"]["value"] == sha(DEMO / "demo_D_safe_refusal.pdf"))
    s.ck("the native stage statuses show the refusal", out["output_status"]["stage_statuses"]["extraction"] == "type_unresolved" and out["output_status"]["stage_statuses"]["evidence"] == "not_evidenced")
    s.ck("schema valid; OUT-V8 passes", O.validate_schema(out) == [] and [c for c in out["consistency_checks"] if c["check"] == "OUT-V8"][0]["result"] == "pass")
    (OUT / "demo_D_safe_refusal").mkdir(parents=True, exist_ok=True)
    (OUT / "demo_D_safe_refusal" / "07_output.json").write_text(dumps(out) + "\n", encoding="utf-8")
    (OUT / "demo_D_safe_refusal" / "07_output_summary.md").write_text(S.render_summary(out), encoding="utf-8")


def t06(s):
    tmp = Path(tempfile.mkdtemp(prefix="out_demo_")) / "fake.pdf"
    tmp.write_text("this is not a pdf", encoding="utf-8")
    out = O.run_chain_pdf(tmp)["output"]
    s.say(f"outcome {out['output_status']['processing_outcome']}: {out['output_status']['reason']}")
    s.ck("outcome is failed with INTAKE_REJECTED", out["output_status"]["processing_outcome"] == "failed" and "INTAKE_REJECTED" in codes(out))
    s.ck("nothing downstream ran (every later stage status is null)", [out["output_status"]["stage_statuses"][k] for k in ("reading", "understanding", "extraction", "interpretation", "evidence")] == [None] * 5)
    s.ck("no candidate and no page", out["attention"]["candidates"] == 0 and out["pages"] == [])
    s.ck("the file is still identified by its SHA-256", out["source_identity"]["source_digest"]["value"] == sha(tmp))
    s.ck("schema valid", O.validate_schema(out) == [])
    code, _, _ = cli("--pdf", tmp, "--summary")
    s.ck("the command line exits with 1", code == 1, f"exit {code}")


def t07(s):
    total = diffs = 0
    for name in DOCS:
        r = chain(name)
        out, ext, interp = r["output"], r["extraction"], r["interpretation"]
        by_id = {c["evidence_id"]: c for c in cands(out)}
        n = d = 0
        for q in r["evidence"]["records"]:
            c, t = by_id[q["evidence_id"]], q["target"]
            if t["kind"] == "item_cell":
                en = next(x for ch in ext["items"] for row in ch["rows"] if row["row_id"] == t["row_id"] for x in row["cells"] if x["column"] == t["column_id"])
                raw, st = en["raw_value"], en["state"]
            else:
                en = ext["header_fields"][t["field_id"]]
                if t["kind"] == "header_field_instance":
                    en = en["instances"][t["instance_index"]]
                    raw, st = en["raw_value"], "extracted"
                else:
                    raw, st = en["raw_value"], en["state"]
            n += 1
            d += (c["raw_value"], c["extraction_state"]) != (raw, st) or c["raw_value"] != q["candidate"]["raw_value"]
        s.say(f"{name}: {n} raw values compared, {d} differences")
        total, diffs = total + n, diffs + d
    s.ck(f"{total} raw values and extraction states are identical to Extraction and Evidence", diffs == 0 and total > 0, f"{diffs} differences")


def t08(s):
    for name in ("demo_B_purchase_order", "demo_A1_invoice"):
        r = chain(name)
        by_id = {c["evidence_id"]: c for c in cands(r["output"])}
        d = n = 0
        for q in r["evidence"]["records"]:
            t = q["target"]
            if t["kind"] == "item_cell":
                inn = next(x for ch in r["interpretation"]["items"] for row in ch["rows"] if row["row_id"] == t["row_id"] for x in row["cells"] if x["field_id"] == t["column_id"])
            else:
                inn = r["interpretation"]["header_fields"][t["field_id"]]
                if t["kind"] == "header_field_instance":
                    inn = inn["instances"][t["instance_index"]]
            i = by_id[q["evidence_id"]]["interpreted"]
            n += 1
            d += (i["value"], i["type"], i["unit"], i["status"], i["rule_id"], i["reason"], i["alternatives"], i["assumptions"], i.get("currency")) != (inn["interpreted_value"], inn["interpreted_type"], inn["unit"], inn["interpretation_status"],
                                                                                                                                                             inn["rule_id"], inn["reason"], inn["alternatives"], inn["assumptions"], inn.get("currency"))
        s.say(f"{name}: {n} interpreted values (with currency object, assumptions, alternatives, rule id) compared, {d} differences")
        s.ck(f"{name}: identical to Interpretation", d == 0 and n > 0, f"{d} differences")
    b = chain("demo_B_purchase_order")["output"]
    tv, cur = cand(b, "header/total_value"), cand(b, "header/currency")
    s.say(f"demo B total_value raw {tv['raw_value']!r} -> {tv['interpreted']['value']!r}; currency object {tv['interpreted']['currency']}")
    s.ck("the pound sign stays ambiguous: no ISO code anywhere", cur["interpreted"]["status"] == "ambiguous" and cur["interpreted"]["value"] is None and tv["interpreted"]["currency"]["code"] is None
         and not any((c["interpreted"].get("currency") or {}).get("code") for c in cands(b)))


def t09(s):
    r = chain("demo_B_purchase_order")
    out, ev = r["output"], r["evidence"]
    dg, did = out["source_identity"]["source_digest"]["value"], out["document"]["document_id"]
    res = [EV.resolve(ev, c["evidence_id"], expected_source_digest=dg, expected_document_id=did)["status"] for c in cands(out)]
    s.say(f"{len(res)} evidence ids resolved with the document's own digest: {sorted(set(res))}")
    s.ck("every evidence id resolves (Stage 06 resolve(), unchanged)", set(res) == {"resolved"} and len(res) == 28)
    s.ck("the ids in Output are exactly Evidence's ids, in Evidence's order", [c["evidence_id"] for c in cands(out)] == [q["evidence_id"] for q in ev["records"]])
    other = EV.resolve(ev, out["header_fields"][0]["evidence_id"], expected_source_digest=sha(DEMO / "demo_A1_invoice.pdf"))["status"]
    s.ck("asking with another document's digest gives version_mismatch (never switches version)", other == "version_mismatch", other)
    s.ck("OUT-V5 passes", [c for c in out["consistency_checks"] if c["check"] == "OUT-V5"][0]["result"] == "pass")


def t15(s):
    b = chain("demo_B_purchase_order")["output"]
    cur, tv = cand(b, "header/currency"), cand(b, "header/total_value")
    s.say(f"currency raw {cur['raw_value']!r}, statuses {cur['value_status']}, evidence {cur['evidence']['evidence_status']}; codes {[u['code'] for u in cur['uncertainty']]}")
    summary = (OUT / "demo_B_purchase_order" / "07_output_summary.md").read_text(encoding="utf-8")
    s.ck("currency is ambiguous with a verified location (two different things)", cur["value_status"]["interpretation_status"] == "ambiguous" and cur["evidence"]["evidence_status"] == "location_verified")
    s.ck("CURRENCY_AMBIGUOUS on the currency and on the total", "CURRENCY_AMBIGUOUS" in [u["code"] for u in cur["uncertainty"]] and "CURRENCY_AMBIGUOUS" in [u["code"] for u in tv["uncertainty"]])
    s.ck("both are listed in the attention section", {"header/currency", "header/total_value"} <= {n["target_path"] for n in b["attention"]["needs_attention"]})
    s.ck("the summary marks them with '?'", "| 720.60 ? |" in summary and "| - ? |" in summary)


def t16(s):
    b = chain("demo_B_purchase_order")["output"]
    absent = [c for c in cands(b) if c["extraction_state"] == "not_present"]
    s.say(f"not_present fields: {[c['target']['field_id'] for c in absent]}")
    s.ck("four fields are not_present", len(absent) == 4)
    s.ck("their raw and interpreted values are null - never 0 and never an empty string", all(c["raw_value"] is None and c["interpreted"]["value"] is None for c in absent))
    s.ck("they are 'not_required' for evidence and offer no navigation", all(c["evidence"]["evidence_status"] == "not_required" and c["navigation"]["available"] is False for c in absent))
    s.ck("none has a reference, box or quote", all(c["evidence"]["references"] == [] for c in absent))


def t17(s):
    b = chain("demo_B_purchase_order")["output"]
    nc = b["not_covered"]
    s.say(f"unmapped: {[(u['label_quote'], u['value_raw']) for u in nc['unmapped_candidates']]}; coverage type {nc['coverage']['type']}")
    s.ck("'REQUESTED BY' is listed as an unmapped label with its value", [(u["label_quote"], u["value_raw"]) for u in nc["unmapped_candidates"]] == [("REQUESTED BY", "Anne\nDodsworth")])
    s.ck("it equals Extraction's list (unchanged) and carries the note that Stage 06 did not validate it", nc["unmapped_candidates"] == chain("demo_B_purchase_order")["extraction"]["unmapped_candidates"] and "NOT validated" in nc["note"])
    s.ck("coverage is copied from Extraction, with its 'no state is claimed' note", nc["coverage"] == chain("demo_B_purchase_order")["extraction"]["coverage"] and "no state is claimed" in nc["coverage"]["not_covered_note"])
    s.ck("UNMAPPED_LABEL is an info-level issue; the outcome is still processed", [e["severity"] for e in b["errors"] if e["code"] == "UNMAPPED_LABEL"] == ["info"] and b["output_status"]["processing_outcome"] == "processed")


def t18(s):
    b = chain("demo_B_purchase_order")["output"]
    a1 = chain("demo_A1_invoice")["output"]
    tab = b["item_tables"][0]
    s.say(f"demo B: table {tab['table_ids']}, rows {[r['row_id'] for r in tab['rows']]}, columns {tab['column_ids']}")
    s.ck("table, row, column and cell counts equal Extraction's", [len(t["rows"]) for t in b["item_tables"]] == [len(ch["rows"]) for ch in chain("demo_B_purchase_order")["extraction"]["items"]] and b["attention"]["item_cells"] == 10)
    amount = [c for c in cands(b) if c["target"].get("column_id") == "col_amount"]
    s.ck("the uncatalogued 'Amount' column is flagged catalogued=false and keeps only its column id", len(amount) == 2 and all(c["target"]["catalogued"] is False and c["target"]["field_id"] == "col_amount" for c in amount))
    s.ck("catalogued columns carry their catalogue field id and column label", all(c["target"]["catalogued"] and c["target"]["field_id"] == "quantity" and c["target"]["column_label"] == "Qty" for c in cands(b) if c["target"].get("column_id") == "col_quantity"))
    s.ck("every cell path is item/<table>/<row>/<column>", all(c["target"]["path"] == f"item/{c['target']['table_id']}/{c['target']['row_id']}/{c['target']['column_id']}" for c in cands(b) if c["target"]["kind"] == "item_cell"))
    s.ck("demo A1 (invoice) keeps its rows as well", a1["attention"]["item_rows"] >= 1 and all(r["cells"] for t in a1["item_tables"] for r in t["rows"]))


def t24(s):
    r = chain("demo_B_purchase_order")
    out = r["output"]
    d = OUT / "demo_B_purchase_order"
    s.say("artifacts: " + ", ".join(f"{a['kind']} {a['file']}" for a in out["artifacts"]))
    s.ck("the Stage 06 HTML report and annotated PDF are listed", [a["kind"] for a in out["artifacts"]] == ["evidence_report_html", "evidence_annotated_pdf"])
    s.ck("each listed file exists and its SHA-256 equals the file's", all(a["exists"] and (d / a["file"]).is_file() and sha(d / a["file"]) == a["sha256"] for a in out["artifacts"]))
    s.ck("each is attributed to this document and digest", all(a["belongs_to"] == {"document_id": out["document"]["document_id"], "source_digest": out["source_identity"]["source_digest"]["value"]} for a in out["artifacts"]))
    s.ck("the original PDF is byte-identical after the run", sha(DEMO / "demo_B_purchase_order.pdf") == out["source_identity"]["source_digest"]["value"])
    s.ck("Output wrote no other PDF or HTML (only 07_output.json and the summary besides the Stage 06 files)", sorted(p.name for p in d.iterdir() if p.is_file()) == ["07_output.json", "07_output_summary.md"])


def t25(s):
    n = 0
    for name in DOCS:
        out = chain(name)["output"]
        text = (OUT / name / "07_output_summary.md").read_text(encoding="utf-8")
        a = out["attention"]
        same = (text == S.render_summary(out) and f"candidates delivered: {a['candidates']} (header {a['header_candidates']}, item cells {a['item_cells']} in {a['item_rows']} row(s))" in text
                and all(f"`{c['evidence_id']}`" in text for c in cands(out)) and f"`{out['output_id']}`" in text)
        n += same
        s.say(f"{name}: summary equals the JSON view: {same}")
    s.ck("all five summaries are exactly the generated view of their JSON (counts, ids, output id)", n == len(DOCS))


# ------------------------------------------------------------------------------------------------------------ PART 2: damage
def parts_b():
    r = chain("demo_B_purchase_order")
    return {k: copy.deepcopy(r[k]) for k in ("reading", "understanding", "extraction", "interpretation", "evidence")}, r


def t10(s):
    p, r = parts_b()
    a1 = DEMO / "demo_A1_invoice.pdf"
    out = O.build_output(p["reading"], p["understanding"], p["extraction"], p["interpretation"], p["evidence"], intake=r["intake"], pdf_path=a1)
    s.say(f"given: the results of demo B, but the PDF offered is demo_A1_invoice.pdf; outcome {out['output_status']['processing_outcome']}; binding {out['output_status']['source_binding']}")
    s.ck("outcome is rejected_inputs with SOURCE_DIGEST_MISMATCH", out["output_status"]["processing_outcome"] == "rejected_inputs" and "SOURCE_DIGEST_MISMATCH" in codes(out))
    s.ck("candidates are withheld (no header field, no item table, count 0)", out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0)
    s.ck("both digests are shown; the evidence is NOT migrated to the other file", out["source_identity"]["source_digest"]["value"] == sha(DEMO / "demo_B_purchase_order.pdf") and out["source_identity"]["output_file_check"]["computed_sha256"] == sha(a1))
    s.ck("OUT-V6 fails and the binding is digest_mismatch", [c for c in out["consistency_checks"] if c["check"] == "OUT-V6"][0]["result"] == "fail" and out["output_status"]["source_binding"] == "digest_mismatch")
    s.ck("Stage 06 resolve() with the other digest gives version_mismatch", EV.resolve(r["evidence"], r["evidence"]["records"][0]["evidence_id"], expected_source_digest=sha(a1))["status"] == "version_mismatch")
    changed = Path(tempfile.mkdtemp(prefix="out_demo_")) / "changed.pdf"
    changed.write_bytes((DEMO / "demo_B_purchase_order.pdf").read_bytes() + b"\n% a later edit")
    ev2 = EV.build_evidence(copy.deepcopy(p["interpretation"]), copy.deepcopy(p["reading"]), copy.deepcopy(p["extraction"]), pdf_path=changed)
    out2 = O.build_output(p["reading"], p["understanding"], p["extraction"], p["interpretation"], ev2)
    s.ck("NEGATIVE the same, found by Stage 06 (a changed copy of demo B): rejected_inputs, candidates withheld", out2["output_status"]["processing_outcome"] == "rejected_inputs" and out2["attention"]["candidates"] == 0
         and out2["source_identity"]["evidence_file_check"]["status"] == "digest_mismatch")


def t11(s):
    p, r = parts_b()
    for tree in (p["extraction"], p["interpretation"]):
        for e in tree["header_fields"]["total_value"]["evidence"]:
            e["quote"] = "999.99 (tampered)"
    ev = EV.build_evidence(p["interpretation"], p["reading"], p["extraction"])
    out = O.build_output(p["reading"], p["understanding"], p["extraction"], p["interpretation"], ev)
    bad = sorted(c["target"]["path"] for c in cands(out) if c["evidence"]["evidence_status"] == "invalid_reference")
    tv = cand(out, "header/total_value")
    s.say(f"given: the quote of total_value damaged in Extraction and Interpretation; invalid candidates {bad}")
    s.ck("the damaged candidate is invalid_reference with EVIDENCE_INVALID_REFERENCE naming check EV-09", tv["evidence"]["evidence_status"] == "invalid_reference" and any(u["code"] == "EVIDENCE_INVALID_REFERENCE" and "EV-09" in u["detail"] for u in tv["uncertainty"]))
    s.ck("the value is kept, but no navigation is offered", tv["raw_value"] == "£720.60" and tv["navigation"]["available"] is False)
    s.ck("only candidates that share that one reference are affected (the total and its currency)", bad == ["header/currency", "header/total_value"])
    s.ck("the other 26 candidates are unaffected", out["attention"]["candidates"] == 28 and out["attention"]["by_evidence_status"].get("invalid_reference") == 2)
    s.ck("the document is still processed (one invalid location does not fail it) and every check passes", out["output_status"]["processing_outcome"] == "processed" and not [c for c in out["consistency_checks"] if c["result"] == "fail"])


def t12(s):
    tmp = Path(tempfile.mkdtemp(prefix="out_demo_")) / "demo_B_rotated.pdf"
    doc = pymupdf.open(str(DEMO / "demo_B_purchase_order.pdf"))
    doc[0].set_rotation(90)
    doc.save(str(tmp))
    doc.close()
    out = O.run_chain_pdf(tmp)["output"]
    s.say(f"given: a rotated (90 degrees) copy of demo B; outcome {out['output_status']['processing_outcome']}; codes {sorted(set(codes(out)))}")
    s.ck("PAGE_ROTATED is reported and the page is listed as rotated", "PAGE_ROTATED" in codes(out) and out["attention"]["pages_rotated"] == [1])
    s.ck("no candidate is location_verified, none offers navigation (OI-25)", not [c for c in cands(out) if c["evidence"]["evidence_status"] == "location_verified"] and all(c["navigation"]["available"] is False for c in cands(out)))
    s.ck("the original (unrotated) demo B PDF is unchanged", sha(DEMO / "demo_B_purchase_order.pdf") == chain("demo_B_purchase_order")["output"]["source_identity"]["source_digest"]["value"])
    s.ck("schema valid", O.validate_schema(out) == [])


def t13(s):
    p, r = parts_b()
    p["reading"]["pages"][0].update(status="image_only", needs_ocr="yes")
    ev = EV.build_evidence(p["interpretation"], p["reading"], p["extraction"])
    out = O.build_output(p["reading"], p["understanding"], p["extraction"], p["interpretation"], ev)
    s.say(f"SIMULATED: page 1 of demo B edited in memory to 'image_only / needs_ocr yes' (no OCR engine output exists); outcome {out['output_status']['processing_outcome']}")
    s.ck("outcome is partial and PAGE_NEEDS_OCR is reported", out["output_status"]["processing_outcome"] == "partial" and "PAGE_NEEDS_OCR" in codes(out) and out["attention"]["pages_needing_ocr"] == [1])
    s.ck("no candidate is location_verified; none offers navigation (OI-14)", not [c for c in cands(out) if c["evidence"]["evidence_status"] == "location_verified"] and all(c["navigation"]["available"] is False for c in cands(out)))
    s.ck("the page problem is a page issue, not 'field missing': no candidate was changed to not_present", {c["target"]["path"] for c in cands(out) if c["extraction_state"] == "not_present"} == {c["target"]["path"] for c in cands(chain("demo_B_purchase_order")["output"]) if c["extraction_state"] == "not_present"})


def t14(s):
    b, a1 = chain("demo_B_purchase_order"), chain("demo_A1_invoice")
    out = O.build_output(copy.deepcopy(b["reading"]), copy.deepcopy(b["understanding"]), copy.deepcopy(b["extraction"]), copy.deepcopy(a1["interpretation"]), copy.deepcopy(b["evidence"]))
    s.say(f"given: Reading/Understanding/Extraction/Evidence of demo B but the Interpretation of demo A1; outcome {out['output_status']['processing_outcome']}")
    s.ck("outcome is rejected_inputs with INPUTS_DIFFERENT_DOCUMENTS", out["output_status"]["processing_outcome"] == "rejected_inputs" and "INPUTS_DIFFERENT_DOCUMENTS" in codes(out))
    s.ck("nothing is delivered", out["header_fields"] == [] and out["item_tables"] == [] and out["attention"]["candidates"] == 0)
    s.ck("OUT-V1 fails and names both document ids", [c for c in out["consistency_checks"] if c["check"] == "OUT-V1"][0]["result"] == "fail" and b["output"]["document"]["document_id"] in out["errors"][0]["detail"] and a1["output"]["document"]["document_id"] in out["errors"][0]["detail"])


def t19(s):
    import evidence_fixtures as F
    sys.path.insert(0, str(ROOT / "tests" / "output"))
    import output_fixtures as X
    tmp = Path(tempfile.mkdtemp(prefix="out_demo_"))
    d = X.docs(tmp)
    out, _ = X.build(d)
    a, b = [c for c in cands(out) if c["target"]["field_id"] == "tax_amount"]
    s.say(f"HAND-BUILT stage fixture with two tax lines: {a['target']['path']} = {a['raw_value']!r}, {b['target']['path']} = {b['raw_value']!r}")
    s.ck("both conflicting candidates are kept, separately addressed", (a["target"]["path"], b["target"]["path"]) == ("header/tax_amount#0", "header/tax_amount#1") and a["evidence_id"] != b["evidence_id"])
    s.ck("their raw values are '10.00' and '12.00'; no value was chosen or merged", (a["raw_value"], b["raw_value"]) == ("10.00", "12.00") and not [c for c in cands(out) if c["target"]["path"] == "header/tax_amount"])
    s.ck("both are header_field_instance with an instance index", (a["target"]["kind"], b["target"]["kind"]) == ("header_field_instance",) * 2 and (a["target"]["instance_index"], b["target"]["instance_index"]) == (0, 1))
    assert F


def t20(s):
    a = chain("demo_B_purchase_order")["output"]
    b = O.run_chain_pdf(DEMO / "demo_B_purchase_order.pdf")["output"]
    a1 = chain("demo_A1_invoice")["output"]
    s.say(f"demo B twice: output_id {a['output_id']} / {b['output_id']}; demo A1: {a1['output_id']}")
    s.ck("two runs on the same PDF give byte-identical Output (artifact listing aside)", dumps({k: v for k, v in a.items() if k != "artifacts"}) == dumps({k: v for k, v in b.items() if k != "artifacts"}))
    s.ck("no timestamp key anywhere", not {"processed_at", "generated_at", "timestamp", "created_at"} & keys_anywhere(a))
    s.ck("a different PDF gives a different output_id", a["output_id"] != a1["output_id"])
    s.ck("evidence ids are unchanged between runs", [c["evidence_id"] for c in cands(a)] == [c["evidence_id"] for c in cands(b)])
    text1 = (OUT / "demo_B_purchase_order" / "07_output.json").read_bytes()
    s.ck("the file on disk is the same JSON as the in-memory document", json.loads(text1) == a)


def keys_anywhere(obj):
    found = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            found |= keys_anywhere(v)
    elif isinstance(obj, list):
        for v in obj:
            found |= keys_anywhere(v)
    return found


def t21(s):
    allk = set()
    for name in DOCS + ["demo_D_safe_refusal"]:
        allk |= keys_anywhere(chain(name)["output"])
    hit = sorted(k for k in allk if k.lower() in set(RULES["forbidden_keys"]))
    s.say(f"{len(allk)} distinct keys scanned over six outputs; forbidden words found: {hit}")
    s.ck("no key means approved / match / finding / comparison / eligibility / success", hit == [])
    out = chain("demo_B_purchase_order")["output"]
    s.ck("human_review exists only as null", out["output_status"]["human_review"] is None)
    damaged = copy.deepcopy(out)
    damaged["header_fields"][0]["evidence"]["approved"] = True
    s.ck("NEGATIVE the scanner does find an 'approved' key injected at depth 3", O.forbidden_key_paths(damaged, RULES) != [], str(O.forbidden_key_paths(damaged, RULES)))
    damaged2 = copy.deepcopy(out)
    damaged2["output_status"]["human_review"] = {"by": "x"}
    s.ck("NEGATIVE a non-null human_review is found", O.forbidden_key_paths(damaged2, RULES) != [])


def t22(s):
    outs = {n: chain(n)["output"] for n in DOCS}
    outs["demo_D_safe_refusal"] = chain("demo_D_safe_refusal")["output"]
    for n, o in outs.items():
        s.say(f"{n}: outcome {o['output_status']['processing_outcome']}, binding {o['output_status']['source_binding']}, stages {list(o['output_status']['stage_statuses'].values())}")
    s.ck("every output carries processing_outcome, source_binding and the six native stage statuses", all({"processing_outcome", "source_binding", "stage_statuses", "human_review"} <= set(o["output_status"]) for o in outs.values()))
    s.ck("no 'success' key; the word 'approved' appears only in the sentence 'processed is not approved'", all("success" not in o["output_status"] for o in outs.values()))
    s.ck("outcomes use only the approved vocabulary", {o["output_status"]["processing_outcome"] for o in outs.values()} <= set(O.OUTCOMES))
    s.ck("the 'processed' outputs say in the reason that this is not approval", all("not approved" in o["output_status"]["reason"] for o in outs.values() if o["output_status"]["processing_outcome"] == "processed"))
    s.ck("processing, interpretation, evidence validation and review are four separate facets", all(o["output_status"]["human_review"] is None and "interpretation_status" in o["header_fields"][0]["value_status"] and "evidence_status" in o["header_fields"][0]["evidence"] for o in outs.values() if o["header_fields"]))


def t23(s):
    p, r = parts_b()
    plain = r["output"]
    labels = {"attempt_id": "att-0001", "document_version_id": "ver-0001", "processor_profile_revision": "profile-r1"}
    given = O.build_output(p["reading"], p["understanding"], p["extraction"], p["interpretation"], p["evidence"], intake=r["intake"], pdf_path=DEMO / "demo_B_purchase_order.pdf", application_supplied=labels,
                           artifacts=[{"kind": a["kind"], "path": OUT / "demo_B_purchase_order" / a["file"]} for a in plain["artifacts"]], artifact_base=OUT / "demo_B_purchase_order")
    s.say(f"default slots: {plain['application_supplied']}")
    s.say(f"passed slots : {given['application_supplied']}")
    s.ck("by default all three slots are null (nothing is generated)", all(v is None for v in plain["application_supplied"].values()))
    s.ck("passed values are echoed exactly", given["application_supplied"] == labels)
    s.ck("the SHA-256 digest, evidence_source_version and application_document_version are unchanged (still null)", given["source_identity"] == plain["source_identity"] and given["source_identity"]["application_document_version"] is None)
    s.ck("evidence ids and output_id are identical with and without labels", [c["evidence_id"] for c in cands(given)] == [c["evidence_id"] for c in cands(plain)] and given["output_id"] == plain["output_id"])
    for bad in ({"attempt_id": ""}, {"attempt_id": "a\nb"}, {"nope": "x"}, {"attempt_id": 5}):
        try:
            O.check_application_supplied(bad, RULES)
            s.ck(f"NEGATIVE {bad} is rejected", False, "accepted")
        except ValueError as err:
            s.ck(f"NEGATIVE {bad} is rejected", True, str(err)[:70])


def t26(s):
    out = chain("demo_B_purchase_order")["output"]
    s.ck("every produced output validates against out-0.1.schema.json", all(O.validate_schema(chain(n)["output"]) == [] for n in DOCS + ["demo_D_safe_refusal"]))
    t = copy.deepcopy(out)
    t["a_future_field"] = {"x": 1}
    t["header_fields"][0]["another_future_field"] = [1]
    s.ck("an added unknown field is tolerated (a consumer ignores it)", O.validate_schema(t) == [] and (t["output_status"]["processing_outcome"], len(t["header_fields"])) == (out["output_status"]["processing_outcome"], len(out["header_fields"])))
    for label, path, value in (("outcome 'success'", ("output_status", "processing_outcome"), "success"), ("schema version out-9", ("schema", "version"), "out-9"), ("malformed output_id", ("output_id",), "abc")):
        bad = copy.deepcopy(out)
        node = bad
        for k in path[:-1]:
            node = node[k]
        node[path[-1]] = value
        s.ck(f"NEGATIVE {label} is rejected by the schema", O.validate_schema(bad) != [])
    d = OUT / "demo_B_purchase_order" / "07_output.json"
    code, text, _ = cli("--check", d)
    s.ck("the command line --check passes on the written file (exit 0)", code == 0 and "CHECK RESULT: PASS" in text, f"exit {code}")
    s.say(text.strip().splitlines()[-1])
    doc = json.loads(d.read_text(encoding="utf-8"))
    doc["header_fields"][0]["raw_value"] = "edited later"
    bad_file = Path(tempfile.mkdtemp(prefix="out_demo_")) / "edited.json"
    bad_file.write_text(dumps(doc), encoding="utf-8")
    code, text, _ = cli("--check", bad_file)
    s.ck("NEGATIVE --check on a file edited after it was produced fails (exit 1, CHK-3)", code == 1 and "CHK-3 fail" in text, f"exit {code}")


def t27(s):
    a, c = chain("demo_A1_invoice"), chain("demo_C1_packing_slip")
    handles = []
    for r in (a, c):
        o = r["output"]
        q = next(x for x in o["header_fields"] if x["target"]["field_id"] == "supplier_name")
        handles.append((o["document"]["document_id"], o["source_identity"]["source_digest"]["value"], q["evidence_id"], r["evidence"]))
    s.say(f"two independent outputs (invoice A1, packing slip C1); handles {[(h[0], h[2]) for h in handles]}")
    s.ck("each handle resolves to its own document, digest and target", all(EV.resolve(h[3], h[2], expected_source_digest=h[1], expected_document_id=h[0])["status"] == "resolved" for h in handles))
    s.ck("a handle asked with the other document's digest gives version_mismatch; with its id document_mismatch", EV.resolve(handles[0][3], handles[0][2], expected_source_digest=handles[1][1])["status"] == "version_mismatch"
         and EV.resolve(handles[0][3], handles[0][2], expected_document_id=handles[1][0])["status"] == "document_mismatch")
    s.ck("a handle is not found in the other document's evidence", EV.resolve(handles[1][3], handles[0][2])["status"] == "not_found")
    s.ck("neither output contains a comparison, finding, match or eligibility key", not (keys_anywhere(a["output"]) | keys_anywhere(c["output"])) & set(RULES["forbidden_keys"]))
    s.ck("the types stay invoice and packing_slip: no mapping to any Backend family exists in Output", (a["output"]["classification"]["document_type"], c["output"]["classification"]["document_type"]) == ("invoice", "packing_slip")
         and "COMMERCIAL_INVOICE" not in json.dumps(a["output"]) and "PACKING_LIST" not in json.dumps(c["output"]))


def t28(s):
    r = chain("demo_B_purchase_order")
    tmp = Path(tempfile.mkdtemp(prefix="out_demo_"))
    files = {}
    for k in ("intake", "reading", "understanding", "extraction", "interpretation", "evidence"):
        files[k] = tmp / f"{k}.json"
        files[k].write_text(dumps(r[k]), encoding="utf-8")
    pdf = DEMO / "demo_B_purchase_order.pdf"
    before = {k: sha(f) for k, f in files.items()} | {"pdf": sha(pdf)}
    out_json = tmp / "out" / "07_output.json"
    code, _, err = cli("--reading-json", files["reading"], "--understanding-json", files["understanding"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"], "--evidence-json", files["evidence"],
                       "--intake-json", files["intake"], "--source-pdf", pdf, "--out", out_json)
    after = {k: sha(f) for k, f in files.items()} | {"pdf": sha(pdf)}
    s.say(f"command-line JSON mode exit {code}; files compared: {sorted(before)}")
    s.ck("the command line (JSON mode) succeeds", code == 0, err[-120:])
    s.ck("the six stage JSON files and the PDF are byte-identical before and after Output", before == after)
    got = json.loads(out_json.read_text(encoding="utf-8"))
    s.ck("JSON mode produces the same document as the in-process chain (same output_id, same candidates)", got["output_id"] == r["output"]["output_id"] and [c["evidence_id"] for c in cands(got)] == [c["evidence_id"] for c in cands(r["output"])])
    s.ck("exactly one new file was written (the Output JSON)", sorted(p.name for p in (tmp / "out").iterdir()) == ["07_output.json"])


def t29(s):
    r = chain("demo_B_purchase_order")
    tmp = Path(tempfile.mkdtemp(prefix="out_demo_"))
    empty = tmp / "no_models"
    empty.mkdir()
    code, out, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--models-dir", empty)
    s.say(f"missing model: exit {code}; stderr: {err.strip()[:120]}")
    s.ck("NEGATIVE a missing ML model is an error: exit 2, a clear message, no output, no rules fallback", code == 2 and "NOT used instead" in err and out == "")
    ext = tmp / "ext.json"
    ext.write_text(dumps(r["extraction"]), encoding="utf-8")
    files = {k: tmp / f"{k}.json" for k in ("understanding", "extraction", "interpretation", "evidence")}
    for k, f in files.items():
        f.write_text(dumps(r[k]), encoding="utf-8")
    code, _, err = cli("--reading-json", ext, "--understanding-json", files["understanding"], "--extraction-json", files["extraction"], "--interpretation-json", files["interpretation"], "--evidence-json", files["evidence"])
    s.ck("NEGATIVE an Extraction file given as the Reading result: exit 2 with 'Output needs the reading result'", code == 2 and "Output needs the reading result" in err, err.strip()[:90])
    code, _, err = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--attempt-id", "bad\nid")
    s.ck("NEGATIVE a malformed application label: exit 2", code == 2 and "single-line" in err, err.strip()[:90])
    code, _, err = cli("--pdf", DEMO / "nope.pdf")
    s.ck("NEGATIVE a PDF that does not exist: exit 2", code == 2, err.strip()[:90])
    code, out, _ = cli("--pdf", DEMO / "demo_B_purchase_order.pdf", "--summary")
    s.ck("a good run: exit 0 and the summary names the outcome", code == 0 and "Processing outcome: `processed`" in out)
    code, _, _ = cli("--pdf", DEMO / "demo_D_safe_refusal.pdf", "--summary")
    s.ck("a safe refusal: exit 1", code == 1)


SCENARIOS = [
    ("OUT-T01", "happy path, purchase order (demo B)", "e2e", "demo_B_purchase_order.pdf", "processed; 28 candidates; counts equal Stage 06", t01),
    ("OUT-T02", "invoices (demo A1, A2)", "e2e", "demo_A1_invoice.pdf, demo_A2_invoice.pdf", "processed; 37 candidates each", t02),
    ("OUT-T03", "packing slip (demo C1)", "e2e", "demo_C1_packing_slip.pdf", "processed; 29 candidates; type stays packing_slip", t03),
    ("OUT-T04", "wrapped cells -> missing_evidence (demo C2)", "e2e", "demo_C2_packing_slip_wrapped.pdf", "four missing_evidence candidates kept, no box", t04),
    ("OUT-T05", "ML safe refusal (demo D)", "e2e", "demo_D_safe_refusal.pdf", "not_processed; zero candidates; no fallback", t05),
    ("OUT-T06", "non-PDF input (negative)", "e2e", "a text file named fake.pdf", "failed at Intake; nothing downstream; exit 1", t06),
    ("OUT-T07", "raw value preservation, five documents", "e2e", "demo A1, A2, B, C1, C2", "0 differences from Extraction and Evidence", t07),
    ("OUT-T08", "interpreted value, currency object and assumptions preservation", "e2e", "demo B, demo A1", "0 differences from Interpretation; the pound sign stays ambiguous", t08),
    ("OUT-T09", "evidence-id resolution", "e2e", "demo B", "all 28 resolve with the document's own digest", t09),
    ("OUT-T15", "ambiguity is kept and shown", "e2e", "demo B", "currency ambiguous but location_verified; '?' in the summary", t15),
    ("OUT-T16", "missing value is not zero", "e2e", "demo B", "not_present fields are null, not_required, no box", t16),
    ("OUT-T17", "unmapped labels and coverage", "e2e", "demo B", "REQUESTED BY listed; coverage copied; no state claimed", t17),
    ("OUT-T18", "table / row / column identity, uncatalogued column", "e2e", "demo B, demo A1", "identity kept; col_amount flagged catalogued=false", t18),
    ("OUT-T24", "links to the Stage 06 artifacts, PDF unchanged", "e2e", "demo B", "HTML + annotated PDF listed with SHA-256; no new renderer", t24),
    ("OUT-T25", "the summary equals the JSON", "e2e", "five documents", "every count, id and marker equals the JSON", t25),
    ("OUT-T10", "DOCUMENT VERSION MISMATCH (negative)", "damage", "demo B results + another PDF offered; a changed copy", "rejected_inputs; candidates withheld; both digests shown", t10),
    ("OUT-T11", "INVALID EVIDENCE REFERENCE (negative)", "damage", "demo B with a damaged quote", "invalid_reference on exactly the damaged candidates; no navigation", t11),
    ("OUT-T12", "rotated page", "damage", "a rotated copy of demo B", "PAGE_ROTATED; nothing verified, nothing navigable", t12),
    ("OUT-T13", "scanned page (SIMULATED)", "damage", "demo B with its Reading page edited in memory", "partial; PAGE_NEEDS_OCR; not 'field missing'", t13),
    ("OUT-T14", "inputs of two documents (negative)", "damage", "demo B results + demo A1 Interpretation", "rejected_inputs; nothing delivered", t14),
    ("OUT-T19", "conflicting candidates stay separate", "damage", "hand-built stage fixture with two tax lines", "header/tax_amount#0 and #1 kept; none chosen or merged", t19),
    ("OUT-T20", "determinism and identity", "damage", "demo B twice, demo A1", "identical bytes; no timestamp; different PDF -> different output_id", t20),
    ("OUT-T21", "no approval / comparison vocabulary", "damage", "all six outputs", "no forbidden key; the scanner finds an injected one", t21),
    ("OUT-T22", "multi-facet status, no single Boolean", "damage", "all six outputs", "outcome, binding and native statuses; no success key", t22),
    ("OUT-T23", "application-supplied slots", "damage", "demo B with and without labels", "null by default; echoed when passed; ids unchanged", t23),
    ("OUT-T26", "schema validation, unknown-field tolerance, --check", "damage", "all outputs; an edited copy", "valid; unknown field tolerated; edited file fails --check", t26),
    ("OUT-T27", "comparison-ready handles (no comparison)", "damage", "demo A1 and C1, independent runs", "each handle resolves to its own document; no finding produced", t27),
    ("OUT-T28", "read-only guarantee (file hashes)", "damage", "demo B stage JSON files + PDF", "all seven files byte-identical before and after", t28),
    ("OUT-T29", "command-line errors (negative)", "damage", "missing model, wrong JSON kind, bad label, missing PDF", "exit code 2 with a clear message; 0 and 1 as documented", t29),
]


def main():
    ap = argparse.ArgumentParser(description="Stage 07 Output demo runner with real PASS/FAIL checks.")
    ap.add_argument("--part", choices=("e2e", "damage"))
    ap.add_argument("--only", help="one scenario id, e.g. OUT-T10")
    ap.add_argument("--list", action="store_true")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if args.list:
        for sid, title, part, given, exp, _ in SCENARIOS:
            print(f"{sid}  [{part:<6}] {title}   (input: {given})")
        return
    pick = [x for x in SCENARIOS if (not args.part or x[2] == args.part) and (not args.only or x[0] == args.only)]
    if not pick:
        print(f"ERROR: no scenario matches (--only {args.only}, --part {args.part}); use --list", file=sys.stderr)
        sys.exit(2)
    OUT.mkdir(parents=True, exist_ok=True)
    started = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results = []
    for sid, title, part, given, expected, fn in pick:
        s = Scenario(sid, title, part, given, expected)
        print("\n" + "=" * 112 + f"\n{sid}  {title}\n{'=' * 112}\ninput    : {given}\nexpected : {expected}")
        try:
            fn(s)
        except RuntimeError as err:
            print(f"ERROR: {err}", file=sys.stderr)
            sys.exit(2)
        except Exception as err:  # a scenario that crashes is a FAIL, never a silent pass
            s.ck("the scenario ran without an exception", False, f"{type(err).__name__}: {err}")
        for ln in s.lines:
            print("  " + ln)
        for n, ok, d in s.checks:
            print(f"  {'PASS' if ok else 'FAIL'}  {n}" + (f"   [{d}]" if d and not ok else ""))
        print(f"  => {'PASS' if s.passed() else 'FAIL'}  ({sum(c[1] for c in s.checks)}/{len(s.checks)} checks)")
        results.append(s)
    total_checks = sum(len(s.checks) for s in results)
    ok_checks = sum(c[1] for s in results for c in s.checks)
    ok = all(s.passed() for s in results)
    print("\n" + "=" * 112 + f"\nSTAGE 07 OUTPUT DEMO: {sum(s.passed() for s in results)}/{len(results)} scenarios PASS, {ok_checks}/{total_checks} checks   -> {'PASS' if ok else 'FAIL'}")
    print("These are automatic checks on SYNTHETIC documents. Manual acceptance is the project owner's and is NOT recorded here.")
    if not args.only and not args.part:
        rep = {"generated_at": started, "overall": "PASS" if ok else "FAIL", "scenarios_passed": sum(s.passed() for s in results), "scenarios_total": len(results), "checks_passed": ok_checks, "checks_total": total_checks,
               "manual_acceptance": "NOT recorded - for the project owner", "scenarios": [{"id": s.id, "title": s.title, "part": s.part, "input": s.given, "expected": s.expected, "result": "PASS" if s.passed() else "FAIL", "output": s.lines,
                                                                                         "checks": [list(c) for c in s.checks]} for s in results]}
        (OUT / "output_demo_report.json").write_text(dumps(rep), encoding="utf-8")
        md = [f"# Stage 07 Output demo report", "", f"Generated {started}. **{rep['overall']}**: {rep['scenarios_passed']}/{rep['scenarios_total']} scenarios, {ok_checks}/{total_checks} checks. Synthetic documents; no accuracy claim; manual acceptance NOT recorded.", ""]
        for s in results:
            md += [f"## {s.id} - {s.title} [{'PASS' if s.passed() else 'FAIL'}]", "", f"- input: {s.given}", f"- expected: {s.expected}", ""] + [f"    {ln}" for ln in s.lines] + [""] + [f"- {'PASS' if ok_ else 'FAIL'} - {n}" + (f" ({d})" if d else "") for n, ok_, d in s.checks] + [""]
        (OUT / "output_demo_report.md").write_text("\n".join(md), encoding="utf-8")
        print(f"report: {OUT / 'output_demo_report.md'}")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

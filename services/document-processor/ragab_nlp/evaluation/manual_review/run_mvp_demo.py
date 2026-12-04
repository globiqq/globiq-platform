"""MVP demonstration runner:  PDF -> Intake (file validation) -> Reading -> Understanding (ACTIVE ML classifier) -> Extraction.

Runs the demo PDFs in evaluation/manual_review/demo_pdfs/ (copies of SYNTHETIC dataset documents; demo_expected.json holds the expectation of each demo, taken from the
generator's answer keys, never from the pipeline). For every demo it prints what each stage did, then checks the expectation and reports PASS / FAIL. It changes nothing:
no model, threshold or rule is touched. Exit code 0 only if every demo passes.

Demos:  A1/A2 invoice | B purchase order | C1 packing slip | C2 packing slip with wrapped text (rows must stay AMBIGUOUS) | D safe refusal (type_unresolved, no field claimed)

Run (from the project root):
    python ragab_nlp/evaluation/manual_review/run_mvp_demo.py
    python ragab_nlp/evaluation/manual_review/run_mvp_demo.py --only A1
Writes evaluation/results/mvp_demo/mvp_demo_report.json and .md
"""
import sys

sys.dont_write_bytecode = True

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for sub in ("intake", "reading", "understanding", "extraction"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_stage  # noqa: E402
import intake_stage  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

DEMO_DIR = HERE / "demo_pdfs"
OUT = ROOT / "evaluation" / "results" / "mvp_demo"
SHOW = ("document_reference", "invoice_number", "po_number", "supplier_name", "buyer_name", "total_value", "currency", "subtotal", "package_count", "total_weight",
        "carrier", "incoterms", "net_weight", "gross_weight")


def norm(x):
    return " ".join(str(x).split())


def where(f):
    ev = (f.get("evidence") or [None])[0]
    return f"p{ev['page_number']} block {ev['block_orders']} box {[round(v) for v in ev['bbox']]}" if ev else "-"


def run_one(name, exp, config, rules, lines):
    pdf = DEMO_DIR / name
    data = pdf.read_bytes()
    checks = []

    def check(label, ok, detail=""):
        checks.append({"check": label, "passed": bool(ok), "detail": str(detail)[:160]})

    meta, warnings = intake_stage.validate_pdf_bytes(data)                       # Intake's file-level validation
    check("file unchanged (sha256 equals the recorded one)", hashlib.sha256(data).hexdigest() == exp["sha256"])
    check("Intake validation accepts the PDF", True, f"{meta.get('page_count')} page(s), warnings {warnings}")
    reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
    und = pipeline.understand(reading, config)
    ext = extraction_stage.extract(reading, und, rules)
    tr = und["type_resolution"]
    ml = tr.get("ml") or {}
    lines += [f"### {exp['demo']}  {name}", f"purpose: {exp['purpose']}", f"Intake: accepted ({meta.get('page_count')} page(s)); Reading: {reading['status']}",
              f"ML: {tr['status']} -> {tr['detected_type']}  (top-1 {ml.get('predicted_type')} p={ml.get('probability')}, threshold {tr['decision_rule']['min_probability']}, model {ml.get('model_version')})",
              f"Extraction: {ext['status']} ({ext['reason']})"]
    outcome = exp["expected_outcome"]
    if outcome == "unresolved":
        check("ML returns unresolved", tr["status"] == "unresolved" and tr["detected_type"] is None, tr["reason"])
        check("Extraction returns type_unresolved", ext["status"] == "type_unresolved")
        check("NO field is claimed", ext["header_fields"] == {} and ext["items"] == [] and ext["document_identity"]["document_type"] is None)
        lines.append("no header field, no item row, no document type was claimed (the heading/value pairs seen are only listed under 'candidates' for review)")
    else:
        check("ML recognises the expected type", tr["status"] == "detected" and tr["detected_type"] == exp["true_type"], f"{tr['detected_type']} p={ml.get('probability')}")
        check("Extraction ran under that type", ext["status"] in ("extracted", "partial") and ext["document_identity"]["document_type"] == exp["true_type"], ext["status"])
        f = ext["header_fields"]
        for fid, want in exp["expected_values"].items():
            if want is None:
                continue
            got = f.get(fid)
            ok = bool(got) and got["state"] == "extracted" and norm(got["raw_value"]) == norm(want)
            check(f"{fid} = '{want}' (as printed)", ok, got and got["raw_value"])
            check(f"{fid}: source reference present", bool(got and got.get("evidence") and got["evidence"][0].get("quote")), got and where(got))
        for fid in SHOW:
            if fid in f:
                g = f[fid]
                lines.append(f"  {fid:<20} {g['state']:<12} {str(g['raw_value'])!r:<34} {where(g)}")
        rows = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
        lines.append(f"  item table: {len(rows)} row(s), columns {[c for ch in ext['items'] for c in ch['column_ids']]}")
        want_n = exp["expected_items"]["count"]
        check(f"item rows found = {want_n}", len(rows) == want_n, len(rows))
        for r in rows:
            lines.append("    " + r["alignment"].ljust(10) + str({c["column"].replace("col_", ""): (c["raw_value"] if c["state"] != "ambiguous" else "AMBIGUOUS") for c in r["cells"]})[:150])
        if outcome == "extracted_with_ambiguous_rows":
            amb = [r for r in rows if r["alignment"] == "ambiguous"]
            check(f"{exp['expected_ambiguous_rows']} rows stay ambiguous (not silently resolved)", len(amb) == exp["expected_ambiguous_rows"] and all(
                c["raw_value"] is None for r in amb for c in r["cells"] if c["state"] == "ambiguous"), len(amb))
            check("every ambiguous cell keeps at least two alternatives for review", bool(amb) and all(len([a for a in (c.get("alternatives") or []) if a]) >= 2 for r in amb for c in r["cells"] if c["state"] == "ambiguous"))
        else:
            check("all rows resolved", all(r["alignment"] == "resolved" for r in rows))
            first = {c["column"]: c for c in rows[0]["cells"]} if rows else {}
            check("first item description correct", norm(first.get("col_description", {}).get("raw_value", "")) == norm(exp["expected_items"]["first_description"]))
            q = first.get("col_quantity") or first.get("col_shipped") or {}
            check("first item quantity correct", str(q.get("raw_value", "")).strip() == exp["expected_items"]["first_quantity"], q.get("raw_value"))
            check("every extracted item cell has a source reference", all(c.get("evidence") for r in rows for c in r["cells"] if c["state"] == "extracted"))
    passed = all(c["passed"] for c in checks)
    lines += [f"checks: {sum(c['passed'] for c in checks)}/{len(checks)} passed  ->  {'PASS' if passed else 'FAIL'}"] + [f"   FAILED: {c['check']} ({c['detail']})" for c in checks if not c["passed"]] + [""]
    return {"demo": exp["demo"], "file": name, "passed": passed, "checks": checks, "ml_type": tr["detected_type"], "ml_probability": ml.get("probability"), "extraction_status": ext["status"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="demo code, e.g. A1")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        config = pipeline.load_config()
    except RuntimeError as err:
        sys.exit(f"ERROR: {err}")
    rules = extraction_stage.load_rules()
    expected = json.loads((DEMO_DIR / "demo_expected.json").read_text(encoding="utf-8"))
    b = config["type_resolver"].bundle
    lines = [f"ACTIVE ML classifier: {b['version']}, threshold {b['min_probability']} (SYNTHETIC documents; this is a demonstration, not an accuracy measurement)", ""]
    results = [run_one(n, e, config, rules, lines) for n, e in expected.items() if not args.only or e["demo"] == args.only]
    print("\n".join(lines))
    ok = all(r["passed"] for r in results)
    print(f"RESULT: {sum(r['passed'] for r in results)}/{len(results)} demos PASS" + ("" if ok else "  (SOME FAILED)"))
    OUT.mkdir(parents=True, exist_ok=True)
    if not args.only:
        (OUT / "mvp_demo_report.json").write_text(json.dumps({"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "model": b["version"], "threshold": b["min_probability"],
                                                              "results": results}, indent=1, ensure_ascii=False), encoding="utf-8")
        (OUT / "mvp_demo_report.md").write_text("# MVP demo run (SYNTHETIC documents)\n\n```\n" + "\n".join(lines) + f"\nRESULT: {sum(r['passed'] for r in results)}/{len(results)} demos PASS\n```\n", encoding="utf-8")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()

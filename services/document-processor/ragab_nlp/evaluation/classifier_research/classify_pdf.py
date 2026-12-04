"""Manual testing: classify local text-based PDFs with the integrated ML classifier and explain the decision.

For each PDF it shows: Reading status, the ML top-3 with raw (and calibrated, when the bundle has it) scores, the margin, the decision rule and WHY
the document was accepted or left unresolved, the evidence terms (linear models), agreement with a declared type, the rule-based baseline answer
(`--compare-rules`), robustness variants (`--robustness`: title masked, blocks shuffled, header removed, first 40% of blocks, first page only) and
what Extraction does with the result (`--extraction`). Nothing is trained or changed. A human decides what a failure is: see the guide.

Run (from the project root, after training):
    python ragab_nlp/evaluation/classifier_research/classify_pdf.py --pdf pdfs_for_testing/pdf2.pdf --compare-rules --robustness --extraction
    python ragab_nlp/evaluation/classifier_research/classify_pdf.py --pdf a.pdf b.pdf --declared-type "Commercial Invoice" --json report.json
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402
sys.path.insert(0, str(C.ROOT / "extraction"))
import extraction_stage  # noqa: E402
import framework as F  # noqa: E402


def summarize_resolution(u):
    tr = u["type_resolution"]
    ml = tr.get("ml") or {}
    return {"status": tr["status"], "detected_type": tr["detected_type"], "reason": tr["reason"], "method": tr["method"],
            "top": [(c["type"], c["score"]) for c in tr["candidates"][:3]], "probability": ml.get("probability"),
            "calibrated_probability": ml.get("calibrated_probability"), "margin": ml.get("margin"), "confidence_status": ml.get("confidence_status"),
            "declared": tr["declared_type"], "conflict": tr["conflict"]}


def explain(tr):
    ml = tr.get("ml") or {}
    rule = tr.get("decision_rule") or {}
    lines = []
    if tr["status"] == "detected":
        lines.append(f"ACCEPTED: {tr['reason']}.")
    else:
        lines.append(f"UNRESOLVED: {tr['reason']}.")
    if rule:
        lines.append(f"decision rule: {json.dumps(rule, ensure_ascii=False)}")
    if ml.get("evidence"):
        lines.append("evidence (term, contribution, page/block):")
        for e in ml["evidence"][:6]:
            where = f"p{e['page_number']} b{e['block_order']}: {e['quote']!r}" if e.get("page_number") else "(not located in a single block)"
            lines.append(f"   {e['term']!r:<28} {e['contribution']:>6}  {where}")
    return lines


def main():
    ap = argparse.ArgumentParser(description="Classify local text-based PDFs with the ML classifier and explain the decision.")
    ap.add_argument("--pdf", nargs="+", required=True)
    ap.add_argument("--models-dir")
    ap.add_argument("--declared-type")
    ap.add_argument("--compare-rules", action="store_true")
    ap.add_argument("--robustness", action="store_true")
    ap.add_argument("--extraction", action="store_true")
    ap.add_argument("--json", help="also write the report as JSON")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        cfg = pipeline.load_config(models_dir=args.models_dir)
    except RuntimeError as err:
        sys.exit(f"ERROR: {err}")
    base = pipeline.load_config(type_method="rules_baseline") if args.compare_rules else None
    import label_matcher
    index, _ = label_matcher.load_vocabulary(C.ROOT / "config" / "label_vocabulary.json")
    report = []
    for pdf in args.pdf:
        reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf))
        u = pipeline.understand(reading, cfg, args.declared_type)
        entry = {"pdf": str(pdf), "document_id": reading["document_id"], "reading_status": reading["status"], "pages": reading.get("page_count"),
                 "understanding": u["status"]}
        print(f"\n=== {pdf}\nReading: {reading['status']}, {reading.get('page_count')} page(s); Understanding: {u['status']} ({u['reason']})")
        if u["status"] != "understood":
            print("  NOT CLASSIFIED: no readable text layer (this is not 'fields missing'; the page may need OCR).")
            report.append(entry)
            continue
        tr = u["type_resolution"]
        s = summarize_resolution(u)
        entry["ml"] = s
        print(f"ML  : {s['status']} -> {s['detected_type']}   model {tr['ml']['model_version']}")
        for t, p in s["top"]:
            print(f"      {t:<24} {p}")
        print(f"      raw top-1 {s['probability']}  calibrated {s['calibrated_probability']}  margin {s['margin']}  confidence status: {s['confidence_status']}")
        for line in explain(tr):
            print("  " + line)
        d = tr["declared_type"]
        if d["given"] is not None:
            print(f"declared type: {d['given']!r} -> {d['canonical']} ({d['check']})" + (f"   CONFLICT with ML: {tr['conflict']}" if tr["conflict"] else ""))
        if base:
            b = pipeline.understand(reading, base, args.declared_type)["type_resolution"]
            entry["rules_baseline"] = {"status": b["status"], "detected_type": b["detected_type"], "reason": b["reason"]}
            ml_t, ru_t = s["detected_type"], b["detected_type"]
            verdict = "AGREE" if ml_t == ru_t else "DISAGREE (analysis only: neither overrides the other)"
            print(f"rules baseline: {b['status']} -> {b['detected_type']} ({b['reason']})   => {verdict}")
        if args.robustness:
            print("robustness (same model, perturbed copy of this document):")
            entry["robustness"] = {}
            for v in F.VARIANTS:
                r2 = F.variant_reading(reading, v, index)
                t2 = pipeline.understand(r2, cfg)
                if t2["status"] != "understood":
                    print(f"   {v:<18} not understood ({t2['reason']})")
                    continue
                s2 = summarize_resolution(t2)
                same = "same" if s2["detected_type"] == s["detected_type"] else "CHANGED"
                entry["robustness"][v] = {"detected_type": s2["detected_type"], "top1": s2["top"][0], "status": s2["status"], "vs_original": same}
                print(f"   {v:<18} {s2['status']:<10} top-1 {s2['top'][0][0]:<22} p={s2['top'][0][1]}   {same}")
        if args.extraction:
            ex = extraction_stage.extract(reading, u, extraction_stage.load_rules())
            entry["extraction"] = {"status": ex["status"], "reason": ex["reason"], "document_type": ex["document_identity"]["document_type"]}
            print(f"Extraction: {ex['status']} ({ex['reason']}) type={ex['document_identity']['document_type']}")
            if ex["status"] in ("type_unresolved", "unsupported_type"):
                print("  -> no field is claimed (unresolved or unsupported type): that is the intended safe behaviour.")
        report.append(entry)
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nWrote {args.json}")


if __name__ == "__main__":
    main()

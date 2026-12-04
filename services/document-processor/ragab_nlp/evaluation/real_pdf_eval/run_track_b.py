"""Track B, step 2: run the CURRENT Reading + Understanding on human-reviewed PDFs and compare with the annotations.

Strict: nothing is scored unless the manifest passes the Track B protocol (run_real_pdf_eval.load_manifest: files exist,
SHA-256 unchanged, registry type, reviewer, review date) AND every document has an annotation file with
review_status "reviewed" whose type and hash agree with the manifest. Otherwise it prints why and exits with code 2.

Results are reported SEPARATELY per set (manifest column / annotation key `set`):
  holdout         never used to write or tune rules: the only results that may be called an independent evaluation
  development     documents whose results already led to a rule change
  synthetic_demo  generated files (make_synthetic_pdfs.py --track-b-demo): a demonstration of the runner, NOT an evaluation

Metrics (a metric without a valid denominator is reported as N/A, never as 100%):
  classification  accuracy, per-type precision / recall / F1, wrong rate, unresolved rate, coverage (share answered)
  zones           per annotated region with a box: share of the Reading blocks inside it that got the expected region
                  (type correct when >= 50%); item tables: IoU of the annotated box with the predicted table box, rows found
                  versus rows counted, header-only failures (no rows found, or the predicted table covers < 50% of the
                  annotated height)
  labels          recall of annotated headings; precision only for documents with labels_complete = true; wrong
                  label-to-region associations
  party roles     correct / wrong / ambiguous / unresolved for annotated parties; evidence reference correct when the
                  predicted block box overlaps the annotated box on the same page (N/A without an annotated box)

Outputs in --out-dir (default <workspace>/results): predictions/<eval_id>.json (Reading summary + Understanding output with
all source references), track_b_results.json, track_b_report.md.

Run (from the project root):
    python ragab_nlp/evaluation/real_pdf_eval/run_track_b.py --workspace track_b_workspace
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import pipeline  # noqa: E402
import reading_stage  # noqa: E402
import run_real_pdf_eval as strict  # noqa: E402
from matching_view import fold  # noqa: E402

LABEL_KINDS = {"party_label", "field_label", "column_header", "document_title", "section_label"}
SETS = ("holdout", "development", "synthetic_demo")


def region_category(region):
    kind = (region or {}).get("type")
    if kind == "item_table":
        return "item_table"
    if kind in ("document_title", "issuer"):
        return "document_header"
    return {"page_furniture": "footer"}.get(kind, kind or "unassigned")


def norm(text):
    return " ".join(fold(text or "").split())


def overlap(a, b):
    return min(a[2], b[2]) > max(a[0], b[0]) and min(a[3], b[3]) > max(a[1], b[1])


def iou(a, b):
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    union = (a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
    return inter / union if union > 0 else 0.0


def ratio(num, den):
    return round(num / den, 4) if den else "N/A"


# ------------------------------------------------------------------------------------------------ validation
def load(workspace, pdf_dir, valid_types):
    manifest = Path(workspace) / "manifest.csv"
    if not manifest.is_file():
        return [], [f"no manifest at {manifest} (run prepare_track_b.py first)"]
    rows, problems = strict.load_manifest(manifest, pdf_dir, valid_types)
    docs = []
    for r in rows:
        eval_id = (r.get("eval_id") or "").strip()
        ann_path = Path(workspace) / "annotations" / f"{eval_id}.json"
        if not eval_id or not ann_path.is_file():
            problems.append(f"{r.get('file_name')!r}: no annotation file annotations/{eval_id or '<eval_id>'}.json")
            continue
        ann = json.loads(ann_path.read_text(encoding="utf-8"))
        if ann.get("review_status") != "reviewed":
            problems.append(f"{eval_id}: review_status is {ann.get('review_status')!r}, not 'reviewed'")
        if (ann.get("document_type") or {}).get("true_type") != (r.get("true_type") or "").strip():
            problems.append(f"{eval_id}: true_type differs between the manifest and the annotation")
        if ann.get("sha256") != (r.get("sha256") or "").strip().lower():
            problems.append(f"{eval_id}: sha256 differs between the manifest and the annotation")
        doc_set = (r.get("set") or ann.get("set") or "holdout").strip()
        if doc_set not in SETS:
            problems.append(f"{eval_id}: set {doc_set!r} is not one of {SETS}")
        docs.append({"row": r, "ann": ann, "set": doc_set, "eval_id": eval_id})
    return docs, problems


# ------------------------------------------------------------------------------------------------ prediction
def predict(pdf_path, cfg):
    reading = reading_stage.read_document(reading_stage.local_pdf_record(pdf_path))
    understanding = pipeline.understand(reading, cfg)
    return reading, understanding


def block_index(reading, understanding):
    """{(page, block_order): {"bbox", "category", "text"}} for every block Understanding looked at."""
    out = {}
    regions = {(p["page_number"], z["block_order"]): z.get("region") for p in understanding.get("pages", []) for z in p["zones"]}
    for page in reading.get("pages", []):
        for b in page["blocks"]:
            key = (page["page_number"], b["order"])
            if key in regions:
                out[key] = {"bbox": b["bbox"], "category": region_category(regions[key]), "text": b.get("text") or ""}
    return out


# ------------------------------------------------------------------------------------------------ scoring
def score_document(ann, reading, understanding):
    blocks = block_index(reading, understanding)
    s = {"zones": [], "tables": [], "labels": [], "label_precision": None, "parties": []}
    for reg in ann.get("regions", []):
        if not isinstance(reg.get("bbox"), list):
            s["zones"].append({"region_type": reg.get("region_type"), "page": reg.get("page"), "result": "not_scored_no_bbox"})
            continue
        inside = [b for (p, _), b in blocks.items() if p == reg["page"]
                  and reg["bbox"][0] <= (b["bbox"][0] + b["bbox"][2]) / 2 <= reg["bbox"][2]
                  and reg["bbox"][1] <= (b["bbox"][1] + b["bbox"][3]) / 2 <= reg["bbox"][3]]
        hit = sum(1 for b in inside if b["category"] == reg["region_type"])
        s["zones"].append({"region_type": reg["region_type"], "page": reg["page"], "blocks_inside": len(inside),
                           "blocks_with_expected_region": hit, "coverage": ratio(hit, len(inside)),
                           "type_correct": (hit / len(inside) >= 0.5) if inside else None})
        if reg["region_type"] == "item_table":
            tables = [t for t in understanding.get("item_tables", []) if t["page_number"] == reg["page"]]
            best = max(tables, key=lambda t: iou(t["bbox"], reg["bbox"]), default=None)
            exp_rows = reg.get("expected_rows")
            if best is None:
                result = {"iou": 0.0, "rows_found": 0, "failure": "no_table_found"}
            else:
                height_share = (min(best["bbox"][3], reg["bbox"][3]) - max(best["bbox"][1], reg["bbox"][1])) / max(reg["bbox"][3] - reg["bbox"][1], 1e-9)
                header_only = (exp_rows or 0) >= 1 and (best["row_count"] == 0 or height_share < 0.5)
                result = {"iou": round(iou(best["bbox"], reg["bbox"]), 4), "rows_found": best["row_count"],
                          "failure": "header_only" if header_only else None, "table_id": best["table_id"]}
            result.update(page=reg["page"], expected_rows=exp_rows,
                          rows_equal=(result["rows_found"] == exp_rows) if isinstance(exp_rows, int) else None)
            s["tables"].append(result)
    matches = [m for p in understanding.get("pages", []) for m in p["label_matches"] if m["kind"] in LABEL_KINDS]
    for lab in ann.get("labels", []):
        found = [m for m in matches if m["page_number"] == lab["page"] and norm(m["quote"]) == norm(lab["text"])]
        entry = {"text": lab["text"], "page": lab["page"], "found": bool(found)}
        if found and lab.get("expected_region"):
            cat = blocks.get((lab["page"], found[0]["block_order"]), {}).get("category")
            entry.update(predicted_region=cat, association_correct=(cat == lab["expected_region"]))
        s["labels"].append(entry)
    if ann.get("labels_complete"):
        pages = {lab["page"] for lab in ann.get("labels", [])}
        expected = {(lab["page"], norm(lab["text"])) for lab in ann.get("labels", [])}
        predicted = [(m["page_number"], norm(m["quote"])) for m in matches if m["page_number"] in pages]
        s["label_precision"] = {"predicted": len(predicted), "correct": sum(1 for x in predicted if x in expected)}
    parties = understanding.get("parties") or {"roles": {}}
    for exp in ann.get("parties", []):
        name = norm(exp.get("name_text"))

        def same_party(c):
            """Same name AND same place: the heading for a labelled party, the issuer for a party printed without one."""
            if norm(c["name_line"]) != name:
                return False
            if exp.get("label_text"):
                return norm(c.get("label_quote")) == norm(exp["label_text"])
            return c.get("source") == "issuer"

        holders = [(role, r, c) for role, r in parties["roles"].items() for c in r["candidates"] if same_party(c)]
        want = exp.get("expected_role")
        result, evidence_ok = None, None
        if want == "none":
            result = "correct" if not holders else "wrong"
        elif want == "ambiguous":
            result = "correct" if not holders or any(r["outcome"] != "resolved" for _, r, _ in holders) else "wrong"
        else:
            r = parties["roles"].get(want, {"outcome": "unresolved", "candidates": []})
            mine = [c for c in r["candidates"] if same_party(c)]
            if r["outcome"] == "resolved" and mine:
                result = "correct"
                if isinstance(exp.get("bbox"), list):
                    evidence_ok = any(c["page_number"] == exp["page"] and c["bbox"] and overlap(c["bbox"], exp["bbox"]) for c in mine)
            elif r["outcome"] in ("ambiguous", "conflicting_evidence") and mine:
                result = "ambiguous"
            elif any(role != want and rr["outcome"] == "resolved" for role, rr, _ in holders) or (r["outcome"] == "resolved" and not mine):
                result = "wrong"
            else:
                result = "unresolved"
        s["parties"].append({"label_text": exp.get("label_text"), "name_text": exp.get("name_text"), "expected_role": want,
                             "result": result, "evidence_reference_correct": evidence_ok,
                             "predicted_roles_for_this_name": [(role, r["outcome"]) for role, r, _ in holders]})
    return s


def classification_metrics(records, unknown="unknown_type"):
    scored = [r for r in records if r["answer"] != "excluded_not_text_based"]
    n = len(scored)
    correct = sum(1 for r in scored if (r["answer"] == "unresolved" if r["true_type"] == unknown else r["answer"] == r["true_type"]))
    wrong = sum(1 for r in scored if r["answer"] != "unresolved" and r["answer"] != r["true_type"])
    unresolved = sum(1 for r in scored if r["answer"] == "unresolved" and r["true_type"] != unknown)
    answered = sum(1 for r in scored if r["answer"] != "unresolved")
    per_type = {}
    for t in sorted(({r["true_type"] for r in scored} | {r["answer"] for r in scored}) - {"unresolved", unknown}):
        tp = sum(1 for r in scored if r["answer"] == t and r["true_type"] == t)
        fp = sum(1 for r in scored if r["answer"] == t and r["true_type"] != t)
        fn = sum(1 for r in scored if r["true_type"] == t and r["answer"] != t)
        p, rc = ratio(tp, tp + fp), ratio(tp, tp + fn)
        f1 = round(2 * p * rc / (p + rc), 4) if isinstance(p, float) and isinstance(rc, float) and (p + rc) > 0 else ("N/A" if "N/A" in (p, rc) else 0.0)
        per_type[t] = {"support": tp + fn, "precision": p, "recall": rc, "f1": f1}
    return {"documents_scored": n, "excluded_not_text_based": len(records) - n, "accuracy": ratio(correct, n),
            "wrong_rate": ratio(wrong, n), "unresolved_rate": ratio(unresolved, n), "coverage": ratio(answered, n),
            "correct": correct, "wrong": wrong, "unresolved_when_a_type_was_expected": unresolved, "per_type": per_type}


def aggregate(scores):
    zones = [z for s in scores for z in s["zones"] if z.get("type_correct") is not None]
    tables = [t for s in scores for t in s["tables"]]
    labels = [lab for s in scores for lab in s["labels"]]
    assoc = [lab for lab in labels if "association_correct" in lab]
    prec = [s["label_precision"] for s in scores if s["label_precision"]]
    parties = [p for s in scores for p in s["parties"]]
    ev = [p for p in parties if p["evidence_reference_correct"] is not None]
    return {
        "zones": {"regions_scored": len(zones), "type_correct": ratio(sum(1 for z in zones if z["type_correct"]), len(zones)),
                  "mean_coverage": ratio(sum(z["coverage"] for z in zones), len(zones)),
                  "regions_not_scored_no_bbox": sum(1 for s in scores for z in s["zones"] if z.get("result") == "not_scored_no_bbox")},
        "item_tables": {"annotated": len(tables), "mean_iou": ratio(sum(t["iou"] for t in tables), len(tables)),
                        "rows_equal": ratio(sum(1 for t in tables if t["rows_equal"]), sum(1 for t in tables if t["rows_equal"] is not None)),
                        "header_only_failures": sum(1 for t in tables if t["failure"] == "header_only"),
                        "no_table_found": sum(1 for t in tables if t["failure"] == "no_table_found")},
        "labels": {"annotated": len(labels), "recall": ratio(sum(1 for lab in labels if lab["found"]), len(labels)),
                   "precision": ratio(sum(p["correct"] for p in prec), sum(p["predicted"] for p in prec)),
                   "precision_documents": len(prec),
                   "association_wrong": sum(1 for lab in assoc if not lab["association_correct"]),
                   "association_checked": len(assoc)},
        "party_roles": {"annotated": len(parties), **{k: ratio(sum(1 for p in parties if p["result"] == k), len(parties))
                                                       for k in ("correct", "wrong", "ambiguous", "unresolved")},
                        "evidence_reference_correct": ratio(sum(1 for p in ev if p["evidence_reference_correct"]), len(ev))}}


def run(workspace, pdf_dir, out_dir):
    docs, problems = load(workspace, pdf_dir, strict.registry_ids())
    if problems or not docs:
        return None, problems or ["no documents"]
    cfg = pipeline.load_config(type_method="rules_baseline")
    (out_dir / "predictions").mkdir(parents=True, exist_ok=True)
    by_set = {s: {"records": [], "scores": []} for s in SETS}
    for d in docs:
        pdf = Path(pdf_dir) / d["row"]["file_name"].strip()
        reading, understanding = predict(pdf, cfg)
        truth = d["row"]["true_type"].strip()
        text_pages = [p for p in reading.get("pages", []) if p["status"] == "text_readable"]
        rec = {"eval_id": d["eval_id"], "file_name": pdf.name, "true_type": truth, "set": d["set"]}
        if not text_pages:
            rec["answer"] = "excluded_not_text_based"
        else:
            rec["answer"] = understanding["type_resolution"]["detected_type"] or "unresolved"
            by_set[d["set"]]["scores"].append(score_document(d["ann"], reading, understanding))
            rec["scores"] = by_set[d["set"]]["scores"][-1]
        by_set[d["set"]]["records"].append(rec)
        (out_dir / "predictions" / f"{d['eval_id']}.json").write_text(json.dumps(
            {"eval_id": d["eval_id"], "file_name": pdf.name, "set": d["set"],
             "reading": {k: reading.get(k) for k in ("document_id", "status", "page_count", "summary")},
             "understanding": understanding}, indent=1, ensure_ascii=False), encoding="utf-8")
    results = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "sets": {}}
    for s, v in by_set.items():
        if v["records"]:
            results["sets"][s] = {"classification": classification_metrics(v["records"]), **aggregate(v["scores"]),
                                  "records": v["records"]}
    return results, []


BANNERS = {"holdout": "Independent evaluation (holdout): human-reviewed documents never used to write or tune rules.",
           "development": "DEVELOPMENT documents: their results already led to a rule change. NOT an independent evaluation.",
           "synthetic_demo": "SYNTHETIC DEMO: generated files and script-written annotations. NOT AN INDEPENDENT EVALUATION and not evidence of accuracy."}


def report(results):
    lines = ["# Track B report", "", f"Generated {results['generated']}. Every number below is computed from the annotations; "
             "N/A means there is no valid denominator (nothing annotated for that metric).", ""]
    for s, r in results["sets"].items():
        c = r["classification"]
        lines += [f"## Set: {s}", "", f"> {BANNERS[s]}", "", "### Document classification", "",
                  f"documents scored {c['documents_scored']} (excluded, no text layer: {c['excluded_not_text_based']}); accuracy {c['accuracy']}; "
                  f"wrong rate {c['wrong_rate']}; unresolved rate {c['unresolved_rate']}; coverage (answered) {c['coverage']}", "",
                  "| type | support | precision | recall | F1 |", "|---|---:|---:|---:|---:|"]
        lines += [f"| {t} | {v['support']} | {v['precision']} | {v['recall']} | {v['f1']} |" for t, v in c["per_type"].items()]
        z, t, lab, p = r["zones"], r["item_tables"], r["labels"], r["party_roles"]
        lines += ["", "### Zones", "", f"regions scored {z['regions_scored']} (not scored, no box: {z['regions_not_scored_no_bbox']}); "
                  f"region type correct {z['type_correct']}; mean coverage {z['mean_coverage']}",
                  f"item tables annotated {t['annotated']}: mean IoU {t['mean_iou']}; row count equal {t['rows_equal']}; "
                  f"header-only failures {t['header_only_failures']}; no table found {t['no_table_found']}", "",
                  "### Labels", "", f"annotated {lab['annotated']}: recall {lab['recall']}; precision {lab['precision']} "
                  f"(documents with a complete label list: {lab['precision_documents']}); wrong label-to-region associations "
                  f"{lab['association_wrong']} of {lab['association_checked']}", "",
                  "### Party roles", "", f"annotated parties {p['annotated']}: correct {p['correct']}, wrong {p['wrong']}, "
                  f"ambiguous {p['ambiguous']}, unresolved {p['unresolved']}; evidence reference correct {p['evidence_reference_correct']}", "",
                  "### Documents", "", "| eval id | file | true type | answer |", "|---|---|---|---|"]
        lines += [f"| {x['eval_id']} | {x['file_name']} | {x['true_type']} | {x['answer']} |" for x in r["records"]]
        lines.append("")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Track B: score Reading + Understanding against human-reviewed annotations.")
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--pdf-dir", help="default: <workspace>/pdfs")
    parser.add_argument("--out-dir", help="default: <workspace>/results")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    ws = Path(args.workspace)
    pdf_dir = Path(args.pdf_dir) if args.pdf_dir else ws / "pdfs"
    out = Path(args.out_dir) if args.out_dir else ws / "results"
    results, problems = run(ws, pdf_dir, out)
    if problems:
        print("NOT RUN. The workspace does not meet the Track B protocol:")
        for p in problems:
            print("  -", p)
        sys.exit(2)
    (out / "track_b_results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False), encoding="utf-8")
    text = report(results)
    (out / "track_b_report.md").write_text(text, encoding="utf-8")
    print(text)
    print(f"Written: {out / 'track_b_report.md'}, {out / 'track_b_results.json'}, {out / 'predictions'}")


if __name__ == "__main__":
    main()

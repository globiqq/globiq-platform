"""Evaluate ONE document-type classifier through the real Understanding pipeline, on a held-out split.

    --method ml              the PRIMARY classifier (TF-IDF + Logistic Regression, understanding/classification/ml/artifacts/primary)
    --method rules_baseline  the EXPERIMENTAL baseline (rule-based title matching)

Both methods use exactly the same sampling rule, the same cache and the same pipeline entry point
(`pipeline.understand`), so two runs with the same --split/--per-type/--shift see the same documents. The comparison
script (compare_primary_vs_baseline.py) refuses to compare two runs whose document sets differ.

How answers are scored (nothing is dropped from the denominator):
  * correct      : the predicted type equals the label (the dataset config name, i.e. the generator's label);
  * wrong        : a different type was predicted;
  * unresolved   : the classifier abstained (ML probability below the stored threshold; rules found no clear title);
  * no_text      : the document has no readable text layer, so no text classifier can answer.
  unresolved and no_text are NEVER correct. For per-class recall they are misses (they count in the support but are not a
  prediction of any class), so they lower recall and do not touch precision. Accuracy = correct / ALL evaluated documents.
  Coverage = (correct + wrong) / evaluated, reported separately; selective accuracy = correct / (correct + wrong).
  Macro averages are over the classes that have at least one evaluated document; classes without any are listed with
  support 0 and excluded from the averages.

EVERYTHING HERE IS A SYNTHETIC DATASET RESULT: the dataset is template-generated and the labels are generator labels.
It is not real-world accuracy and says nothing about OCR.

The ML model is refused on the TRAIN split (its own training data) unless --allow-train-split; the VALIDATION split is
allowed with a warning because it chose the threshold. The final numbers come from --split test.

Run (from the project root):
    python ragab_nlp/evaluation/evaluate_classifier.py --method ml --split test --per-type 20
    python ragab_nlp/evaluation/evaluate_classifier.py --method rules_baseline --split test --per-type 20
"""
import sys

sys.dont_write_bytecode = True

import argparse
import collections
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
import dataset_access as DA  # noqa: E402
import ml_classifier as M  # noqa: E402
import pipeline  # noqa: E402  (understanding/pipeline.py: the real entry point)
import primary_model as P  # noqa: E402

TYPES = DA.TYPES
NOT_PREDICTED = ("unresolved", "no_text")
RESULTS = HERE / "results" / "primary_classifier"
METHOD_TITLES = {"ml": "ML: TF-IDF + Logistic Regression (PRIMARY)", "rules_baseline": "Rule-based (EXPERIMENTAL BASELINE)"}
BANNER = ("**SYNTHETIC DATASET RESULTS.** The dataset is template-generated and the labels are the generator's labels, not "
          "human-verified. These numbers are not real-world accuracy and say nothing about OCR.")


def snippet(text, n=160):
    lines = [l.strip() for l in (text or "").splitlines() if l.strip()]
    return " | ".join(lines[:4])[:n]


def predict_documents(docs, config):
    """Run the real pipeline on every document and keep what the classifier answered."""
    records = []
    for d in docs:
        res = pipeline.understand(d["reading"], config, declared_type=None)
        ml, top = None, []
        if res["status"] != "understood":
            predicted, probability = "no_text", None
        else:
            tr = res["type_resolution"]
            predicted = tr["detected_type"] or "unresolved"
            ml = tr.get("ml")
            probability = ml["probability"] if ml else None
            top = [(c["type"], c["score"]) for c in tr["candidates"][:3]]
        records.append({"truth": d["type"], "split": d["split"], "offset": d["offset"], "document_id": d["document_id"],
                        "predicted": predicted, "probability": probability, "top": top,
                        "ml_raw_top_type": ml["predicted_type"] if ml else None,
                        "company": d.get("company"), "locale": d.get("locale"), "snippet": snippet(d.get("text"))})
    return records


def compute_metrics(records, types=TYPES):
    y_true = [r["truth"] for r in records]
    y_pred = [r["predicted"] for r in records]
    n = len(records)
    correct = sum(1 for a, b in zip(y_true, y_pred) if a == b)
    unresolved, no_text = y_pred.count("unresolved"), y_pred.count("no_text")
    wrong = n - correct - unresolved - no_text
    present = [t for t in types if t in set(y_true)]
    out = {"evaluated": n, "correct": correct, "wrong": wrong, "unresolved": unresolved, "no_text": no_text,
           "accuracy": round(correct / n, 4) if n else None,
           "coverage": round((correct + wrong) / n, 4) if n else None,
           "unresolved_rate": round(unresolved / n, 4) if n else None,
           "selective_accuracy": round(correct / (correct + wrong), 4) if (correct + wrong) else None,
           "classes_with_support": present, "classes_without_support": [t for t in types if t not in present]}
    if present:
        p, r, f, s = precision_recall_fscore_support(y_true, y_pred, labels=present, average=None, zero_division=0)
        mp, mr, mf, _ = precision_recall_fscore_support(y_true, y_pred, labels=present, average="macro", zero_division=0)
        wp, wr, wf, _ = precision_recall_fscore_support(y_true, y_pred, labels=present, average="weighted", zero_division=0)
        out.update(macro={"precision": round(float(mp), 4), "recall": round(float(mr), 4), "f1": round(float(mf), 4)},
                   weighted={"precision": round(float(wp), 4), "recall": round(float(wr), 4), "f1": round(float(wf), 4)})
        per = {t: {"precision": round(float(p[i]), 4), "recall": round(float(r[i]), 4), "f1": round(float(f[i]), 4), "support": int(s[i])}
               for i, t in enumerate(present)}
    else:
        out.update(macro=None, weighted=None)
        per = {}
    for t in types:
        mine = [x for x in records if x["truth"] == t]
        row = per.setdefault(t, {"precision": None, "recall": None, "f1": None, "support": 0,
                                 "note": "no evaluated document of this class"})
        row.update(correct=sum(1 for x in mine if x["predicted"] == t),
                   wrong=sum(1 for x in mine if x["predicted"] not in (t, *NOT_PREDICTED)),
                   unresolved=sum(1 for x in mine if x["predicted"] == "unresolved"),
                   no_text=sum(1 for x in mine if x["predicted"] == "no_text"))
    out["per_class"] = per
    labels = list(types) + list(NOT_PREDICTED)
    out["confusion"] = {"labels": labels, "rows_are": "true type", "columns_are": "answer",
                        "matrix": confusion_matrix(y_true, y_pred, labels=labels).tolist() if n else []}
    return out


def locale_breakdown(records):
    rows = {}
    for loc in sorted({r.get("locale") or "unknown" for r in records}):
        mine = [r for r in records if (r.get("locale") or "unknown") == loc]
        ok = sum(1 for r in mine if r["predicted"] == r["truth"])
        un = sum(1 for r in mine if r["predicted"] in NOT_PREDICTED)
        rows[loc] = {"documents": len(mine), "correct": ok, "unresolved_or_no_text": un,
                     "accuracy": round(ok / len(mine), 4), "coverage": round(1 - un / len(mine), 4)}
    return rows


def error_analysis(records, per_class=5):
    out = {}
    for t in TYPES:
        bad = [r for r in records if r["truth"] == t and r["predicted"] != t]
        out[t] = {"errors": len(bad), "examples": [{k: r[k] for k in ("offset", "document_id", "predicted", "probability", "top",
                                                                   "ml_raw_top_type", "company", "locale", "snippet")}
                                                   for r in bad[:per_class]]}
    return out


def probability_summary(records):
    def stats(values):
        return ({"n": len(values), "min": round(min(values), 4), "median": round(float(np.median(values)), 4),
                 "max": round(max(values), 4)} if values else {"n": 0})
    return {"correct": stats([r["probability"] for r in records if r["predicted"] == r["truth"] and r["probability"] is not None]),
            "wrong": stats([r["probability"] for r in records if r["predicted"] not in (r["truth"], *NOT_PREDICTED) and r["probability"] is not None]),
            "unresolved (raw top probability)": stats([r["probability"] for r in records if r["predicted"] == "unresolved" and r["probability"] is not None]),
            "note": "Logistic Regression probabilities are not calibrated"}


def training_reference(bundle):
    """Training documents of the bundle with their text, from the temp cache (re-fetched if missing)."""
    report = M.load_report(bundle["directory"])
    docs = []
    for m in report["training_manifest"]:
        reading, _ = DA.CE.fetch_and_read(m["type"], "train", m["offset"], 0)
        docs.append({**m, "text": M.reading_text(reading) if reading else None})
    return report, docs


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join("" if c is None else str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def render_markdown(result):
    m, s = result["metrics"], result["sampling"]
    lines = [f"# Classifier evaluation: {METHOD_TITLES[result['method']]}", "", BANNER, "",
             f"- Split: **{s['split']}**; per class requested: {s['per_type']}; offset shift: {s['shift']}; offline: {s['offline']}",
             f"- Documents evaluated: **{m['evaluated']}** (not obtained from the source: {len(result['documents_not_obtained'])}); "
             f"document-set fingerprint `{result['document_set_sha256'][:16]}`",
             f"- Generated {result['created']} by `{result['command']}`", ""]
    for w in result.get("warnings", []):
        lines.append(f"> WARNING: {w}")
    if result.get("warnings"):
        lines.append("")
    if result["method"] == "ml":
        mi = result["model"]
        lines += [f"- Model `{mi['version']}`: features {mi['features']}, C={mi['C']}, confidence threshold **{mi['min_probability']}** "
                  f"(chosen on validation only; probabilities are not calibrated); trained on {mi['training_documents']} train documents.", ""]
    else:
        lines += ["- The rule vocabulary was written from train documents and later adjusted using validation and test errors, so these "
                  "results are NOT independent for the rules.", ""]
    lines += ["## Summary", "",
              md_table(["metric", "value"], [["Accuracy (correct / all evaluated)", m["accuracy"]], ["Coverage ((correct+wrong) / evaluated)", m["coverage"]],
                                             ["Selective accuracy (correct / answered)", m["selective_accuracy"]],
                                             ["Correct", m["correct"]], ["Wrong", m["wrong"]],
                                             ["Unresolved", f"{m['unresolved']} ({m['unresolved_rate']})"], ["No readable text", m["no_text"]],
                                             ["Macro precision / recall / F1", " / ".join(str(m["macro"][k]) for k in ("precision", "recall", "f1")) if m["macro"] else None],
                                             ["Weighted precision / recall / F1", " / ".join(str(m["weighted"][k]) for k in ("precision", "recall", "f1")) if m["weighted"] else None]]),
              "", "Unresolved and no-text documents stay in the denominator, are never counted as correct, and count as misses for recall.",
              f"Classes without any evaluated document (excluded from the averages): {', '.join(m['classes_without_support']) or 'none'}.", "",
              "## Classification report (every supported type)", "",
              md_table(["type", "precision", "recall", "F1", "support", "correct", "wrong", "unresolved", "no_text"],
                       [[t, v["precision"], v["recall"], v["f1"], v["support"], v["correct"], v["wrong"], v["unresolved"], v["no_text"]]
                        for t, v in m["per_class"].items()]), ""]
    c = m["confusion"]
    lines += ["## Confusion matrix (rows = true type, columns = answer)", "",
              md_table(["true \\ answer"] + [str(i + 1) for i in range(len(c["labels"]))],
                       [[c["labels"][i]] + [("" if v == 0 else v) for v in row] for i, row in enumerate(c["matrix"])]),
              "", "Columns: " + ", ".join(f"{i + 1}={l}" for i, l in enumerate(c["labels"])), ""]
    if result.get("by_locale"):
        lines += ["## By language of the document (generator metadata `locale`)", "",
                  md_table(["locale", "documents", "correct", "unresolved/no_text", "accuracy", "coverage"],
                           [[k, v["documents"], v["correct"], v["unresolved_or_no_text"], v["accuracy"], v["coverage"]] for k, v in result["by_locale"].items()]), ""]
    if result.get("probability_summary"):
        lines += ["## Top-class probability (uncalibrated)", "", "```", json.dumps(result["probability_summary"], indent=2), "```", ""]
    if result.get("audit"):
        lines += ["## Leakage audit against the training documents", "", "```", json.dumps(result["audit"], indent=2), "```", ""]
    lines += ["## Error analysis (up to 5 examples per class; wrong, unresolved or no_text)", ""]
    for t, e in result["error_analysis"].items():
        if not e["errors"]:
            continue
        lines += [f"### {t}: {e['errors']} not correct", ""]
        lines += [f"- offset {x['offset']}: answered **{x['predicted']}**" + (f" (p={x['probability']}, raw top {x['ml_raw_top_type']})" if x["probability"] is not None else "")
                  + f"; locale {x['locale']}; text: `{x['snippet']}`" for x in e["examples"]]
        lines.append("")
    if not any(e["errors"] for e in result["error_analysis"].values()):
        lines += ["No document was misclassified, unresolved or without text.", ""]
    if result["documents_not_obtained"]:
        lines += ["## Not obtained", "", "; ".join(f"{d['type']}/{d['offset']} ({d['reason']})" for d in result["documents_not_obtained"]), ""]
    lines += ["## Limits", ""] + [f"- {x}" for x in result["limits"]]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Evaluate one document-type classifier through the real Understanding pipeline.")
    parser.add_argument("--method", required=True, choices=("ml", "rules_baseline"))
    parser.add_argument("--split", default="test", choices=DA.SPLITS)
    parser.add_argument("--per-type", type=int, default=20)
    parser.add_argument("--shift", type=int, default=0)
    parser.add_argument("--pause", type=float, default=2.0)
    parser.add_argument("--offline", action="store_true", help="only documents already in the temp cache")
    parser.add_argument("--no-metadata", action="store_true", help="skip company/locale metadata (no per-language table, no company audit)")
    parser.add_argument("--skip-leakage-audit", action="store_true", help="skip the text/duplicate comparison with the training documents (ml only)")
    parser.add_argument("--allow-train-split", action="store_true", help="evaluate the ML model on its own training split (the result is then NOT a held-out result)")
    parser.add_argument("--models-dir", default=str(P.DEFAULT_MODELS_DIR))
    parser.add_argument("--out-dir", default=str(RESULTS))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    warnings = []
    if args.split == "train" and args.method == "ml" and not args.allow_train_split:
        sys.exit("STOP: the ML model was fitted on the train split; evaluating it there is not a held-out result. "
                 "Use --split test (final) or validation, or pass --allow-train-split to do it knowingly.")
    if args.split == "train":
        warnings.append("evaluated on the TRAIN split: NOT a held-out result" if args.method == "ml"
                        else "the train split is where the rule vocabulary was written: NOT a held-out result")
    if args.split == "validation":
        warnings.append("validation documents chose the ML confidence threshold: development data, not a final result" if args.method == "ml"
                        else "validation documents were used to adjust the rules: development data, not a final result")
    try:
        config = pipeline.load_config(type_method=args.method, models_dir=args.models_dir if args.method == "ml" else None)
    except RuntimeError as err:
        sys.exit(f"ERROR: {err}")

    print(f"Collecting {args.split} documents ({args.per_type} per class, shift {args.shift})...")
    docs, failed = DA.collect_documents(args.split, args.per_type, args.shift, args.pause, args.offline, not args.no_metadata)
    if not docs:
        sys.exit("STOP: no document was obtained, nothing to evaluate.")
    records = predict_documents(docs, config)
    metrics = compute_metrics(records)

    result = {"method": args.method, "created": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "command": "python ragab_nlp/evaluation/evaluate_classifier.py " + " ".join(sys.argv[1:]),
              "environment": {"python": platform.python_version()},
              "label_status": "SYNTHETIC DATASET RESULTS (template-generated dataset, generator labels)",
              "sampling": {"split": args.split, "per_type": args.per_type, "shift": args.shift, "offline": args.offline,
                           "rule": "evenly spaced row offsets per class; label = dataset config name (answer key only, never an input)"},
              "document_set_sha256": hashlib.sha256("\n".join(sorted(r["document_id"] for r in records)).encode()).hexdigest(),
              "documents": [{"document_id": r["document_id"], "type": r["truth"], "offset": r["offset"]} for r in records],
              "documents_not_obtained": failed, "metrics": metrics, "warnings": warnings,
              "by_locale": locale_breakdown(records) if not args.no_metadata else None,
              "error_analysis": error_analysis(records), "records": records,
              "limits": ["template-generated dataset; two title wordings per type; few companies per type in validation/test",
                         "labels are generator labels, not human-reviewed",
                         "only text-layer PDFs: nothing here measures OCR text or scanned documents",
                         "only the 13 dataset types are evaluated; types without a dataset sample (proforma invoice, L/C, B/L, ...) are untested",
                         "the sample is small per class; differences of a few documents are not meaningful"]}
    if args.method == "ml":
        bundle = config["type_resolver"].bundle
        report, train_docs = training_reference(bundle)
        result["model"] = {"version": bundle["version"], "features": bundle["policy"].get("features"), "C": bundle["policy"].get("C"),
                           "min_probability": bundle["min_probability"], "training_documents": report["training_data"]["documents_used"],
                           "trained_on_split": report["training_data"]["split"], "trained": report["created"]}
        result["probability_summary"] = probability_summary(records)
        seen = {m["document_id"] for m in report["training_manifest"]} | {m["document_id"] for m in report["validation_manifest"]}
        overlap_ids = sorted(r["document_id"] for r in records if r["document_id"] in seen)
        if not args.skip_leakage_audit:
            summary, _ = DA.audit_against_reference(train_docs, docs, bundle["vectorizer"])
            result["audit"] = {**summary, "evaluation_document_ids_also_in_training_or_validation_manifest": len(overlap_ids)}
        else:
            result["audit"] = {"skipped": True, "evaluation_document_ids_also_in_training_or_validation_manifest": len(overlap_ids)}
        if overlap_ids and args.split != "validation":
            warnings.append(f"{len(overlap_ids)} evaluation documents are also in the training/validation manifests: NOT held out")
        if result["audit"].get("evaluation_documents_sharing_a_company_with_reference"):
            warnings.append(f"{result['audit']['evaluation_documents_sharing_a_company_with_reference']} evaluation documents share a company with the training documents")

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f"{args.method}_{args.split}"
    (out_dir / f"{stem}.json").write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    (out_dir / f"{stem}.md").write_text(render_markdown(result), encoding="utf-8")
    c = metrics["confusion"]
    csv = [",".join(["true_type"] + c["labels"])] + [",".join([c["labels"][i]] + [str(v) for v in row]) for i, row in enumerate(c["matrix"])]
    (out_dir / f"{stem}_confusion.csv").write_text("\n".join(csv), encoding="utf-8")

    print(f"\n{METHOD_TITLES[args.method]} on {args.split}: {metrics['evaluated']} documents  (SYNTHETIC DATASET RESULTS)")
    print(f"  accuracy {metrics['accuracy']}  coverage {metrics['coverage']}  correct {metrics['correct']}  wrong {metrics['wrong']}  "
          f"unresolved {metrics['unresolved']}  no_text {metrics['no_text']}")
    if metrics["macro"]:
        print(f"  macro P/R/F1 {metrics['macro']['precision']}/{metrics['macro']['recall']}/{metrics['macro']['f1']}   weighted F1 {metrics['weighted']['f1']}")
    for w in warnings:
        print("  WARNING:", w)
    print(f"Wrote {out_dir / (stem + '.md')} (+ .json, _confusion.csv)")


if __name__ == "__main__":
    main()

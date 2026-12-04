"""Supplementary robustness check (analysis only, NOT used for tuning or model selection).

Question: what happens to each classifier when the document's title block is missing?
  * every title block (a block whose whole text equals a known document-title label from
    config/label_vocabulary.json) is removed from the Reading result of each evaluation document;
  * the rule-based classifier and the trained TF-IDF + Logistic Regression model (unchanged, trained on
    the TRAIN sample only) are run on that reduced document.
ML is evaluated under three views so the effect of the view itself is visible:
  (a) normal : the Reading page text, as used for training and in the main comparison
  (b) blocks : the Reading blocks joined in order, with titles (control for the change of view)
  (c) masked : the Reading blocks joined in order, WITHOUT title blocks

Only cached evaluation documents are used (no network). Nothing here changes any classifier.
Run:  python ragab_nlp/evaluation/title_masked_check.py
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
sys.path.insert(0, str(ROOT / "intake"))
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import classification_eval as CE  # noqa: E402
import label_matcher  # noqa: E402
import ml_classifier as M  # noqa: E402
import pipeline  # noqa: E402


def title_orders(page, index):
    return {m["block_order"] for m in label_matcher.match_labels(page, index)
            if m["kind"] == "document_title" and m["match"] == "block_exact"}


def blocks_text(page, drop=()):
    return "\n".join(b["text"] for b in page["blocks"] if b.get("type") == "text" and b["order"] not in drop)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--set", default="validation", choices=("validation",))
    parser.add_argument("--models-dir", default=str(ROOT / "understanding" / "classification" / "ml" / "artifacts" / "legacy_experiment"),
                        help="ML artifacts to analyse (default: the archived first experiment, which produced the documented result; "
                             "use understanding/classification/ml/artifacts/primary for the primary model)")
    parser.add_argument("--out", default=str(HERE / "results" / "title_masked_check.json"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    vectorizer, model = M.load_artifacts(args.models_dir)
    cfg = pipeline.load_config(type_method="rules_baseline")
    rows, no_title = [], 0
    for label in CE.TYPES:
        for f in sorted(CE.CACHE.glob(f"{args.set}__{label}__*.json")):
            reading = json.loads(f.read_text(encoding="utf-8"))
            pages = [p for p in reading["pages"] if p["status"] == "text_readable"]
            drops = {p["page_number"]: title_orders(p, cfg["index"]) for p in pages}
            if not any(drops.values()):
                no_title += 1
            masked = copy.deepcopy(reading)
            for p in masked["pages"]:
                p["blocks"] = [b for b in p["blocks"] if b["order"] not in drops.get(p["page_number"], ())]
            rule = pipeline.understand(masked, cfg)["type_resolution"]
            ml = {"normal": M.predict_texts(vectorizer, model, [M.reading_text(reading)])[0][0],
                  "blocks": M.predict_texts(vectorizer, model, ["\n".join(blocks_text(p) for p in pages)])[0][0],
                  "masked": M.predict_texts(vectorizer, model, ["\n".join(blocks_text(p, drops[p["page_number"]]) for p in pages)])[0][0]}
            rows.append({"truth": label, "file": f.name, "rule_masked": rule["detected_type"] or "unresolved", **{f"ml_{k}": v for k, v in ml.items()}})

    n = len(rows)
    def acc(key): return sum(1 for r in rows if r[key] == r["truth"])
    summary = {"documents": n, "documents_without_a_title_block_found": no_title,
               "rule_based_without_title": {"correct": acc("rule_masked"), "unresolved": sum(1 for r in rows if r["rule_masked"] == "unresolved"),
                                            "wrong": sum(1 for r in rows if r["rule_masked"] not in (r["truth"], "unresolved"))},
               "tfidf_logreg": {"a_normal_text": acc("ml_normal"), "b_blocks_with_title": acc("ml_blocks"), "c_blocks_without_title": acc("ml_masked")}}
    wrong_c = [(r["truth"], r["ml_masked"]) for r in rows if r["ml_masked"] != r["truth"]]
    by_type = {t: {"n": sum(1 for r in rows if r["truth"] == t), "ml_masked_correct": sum(1 for r in rows if r["truth"] == t and r["ml_masked"] == t)} for t in CE.TYPES}
    summary["tfidf_logreg_masked_errors"] = wrong_c
    summary["tfidf_logreg_masked_by_type"] = by_type
    Path(args.out).write_text(json.dumps({"summary": summary, "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(summary, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()

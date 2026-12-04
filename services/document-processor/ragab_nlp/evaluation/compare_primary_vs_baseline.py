"""Side-by-side comparison of the PRIMARY ML classifier and the EXPERIMENTAL rule-based baseline.

Reads the two result files written by evaluate_classifier.py (one per method) and refuses to compare them unless both
describe exactly the same documents of the same split. It computes nothing new: every number comes from those files.

Run (from the project root, after both evaluations):
    python ragab_nlp/evaluation/compare_primary_vs_baseline.py --split test

Writes evaluation/results/primary_classifier/comparison_<split>.md and .json.
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results" / "primary_classifier"
BANNER = ("**SYNTHETIC DATASET RESULTS.** Template-generated dataset, generator labels, text-layer PDFs only. Not real-world accuracy; "
          "nothing here measures OCR.")


class ComparisonRefused(Exception):
    pass


def load(path):
    path = Path(path)
    if not path.is_file():
        raise ComparisonRefused(f"{path} does not exist. Run evaluate_classifier.py for that method first.")
    return json.loads(path.read_text(encoding="utf-8"))


def check_same_documents(ml, rules):
    if ml["method"] != "ml" or rules["method"] != "rules_baseline":
        raise ComparisonRefused("expected an ml result and a rules_baseline result")
    if ml["sampling"]["split"] != rules["sampling"]["split"]:
        raise ComparisonRefused(f"different splits: {ml['sampling']['split']} vs {rules['sampling']['split']}")
    a = {d["document_id"] for d in ml["documents"]}
    b = {d["document_id"] for d in rules["documents"]}
    if a != b or ml["document_set_sha256"] != rules["document_set_sha256"]:
        raise ComparisonRefused(
            f"the two runs did not evaluate the same documents (ml {len(a)}, rules {len(b)}, only in ml {len(a - b)}, only in rules {len(b - a)}). "
            "Run both with identical --split, --per-type, --shift and --offline settings (and the same temp cache).")


def md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join("" if c is None else str(c) for c in row) + " |" for row in rows]
    return "\n".join(out)


def disagreements(ml, rules):
    by_id = {r["document_id"]: r for r in rules["records"]}
    out = []
    for r in ml["records"]:
        o = by_id[r["document_id"]]
        if r["predicted"] != o["predicted"]:
            out.append({"document_id": r["document_id"], "truth": r["truth"], "offset": r["offset"], "ml": r["predicted"],
                        "ml_probability": r["probability"], "rules_baseline": o["predicted"]})
    return out


def build(ml, rules):
    check_same_documents(ml, rules)
    a, b = ml["metrics"], rules["metrics"]
    dis = disagreements(ml, rules)
    return {"created": datetime.now(timezone.utc).isoformat(timespec="seconds"), "split": ml["sampling"]["split"],
            "documents": a["evaluated"], "document_set_sha256": ml["document_set_sha256"],
            "label_status": "SYNTHETIC DATASET RESULTS", "ml": a, "rules_baseline": b, "disagreements": dis,
            "model": ml.get("model"), "warnings": {"ml": ml.get("warnings", []), "rules_baseline": rules.get("warnings", [])}}


def render(cmp, ml, rules):
    a, b = cmp["ml"], cmp["rules_baseline"]

    def pick(m, key, sub=None):
        return (m[key][sub] if m.get(key) else None) if sub else m.get(key)

    rows = [("Accuracy", "accuracy", None), ("Macro Precision", "macro", "precision"), ("Macro Recall", "macro", "recall"),
            ("Macro F1", "macro", "f1"), ("Weighted F1", "weighted", "f1"), ("Evaluated Documents", "evaluated", None),
            ("Coverage", "coverage", None), ("Unresolved", "unresolved", None), ("Wrong (answered, incorrect)", "wrong", None),
            ("Correct", "correct", None), ("No readable text", "no_text", None), ("Selective accuracy (correct / answered)", "selective_accuracy", None)]
    lines = [f"# ML (primary) vs rule-based (experimental baseline): split `{cmp['split']}`", "", BANNER, "",
             f"Same {cmp['documents']} documents for both (fingerprint `{cmp['document_set_sha256'][:16]}`). Generated {cmp['created']}.", ""]
    for who, w in cmp["warnings"].items():
        lines += [f"> WARNING ({who}): {x}" for x in w]
    lines += ["", "The rule vocabulary was adjusted using validation and test errors, so its test result is NOT independent; the ML model never "
              "saw validation-for-training or test documents (validation only chose its threshold).", "",
              md_table(["Metric", "ML: TF-IDF + Logistic Regression", "Rule-Based"],
                       [[name, pick(a, k, s), pick(b, k, s)] for name, k, s in rows]), "",
              "Unresolved and no-text documents stay in the denominator and are never counted as correct (they lower recall).", "",
              "## Per class: precision / recall / F1 / support", "",
              md_table(["type", "support", "ML P", "ML R", "ML F1", "Rules P", "Rules R", "Rules F1", "ML unresolved", "Rules unresolved"],
                       [[t, a["per_class"][t]["support"], a["per_class"][t]["precision"], a["per_class"][t]["recall"], a["per_class"][t]["f1"],
                         b["per_class"][t]["precision"], b["per_class"][t]["recall"], b["per_class"][t]["f1"],
                         a["per_class"][t]["unresolved"], b["per_class"][t]["unresolved"]] for t in a["per_class"]]), ""]
    for title, m in (("ML (primary)", a), ("Rule-based (baseline)", b)):
        c = m["confusion"]
        lines += [f"## Confusion matrix: {title} (rows = true type, columns = answer)", "",
                  md_table(["true \\ answer"] + [str(i + 1) for i in range(len(c["labels"]))],
                           [[c["labels"][i]] + [("" if v == 0 else v) for v in row] for i, row in enumerate(c["matrix"])]),
                  "", "Columns: " + ", ".join(f"{i + 1}={l}" for i, l in enumerate(c["labels"])), ""]
    lines += [f"## Documents where the two disagree ({len(cmp['disagreements'])})", ""]
    if cmp["disagreements"]:
        lines.append(md_table(["document", "true type", "offset", "ML", "ML probability", "Rules"],
                              [[d["document_id"], d["truth"], d["offset"], d["ml"], d["ml_probability"], d["rules_baseline"]] for d in cmp["disagreements"][:60]]))
        if len(cmp["disagreements"]) > 60:
            lines.append(f"\n(first 60 of {len(cmp['disagreements'])} shown; all are in the JSON file)")
    else:
        lines.append("None: both gave the same answer on every document.")
    lines += ["", "## How to read this", "",
              "- If both are at or near 1.0, the task is easy on this dataset (template-generated, two title wordings per type); the "
              "numbers cannot rank the two methods and say little about real documents.",
              "- Coverage is reported separately from accuracy: a method can look accurate by abstaining often.",
              "- Per-language results (ML file) show whether the validation-chosen threshold transfers to documents in another language."]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Compare the primary ML classifier with the experimental rule baseline.")
    parser.add_argument("--split", default="test", choices=("validation", "test", "train"))
    parser.add_argument("--results-dir", default=str(RESULTS))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    d = Path(args.results_dir)
    try:
        ml, rules = load(d / f"ml_{args.split}.json"), load(d / f"rules_baseline_{args.split}.json")
        cmp = build(ml, rules)
    except ComparisonRefused as err:
        sys.exit(f"REFUSED: {err}")
    (d / f"comparison_{args.split}.json").write_text(json.dumps(cmp, indent=2, ensure_ascii=False), encoding="utf-8")
    text = render(cmp, ml, rules)
    (d / f"comparison_{args.split}.md").write_text(text, encoding="utf-8")
    print(text.split("## Per class")[0])
    print(f"Wrote {d / ('comparison_' + args.split + '.md')} (+ .json)")


if __name__ == "__main__":
    main()

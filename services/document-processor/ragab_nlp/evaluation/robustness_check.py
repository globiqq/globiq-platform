"""Robustness of the CURRENT (frozen) rule-based classifier on real cached documents (Phase 1.1). Analysis only.

Every distinct cached evaluation document (Reading results already in the OS temp cache; no network) is run under
conditions that stress the rules. Nothing is tuned; no rule, vocabulary or threshold is changed.

  normal          the document as read (control)
  titles_masked   every title block (a block that equals a known title label) is removed
  anchors_removed the anchors of the document's OWN type are removed from the rule set (the type is "not configured");
                  the answer must not be a neighbouring type
  wrong_declared  a deliberately WRONG declared type is passed in; the detected type must not change and the
                  conflict must be recorded
  correct_declared the true type is passed in; the check must say "agrees"
  page1_removed   (documents with 2+ readable pages) page 1 is removed, as if the document started at page 2

The dataset config name (the true type) is used only to score. It is never passed to the classifier except in the two
declared-type conditions, where that is the point of the test.

Run (from the project root):  python ragab_nlp/evaluation/robustness_check.py
Output: ragab_nlp/evaluation/results/robustness_check.json and robustness_check.md
"""
import sys

sys.dont_write_bytecode = True

import collections
import copy
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "intake"))
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import classification_eval as CE  # noqa: E402
import label_matcher  # noqa: E402
import pipeline  # noqa: E402

RESULTS = HERE / "results"


def title_block_orders(page, index):
    return {m["block_order"] for m in label_matcher.match_labels(page, index)
            if m["kind"] == "document_title" and m["match"] == "block_exact"}


def answer(res):
    if res["status"] != "understood":
        return "no_text"
    return res["type_resolution"]["detected_type"] or "unresolved"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = pipeline.load_config(type_method="rules_baseline")
    docs, seen = [], set()
    for f in sorted(CE.CACHE.glob("*.json")):
        split, label, offset = f.stem.split("__")
        reading = json.loads(f.read_text(encoding="utf-8"))
        if reading["document_id"] in seen:
            continue
        seen.add(reading["document_id"])
        docs.append((label, split, int(offset), reading))

    rows = collections.defaultdict(lambda: collections.Counter())
    problems = collections.defaultdict(list)
    for label, split, offset, reading in docs:
        text_pages = [p for p in reading["pages"] if p["status"] == "text_readable"]
        base = answer(pipeline.understand(reading, cfg))
        rows["normal"][("right" if base == label else "unresolved" if base == "unresolved" else "wrong")] += 1

        masked = copy.deepcopy(reading)
        for p in masked["pages"]:
            drop = title_block_orders(p, cfg["index"]) if p["status"] == "text_readable" else set()
            p["blocks"] = [b for b in p["blocks"] if b["order"] not in drop]
        a = answer(pipeline.understand(masked, cfg))
        rows["titles_masked"][("unresolved" if a == "unresolved" else "right" if a == label else "wrong")] += 1
        if a not in ("unresolved",):
            problems["titles_masked"].append((label, split, offset, a))

        altered = copy.deepcopy(cfg)
        altered["anchors"]["types"].pop(label, None)
        a = answer(pipeline.understand(reading, altered))
        rows["anchors_removed"][("unresolved" if a == "unresolved" else "wrong_neighbour")] += 1
        if a != "unresolved":
            problems["anchors_removed"].append((label, split, offset, a))

        wrong_type = CE.TYPES[(CE.TYPES.index(label) + 1) % len(CE.TYPES)]
        r = pipeline.understand(reading, cfg, declared_type=wrong_type)["type_resolution"]
        if r is not None:
            unchanged = (r["detected_type"] or "unresolved") == base
            expected = "not_verified" if base == "unresolved" else ("agrees" if base == wrong_type else "conflict")
            rows["wrong_declared"]["detected type unchanged" if unchanged else "detected type CHANGED"] += 1
            rows["wrong_declared"]["declared-type check as expected" if r["declared_type"]["check"] == expected
                                   else "declared-type check NOT as expected"] += 1

        r = pipeline.understand(reading, cfg, declared_type=label)["type_resolution"]
        if base == label:
            rows["correct_declared"][r["declared_type"]["check"]] += 1

        if len(text_pages) >= 2:
            cut = copy.deepcopy(reading)
            cut["pages"] = [p for p in cut["pages"] if p["page_number"] != 1]
            a = answer(pipeline.understand(cut, cfg))
            rows["page1_removed"][("right" if a == label else "unresolved" if a == "unresolved" else "wrong")] += 1
            if a not in ("unresolved", label):
                problems["page1_removed"].append((label, split, offset, a))

    report = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "documents": len(docs),
              "rules_changed": False, "conditions": {k: dict(v) for k, v in rows.items()},
              "wrong_answers_listed": {k: v for k, v in problems.items()},
              "interpretation": {
                  "titles_masked": "expected: all unresolved (the rules rely on the title)",
                  "anchors_removed": "expected: all unresolved; any 'wrong_neighbour' means the rules forced another type",
                  "wrong_declared": "expected: detected type unchanged and conflict recorded for every document",
                  "page1_removed": "documents whose title is only on page 1 become unresolved; 'wrong' must be 0"}}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "robustness_check.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# Robustness check (frozen rules, {len(docs)} distinct cached documents)", "", "| condition | outcome counts |", "|---|---|"]
    lines += [f"| {k} | {json.dumps(v)} |" for k, v in report["conditions"].items()]
    lines += ["", "Wrong answers listed: " + (json.dumps(report["wrong_answers_listed"]) if report["wrong_answers_listed"] else "none"), ""]
    (RESULTS / "robustness_check.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

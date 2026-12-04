"""Do the supporting-label weights improve the rule-based results? (Phase 1.1, analysis only)

Compares the CURRENT anchors (A: title + supporting labels) with a copy that has NO supporting labels (B: titles only)
on every distinct cached document (no network). Nothing is changed in the real configuration.

Scenarios
  normal        the document as read
  title_inline  SYNTHETIC transform of the real document: the title block is merged with the block that follows it, so the
                title is only one LINE of a larger block (score 0.5 < min_score 0.6). This is the only situation in which
                supporting labels can matter: 0.5 + a supporting weight can reach 0.6. It tests whether they help there.
Measured: right / wrong / unresolved for A and B, how often a supporting label changed a score, and score margins.

Run (from the project root):  python ragab_nlp/evaluation/supporting_weights_check.py
Output: ragab_nlp/evaluation/results/supporting_weights_check.json and .md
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


def outcome(res, label):
    if res["status"] != "understood":
        return "no_text"
    d = res["type_resolution"]["detected_type"]
    return "right" if d == label else ("unresolved" if d is None else "wrong")


def merge_title_into_next_block(reading, index):
    """Synthetic: append the next block's text to the title block (title becomes a line of a bigger block)."""
    out, changed = copy.deepcopy(reading), False
    for p in out["pages"]:
        if p["status"] != "text_readable":
            continue
        titles = {m["block_order"] for m in label_matcher.match_labels(p, index) if m["kind"] == "document_title" and m["match"] == "block_exact"}
        blocks = [b for b in p["blocks"] if b.get("type") == "text"]
        for i, b in enumerate(blocks[:-1]):
            if b["order"] in titles and not changed:
                nxt = blocks[i + 1]
                b["text"] = b["text"].rstrip("\n") + "\n" + nxt["text"]
                p["blocks"] = [x for x in p["blocks"] if x is not nxt]
                changed = True
    return out if changed else None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = pipeline.load_config(type_method="rules_baseline")
    titles_only = copy.deepcopy(cfg)
    for spec in titles_only["anchors"]["types"].values():
        spec["supporting_labels"] = {}
    docs, seen = [], set()
    for f in sorted(CE.CACHE.glob("*.json")):
        _, label, _ = f.stem.split("__")
        reading = json.loads(f.read_text(encoding="utf-8"))
        if reading["document_id"] not in seen:
            seen.add(reading["document_id"])
            docs.append((label, reading))

    stats = {"normal": {"A": collections.Counter(), "B": collections.Counter()},
             "title_inline": {"A": collections.Counter(), "B": collections.Counter()}}
    score_changed = decision_depends = 0
    margins_a, margins_b = [], []
    inline_docs = 0
    for label, reading in docs:
        ra, rb = pipeline.understand(reading, cfg), pipeline.understand(reading, titles_only)
        stats["normal"]["A"][outcome(ra, label)] += 1
        stats["normal"]["B"][outcome(rb, label)] += 1
        if ra["status"] == "understood":
            ca, cb = ra["type_resolution"]["candidates"], rb["type_resolution"]["candidates"]
            if ca and cb and ca[0]["score"] != cb[0]["score"]:
                score_changed += 1
            if outcome(ra, label) != outcome(rb, label):
                decision_depends += 1
            if len(ca) > 1:
                margins_a.append(ca[0]["score"] - ca[1]["score"])
            if len(cb) > 1:
                margins_b.append(cb[0]["score"] - cb[1]["score"])
        merged = merge_title_into_next_block(reading, cfg["index"])
        if merged is not None:
            inline_docs += 1
            stats["title_inline"]["A"][outcome(pipeline.understand(merged, cfg), label)] += 1
            stats["title_inline"]["B"][outcome(pipeline.understand(merged, titles_only), label)] += 1

    avg = lambda xs: round(sum(xs) / len(xs), 3) if xs else None
    report = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "documents": len(docs),
              "real_configuration_changed": False,
              "normal": {k: dict(v) for k, v in stats["normal"].items()},
              "documents_where_a_supporting_label_changed_the_top_score": score_changed,
              "documents_where_the_decision_depends_on_supporting_labels": decision_depends,
              "mean_margin_top_vs_second": {"A_with_supporting": avg(margins_a), "B_titles_only": avg(margins_b),
                                            "docs_with_a_runner_up_A": len(margins_a), "docs_with_a_runner_up_B": len(margins_b)},
              "title_inline_synthetic": {"documents_transformed": inline_docs, **{k: dict(v) for k, v in stats["title_inline"].items()}},
              "reading": "A = current anchors; B = same anchors without supporting labels."}
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "supporting_weights_check.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# Supporting-label check ({len(docs)} distinct cached documents, no configuration changed)", "",
             "| scenario | A: titles + supporting | B: titles only |", "|---|---|---|",
             f"| normal | {json.dumps(report['normal']['A'])} | {json.dumps(report['normal']['B'])} |",
             f"| title inline (synthetic, {inline_docs} docs) | {json.dumps(report['title_inline_synthetic']['A'])} | {json.dumps(report['title_inline_synthetic']['B'])} |", "",
             f"- Documents where a supporting label changed the top score: {score_changed}",
             f"- Documents where the decision depends on supporting labels (normal scenario): {decision_depends}",
             f"- Mean margin top vs runner-up: A {report['mean_margin_top_vs_second']['A_with_supporting']} "
             f"({len(margins_a)} docs with a runner-up), B {report['mean_margin_top_vs_second']['B_titles_only']} ({len(margins_b)})", ""]
    (RESULTS / "supporting_weights_check.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

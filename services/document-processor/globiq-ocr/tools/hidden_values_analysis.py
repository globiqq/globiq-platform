"""SYNTHETIC analysis (not real-world evidence): what happened to values a person could not read.

Uses a self-check dataset (python -m globiq_ocr.realworld selfcheck ...). For every critical value annotated
'unreadable' (under a stamp or cut by a crop) where OCR returned text, compares that text with the value the generator
printed, and counts what two candidate review rules would have sent to review. Analysis only: no rule is implemented.

    python tools/hidden_values_analysis.py eval/selfcheck_final_dev eval/ocr [RUN_ID]
"""
import collections
import json
import sys
from pathlib import Path


def main(root: Path, src: Path, run_id: str = "synthetic-responses") -> dict:
    e = json.loads((root / "runs" / run_id / "results" / "evaluation.json").read_text(encoding="utf-8"))
    mp = {m["doc_id"]: m for m in json.loads((root / "synthetic_mapping.json").read_text(encoding="utf-8"))}
    man = {m["document_id"]: m for m in json.loads((src / "manifest.json").read_text(encoding="utf-8"))}
    pages = {d["doc_id"]: {p["page"]: (p["width"], p["height"]) for p in d["pages"]}
             for d in json.loads((root / "dataset.json").read_text(encoding="utf-8"))["documents"]}
    hidden, rules, examples = collections.Counter(), collections.Counter(), []
    for d in e["documents"]:
        m = man[mp[d["doc_id"]]["synthetic_id"]]
        base = json.loads((src / "_base" / f"{m['doc_type']}_f{m['family']}_s{m['seed']}.truth.json")
                          .read_text(encoding="utf-8"))
        for v in d["values"]:
            if not v["critical"] or v["status"] not in ("visible", "unreadable"):
                continue
            if v["status"] == "unreadable" and v["got"] is not None:
                printed = base["fields"][v["key"]]["raw_text"]
                g, p = v["got"].replace(",", ""), printed.replace(",", "")
                kind = ("complete" if v["got"] == printed else
                        "same digits, other separators" if g == p else
                        "truncated" if p.startswith(g.rstrip(".")) else "other")
                hidden[(v["decision"], kind)] += 1
                if v["decision"] == "accepted":
                    examples.append({"condition": m["condition"], "value": v["key"], "printed": printed,
                                     "ocr": v["got"], "kind": kind})
            if v["decision"] != "accepted":
                continue
            w, h = pages[d["doc_id"]][v["page"]]
            b = v["block_bbox"]
            edge = bool(b) and (b[0] <= 0.01 * w or b[1] <= 0.01 * h or b[2] >= 0.99 * w or b[3] >= 0.99 * h)
            wrong = v["status"] == "unreadable" or not (v["correct"] or v.get("equivalent"))
            if "cropped_edge" in v["page_flags"] and edge:
                rules[("value touching the image edge on a page flagged cropped_edge", wrong)] += 1
            if "occluded" in v["page_flags"]:
                rules[("any value on a page flagged occluded", wrong)] += 1
    return {"hidden_with_ocr_text": {f"{k[0]} / {k[1]}": n for k, n in sorted(hidden.items())},
            "accepted_values_a_rule_would_send_to_review": {f"{k[0]} / {'wrong or unverifiable' if k[1] else 'correct'}": n
                                                           for k, n in sorted(rules.items())},
            "accepted_examples": examples}


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1]), Path(sys.argv[2]), *sys.argv[3:]), indent=1, ensure_ascii=False))

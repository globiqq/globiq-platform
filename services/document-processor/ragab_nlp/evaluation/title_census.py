"""Title census (Phase 1.1): which title wordings really occur, per document type? RECORDS FINDINGS ONLY.

For every dataset class it gathers up to --target distinct documents spread over the train, validation and
test splits (documents already in the temp cache are reused; the rest are fetched one by one through Intake,
within a time budget because the datasets-server rate-limits). Every document is run through the CURRENT
rule-based Understanding pipeline and the census records:
  * which title wording matched (and in which language), in what block position;
  * documents that were not resolved or were resolved to another type, with the short blocks of their title
    region, so a person can judge whether the vocabulary or the rules are missing something;
  * whether a title looks split across two adjacent blocks (a pattern the rules cannot match).
NO rule, vocabulary or threshold is changed by this script; the dataset config name is read only to say
whether the answer agrees with the dataset label.

Run (from the project root):
    python ragab_nlp/evaluation/title_census.py --target 100 --max-minutes 90
    python ragab_nlp/evaluation/title_census.py --offline          # only cached documents
Outputs: ragab_nlp/evaluation/results/title_census.json and title_census.md (new files).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import collections
import json
import time
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "intake"))
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import classification_eval as CE  # noqa: E402  (fetch/cache helpers only)
import label_matcher  # noqa: E402
import matching_view  # noqa: E402
import pipeline  # noqa: E402
import zone_detector  # noqa: E402

RESULTS = HERE / "results"
SPLITS = ("train", "validation", "test")


def cached_docs(label):
    out = []
    for f in CE.CACHE.glob(f"*__{label}__*.json"):
        split, _, off = f.stem.split("__")
        out.append((split, int(off)))
    return out


def candidate_offsets(label, need, have, totals):
    """Evenly spread, half-step offsets over the three splits (train 50%, validation 25%, test 25%), skipping cached ones."""
    wanted = {"validation": need // 4, "test": need // 4}
    wanted["train"] = need - wanted["validation"] - wanted["test"]
    plan = []
    for split in ("train", "validation", "test"):
        total = totals.get((label, split)) or 0
        k, m, taken = wanted[split], max(wanted[split] * 3, 1), 0
        for i in range(m if total else 0):
            if taken >= k:
                break
            off = min(int((i + 0.5) * total / m), total - 1)
            if (split, off) in have or (split, off) in plan:
                continue
            plan.append((split, off))
            taken += 1
    return plan


def short_blocks(page):
    zones = {e["block_order"]: e for e in zone_detector.detect_zones([page])[page["page_number"]]}
    out = []
    for b in page["blocks"]:
        e = zones.get(b["order"])
        if b.get("type") == "text" and e and e["title_region"] and len(b["text"].split()) <= 6:
            out.append({"order": b["order"], "y_ratio": round(b["bbox"][1] / page["height"], 3), "text": " / ".join(b["text"].split("\n")).strip()})
    return out


def split_title(page, index):
    """A known title obtained only by joining 2 or 3 adjacent short blocks of the title region (None if not found)."""
    blocks = [b for b in page["blocks"] if b.get("type") == "text"]
    for i in range(len(blocks)):
        for n in (2, 3):
            chunk = blocks[i:i + n]
            if len(chunk) < n or any(len(b["text"].split()) > 3 for b in chunk):
                continue
            joined = matching_view.fold(" ".join(b["text"] for b in chunk))
            hits = [lid for lid, kind, _ in index.get(joined, []) if kind == "document_title"]
            if hits:
                return {"label_id": hits[0], "blocks": [b["order"] for b in chunk], "texts": [b["text"].strip() for b in chunk]}
    return None


def analyse(label, split, offset, reading, cfg):
    res = pipeline.understand(reading, cfg, declared_type=None)
    rec = {"type": label, "split": split, "offset": offset, "document_id": reading.get("document_id"),
           "pages": reading.get("page_count"), "status": res["status"]}
    if res["status"] != "understood":
        rec.update(answer="no_text", agrees=False)
        return rec
    tr = res["type_resolution"]
    answer = tr["detected_type"] or "unresolved"
    rec.update(answer=answer, agrees=(answer == label), top=[(c["type"], c["score"]) for c in tr["candidates"][:3]],
               language_hint=res["language"]["hint"])
    titles = [e for e in (tr["candidates"][0]["evidence"] if tr["candidates"] else []) if e["role"] == "title"]
    rec["title_matches"] = [{"label_id": e["label_id"], "match": e["match"], "page": e["page_number"], "quote": e["quote"].strip()} for e in titles]
    if titles:
        page = next(p for p in reading["pages"] if p["page_number"] == titles[0]["page_number"])
        blk = next(b for b in page["blocks"] if b["order"] == titles[0]["block_order"])
        rec["title_y_ratio"] = round(blk["bbox"][1] / page["height"], 3)
    if not rec["agrees"]:
        first = next((p for p in reading["pages"] if p["status"] == "text_readable"), None)
        if first:
            rec["title_region_short_blocks"] = short_blocks(first)[:10]
            rec["title_split_across_blocks"] = split_title(first, cfg["index"])
    return rec


def build_report(records, target, achieved_note):
    per = {}
    for t in CE.TYPES:
        mine = [r for r in records if r["type"] == t]
        wordings = collections.Counter((matching_view.fold(m["quote"]), cfg_lang(m["label_id"], m["quote"]), m["match"])
                                       for r in mine for m in r.get("title_matches", []))
        ys = [r["title_y_ratio"] for r in mine if "title_y_ratio" in r]
        fails = [r for r in mine if not r["agrees"]]
        per[t] = {"documents": len(mine), "by_split": dict(collections.Counter(r["split"] for r in mine)),
                  "language_hints": dict(collections.Counter(r.get("language_hint", "n/a") for r in mine)),
                  "title_wordings": [{"folded_text": k[0], "language": k[1], "match": k[2], "documents": v} for k, v in wordings.most_common()],
                  "title_y_ratio_range": [min(ys), max(ys)] if ys else None,
                  "answers": dict(collections.Counter(r["answer"] for r in mine)),
                  "not_agreeing": len(fails),
                  "not_agreeing_details": [{k: r.get(k) for k in ("split", "offset", "answer", "top", "title_region_short_blocks", "title_split_across_blocks")} for r in fails[:15]]}
    return {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "target_per_type": target,
            "note": achieved_note, "rules_changed_by_this_script": False, "documents": len(records), "per_type": per}


_LANG = {}


def cfg_lang(label_id, quote):
    return _LANG.get((label_id, matching_view.fold(quote)), "?")


def markdown(rep):
    lines = ["# Title census", "", f"Generated {rep['generated']}. Target {rep['target_per_type']} distinct documents per class, spread over train/validation/test. {rep['note']}",
             "No rule, vocabulary or threshold was changed by the census; findings only.", "",
             "| type | docs | train/val/test | title wordings found (documents) | title y/h range | answers | not agreeing |", "|---|---|---|---|---|---|---|"]
    for t, p in rep["per_type"].items():
        bs = p["by_split"]
        words = "; ".join(f"`{w['folded_text']}` ({w['language']}, {w['match']}): {w['documents']}" for w in p["title_wordings"]) or "none"
        rng = f"{p['title_y_ratio_range'][0]:.2f}–{p['title_y_ratio_range'][1]:.2f}" if p["title_y_ratio_range"] else "n/a"
        lines.append(f"| {t} | {p['documents']} | {bs.get('train', 0)}/{bs.get('validation', 0)}/{bs.get('test', 0)} | {words} | {rng} | {json.dumps(p['answers'])} | {p['not_agreeing']} |")
    lines += ["", "## Documents whose answer did not agree with the dataset label", ""]
    any_fail = False
    for t, p in rep["per_type"].items():
        for d in p["not_agreeing_details"]:
            any_fail = True
            lines.append(f"- **{t}** {d['split']}/{d['offset']}: answer `{d['answer']}`, candidates {d['top']}; title-region short blocks: {d['title_region_short_blocks']}; "
                         f"title split across blocks: {d['title_split_across_blocks']}")
    if not any_fail:
        lines.append("None.")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description="Title census over distributed samples (findings only).")
    parser.add_argument("--target", type=int, default=100)
    parser.add_argument("--max-minutes", type=float, default=90)
    parser.add_argument("--pause", type=float, default=1.0)
    parser.add_argument("--offline", action="store_true")
    parser.add_argument("--out", default=str(RESULTS / "title_census"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    cfg = pipeline.load_config(type_method="rules_baseline")
    for l in cfg["vocabulary"]["labels"]:
        for lang, texts in l["texts"].items():
            for t in texts:
                _LANG[(l["id"], matching_view.fold(t))] = lang
    deadline = time.time() + args.max_minutes * 60
    totals, records, seen = {}, [], set()
    for label in CE.TYPES:
        have = {(s, o) for s, o in cached_docs(label)}
        todo = sorted(have)
        if not args.offline and len({d for d in have}) < args.target:
            for split in SPLITS:
                totals[(label, split)] = CE.total_rows(label, split)
            todo += candidate_offsets(label, args.target - len(have), have, totals)
        got = 0
        for split, offset in todo:
            if got >= args.target:
                break
            if (split, offset) not in have and time.time() > deadline:
                continue
            reading, intake = CE.fetch_and_read(label, split, offset, args.pause) if (split, offset) in have or not args.offline else (None, None)
            if reading is None or reading.get("document_id") in seen:
                continue
            seen.add(reading["document_id"])
            records.append(analyse(label, split, offset, reading, cfg))
            got += 1
        print(f"  {label:<24} {got:>3} documents ({sum(1 for r in records if r['type'] == label and not r['agrees'])} not agreeing)", flush=True)
    note = ("Time budget reached before every class got its target; see per-class counts." if time.time() > deadline
            else "Every class got what the data and the time budget allowed.")
    rep = build_report(records, args.target, note)
    RESULTS.mkdir(parents=True, exist_ok=True)
    Path(str(args.out) + ".json").write_text(json.dumps({"report": rep, "records": records}, indent=1, ensure_ascii=False), encoding="utf-8")
    Path(str(args.out) + ".md").write_text(markdown(rep), encoding="utf-8")
    print(markdown(rep))


if __name__ == "__main__":
    main()

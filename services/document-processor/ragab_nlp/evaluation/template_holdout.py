"""Track A (Phase 1.1): can a genuine TEMPLATE-LEVEL holdout be built from the dataset's own metadata?

The dataset rows carry generator metadata (company, layout, theme, variant, locale). This script
  1. enumerates the template keys (company, layout, theme, variant) present in the TRAIN split of every class, by sampling
     metadata windows (rows only; no PDFs);
  2. fetches the metadata of the TRAIN documents that were used while the rule-based classifier was being written
     (RULE_DEVELOPMENT_TRAIN_OFFSETS below: the "development set");
  3. keeps only train documents whose company AND template key never occur in the development set (the holdout), verified
     from the metadata of the very same rows;
  4. evaluates the FROZEN rule-based classifier on that holdout (it changes nothing).

What this can and cannot establish (stated in every output):
  * It establishes template/company independence from the documents used to WRITE the rules, verified from metadata.
  * It does NOT establish wording independence: the French/English title wordings are shared by all companies, and some
    wording was added after seeing validation/test errors (see config/label_vocabulary.json). A holdout company can
    therefore still benefit from wording learned elsewhere.
  * Validation and test documents are excluded entirely: rules were tuned on their errors.
The metadata columns are never given to the classifier; the dataset config name is used only to score.

Run (from the project root; needs network):
    python ragab_nlp/evaluation/template_holdout.py --per-type 10
Outputs: ragab_nlp/evaluation/results/template_holdout.json and .md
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
import classification_eval as CE  # noqa: E402
import intake_stage as I  # noqa: E402
import pipeline  # noqa: E402

RESULTS = HERE / "results"
META = ("company", "layout", "theme", "variant", "locale")

# TRAIN-split row offsets of the documents read while the rules were first written (the Phase 1 development dump).
# Validation/test documents are excluded wholesale, so they are not listed.
STD = [0, 1, 2, 300, 4000]
RULE_DEVELOPMENT_TRAIN_OFFSETS = {
    "account_statement": [0, 1, 2, 300, 500], "credit_note": STD, "employment_certificate": [0, 1, 2, 100, 200],
    "goods_received_note": [0, 1, 2, 300], "inventory_report": [0, 1, 2, 10, 20], "invoice": STD, "packing_slip": STD,
    "payslip": [0, 1, 2, 100, 200], "purchase_order": STD, "quote": STD, "receipt": STD, "shipping_order": STD, "work_order": STD}


META_CACHE = CE.CACHE.parent / "ragab_nlp_meta_cache"   # metadata windows are cached so a re-run (or a crash) costs nothing
FAILED_WINDOWS = []


def window(label, offset, length):
    """Metadata of `length` consecutive TRAIN rows. A window that keeps failing is recorded and skipped, never fatal."""
    f = META_CACHE / f"train__{label}__{offset}__{length}.json"
    if f.exists():
        cached = json.loads(f.read_text(encoding="utf-8"))
        return [(o, m) for o, m in cached["rows"]], cached["total"]
    for attempt in range(5):
        try:
            data = I.api_get(f"{I.BASE}/rows", {"dataset": I.DATASET, "config": label, "split": "train", "offset": offset, "length": length})
            break
        except I.IntakeError as err:
            if attempt == 4:
                FAILED_WINDOWS.append({"type": label, "offset": offset, "length": length, "error": err.code})
                return [], None
            time.sleep(30)
    rows = [(offset + i, {k: x["row"].get(k) for k in META}) for i, x in enumerate(data.get("rows", []))]
    META_CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"rows": rows, "total": data.get("num_rows_total")}), encoding="utf-8")
    return rows, data.get("num_rows_total")


def key(meta):
    return (meta["company"], meta["layout"], meta["theme"], meta["variant"])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--per-type", type=int, default=10, help="holdout documents per class")
    parser.add_argument("--windows", type=int, default=15, help="metadata windows per class")
    parser.add_argument("--window-length", type=int, default=20)
    parser.add_argument("--pause", type=float, default=1.0)
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    cfg = pipeline.load_config(type_method="rules_baseline")

    report = {"generated": datetime.now(timezone.utc).isoformat(timespec="seconds"), "per_type": {}, "rules_changed": False,
              "independence": "template/company level only, verified from metadata; NOT wording level; validation/test excluded"}
    records = []
    for label in CE.TYPES:
        # 1. template keys visible in the train split (sampled windows)
        rows = {}
        total = window(label, 0, 1)[1]
        if not total:
            report["per_type"][label] = {"error": "could not get the number of train rows; class skipped"}
            continue
        step = max(total // args.windows, 1)
        for w in range(args.windows):
            off = min(w * step, max(total - args.window_length, 0))
            got, _ = window(label, off, args.window_length)
            rows.update({o: m for o, m in got})
            time.sleep(0.3)
        # 2. development documents' metadata
        dev = {}
        for off in RULE_DEVELOPMENT_TRAIN_OFFSETS[label]:
            got, _ = window(label, off, 1)  # one-row window: cached and retried like the others
            if got:
                dev[off] = got[0][1]
            time.sleep(0.3)
        dev_companies = {m["company"] for m in dev.values()}
        dev_keys = {key(m) for m in dev.values()}
        # 3. holdout candidates: company and template never in the development set; round-robin over companies
        by_company = collections.defaultdict(list)
        for off, m in sorted(rows.items()):
            if m["company"] not in dev_companies and key(m) not in dev_keys:
                by_company[m["company"]].append((off, m))
        chosen = []
        while len(chosen) < args.per_type and any(by_company.values()):
            for comp in sorted(by_company):
                if by_company[comp] and len(chosen) < args.per_type:
                    chosen.append(by_company[comp].pop(0))
        # verified separation, from the metadata of exactly these rows
        hold_companies = {m["company"] for _, m in chosen}
        hold_keys = {key(m) for _, m in chosen}
        entry = {"train_rows_total": total, "metadata_rows_sampled": len(rows),
                 "companies_seen_in_train_sample": len({m["company"] for m in rows.values()}),
                 "development_documents": len(dev), "development_companies": len(dev_companies),
                 "holdout_candidates_available": sum(len(v) for v in by_company.values()) + len(chosen),
                 "holdout_documents": len(chosen), "holdout_companies": len(hold_companies),
                 "shared_companies_with_development": len(hold_companies & dev_companies),
                 "shared_templates_with_development": len(hold_keys & dev_keys),
                 "holdout_locales": dict(collections.Counter(m["locale"] for _, m in chosen))}
        report["per_type"][label] = entry
        print(label, entry, flush=True)
        # 4. frozen-rule evaluation on the holdout
        for off, m in chosen:
            reading, intake = CE.fetch_and_read(label, "train", off, args.pause)
            if reading is None:
                records.append({"type": label, "offset": off, "answer": "not_obtained", "reason": intake["failure"]["code"]})
                continue
            res = pipeline.understand(reading, cfg)
            ans = "no_text" if res["status"] != "understood" else (res["type_resolution"]["detected_type"] or "unresolved")
            records.append({"type": label, "offset": off, "answer": ans, "company_in_development": m["company"] in dev_companies,
                            "top": [(c["type"], c["score"]) for c in (res["type_resolution"] or {}).get("candidates", [])[:3]]})

    summary = collections.Counter()
    for r in records:
        summary["not_obtained" if r["answer"] == "not_obtained" else "right" if r["answer"] == r["type"] else "unresolved" if r["answer"] == "unresolved" else "wrong"] += 1
    per = {}
    for t in CE.TYPES:
        mine = [r for r in records if r["type"] == t]
        per[t] = {"n": len(mine), "right": sum(1 for r in mine if r["answer"] == t), "unresolved": sum(1 for r in mine if r["answer"] == "unresolved"),
                  "wrong": sum(1 for r in mine if r["answer"] not in (t, "unresolved", "not_obtained")), "not_obtained": sum(1 for r in mine if r["answer"] == "not_obtained")}
    report.update(frozen_rule_results={"overall": dict(summary), "per_type": per}, records=records,
                  metadata_windows_that_failed=FAILED_WINDOWS)
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / "template_holdout.json").write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = ["# Track A: template-level holdout (frozen rules)", "", f"Generated {report['generated']}. Independence: {report['independence']}.", "",
             "| type | train rows | dev docs / companies | holdout docs / companies | shared companies / templates with dev | right | unres. | wrong |", "|---|---|---|---|---|---|---|---|"]
    for t, e in report["per_type"].items():
        if "error" in e:
            lines.append(f"| {t} | skipped: {e['error']} | | | | | | |")
            continue
        p = per[t]
        lines.append(f"| {t} | {e['train_rows_total']} | {e['development_documents']} / {e['development_companies']} | {e['holdout_documents']} / {e['holdout_companies']} | "
                     f"{e['shared_companies_with_development']} / {e['shared_templates_with_development']} | {p['right']} | {p['unresolved']} | {p['wrong']} |")
    lines += ["", f"Overall: {json.dumps(dict(summary))}", ""]
    (RESULTS / "template_holdout.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

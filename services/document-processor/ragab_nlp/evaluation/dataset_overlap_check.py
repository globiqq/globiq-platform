"""Do the TRAIN / VALIDATION / TEST splits share companies and templates? (metadata check, no PDFs)

The dataset's rows carry generator metadata (company, layout, theme, variant, locale). This script
samples a few consecutive rows at spread-out offsets of every split of every class, through the same
datasets-server API the pipeline uses, and counts how many companies and (layout, theme, variant)
combinations appear in more than one split. It is an analysis only: these columns are never given to
the pipeline or to any classifier (Intake deliberately drops them).

It samples, it does not scan the dataset, so "0 shared" means "none among the sampled rows".

Run (from the project root):
    python ragab_nlp/evaluation/dataset_overlap_check.py                    # samples via the API
    python ragab_nlp/evaluation/dataset_overlap_check.py --from-json m.json # re-analyse saved metadata
"""
import sys

sys.dont_write_bytecode = True

import argparse
import collections
import json
import time
from pathlib import Path

import requests

DATASET = "AyoubChLin/Company-document-dataset-v2"
BASE = "https://datasets-server.huggingface.co"
TYPES = ["account_statement", "credit_note", "employment_certificate", "goods_received_note", "inventory_report",
         "invoice", "packing_slip", "payslip", "purchase_order", "quote", "receipt", "shipping_order", "work_order"]
SPLITS = ("train", "validation", "test")
COLUMNS = ("company", "layout", "theme", "variant", "locale", "document_type", "doc_id", "file_name")
RESULTS = Path(__file__).resolve().parent / "results"


def get(url, params):
    for _ in range(10):
        r = requests.get(url, params=params, timeout=120)
        if r.status_code == 429:
            time.sleep(30)
            continue
        return r.json() if r.status_code == 200 else None
    return None


def sample():
    sizes = {}
    for s in get(f"{BASE}/size", {"dataset": DATASET})["size"]["splits"]:
        sizes[(s["config"], s["split"])] = s["num_rows"]
    meta = {}
    for t in TYPES:
        for split in SPLITS:
            total, picks = sizes[(t, split)], []
            k = min(6, max(1, total // 20))
            for i in range(k):
                off = max(min(int(i * total / k), total - 5), 0)
                data = get(f"{BASE}/rows", {"dataset": DATASET, "config": t, "split": split, "offset": off, "length": 5})
                if data:
                    picks += [{c: r["row"].get(c) for c in COLUMNS} for r in data["rows"]]
                time.sleep(0.5)
            meta[f"{t}|{split}"] = picks
        print(t, {s: len(meta[f"{t}|{s}"]) for s in SPLITS}, flush=True)
    return meta


def analyse(meta):
    out = {"per_type": {}, "totals": collections.Counter(), "label_agreement": {}}
    for t in TYPES:
        sets = {}
        for split in SPLITS:
            rows = meta.get(f"{t}|{split}", [])
            sets[split] = {"rows": len(rows), "companies": {r["company"] for r in rows},
                           "templates": {(r["layout"], r["theme"], r["variant"]) for r in rows},
                           "locales": dict(collections.Counter(r["locale"] for r in rows)),
                           "doc_ids": [r["doc_id"] for r in rows]}
        entry = {}
        for a, b in (("train", "validation"), ("train", "test"), ("validation", "test")):
            entry[f"{a}&{b}"] = {"shared_companies": len(sets[a]["companies"] & sets[b]["companies"]),
                                 "shared_templates": len(sets[a]["templates"] & sets[b]["templates"])}
            out["totals"][f"shared_companies_{a}&{b}"] += entry[f"{a}&{b}"]["shared_companies"]
            out["totals"][f"shared_templates_{a}&{b}"] += entry[f"{a}&{b}"]["shared_templates"]
        entry["sampled"] = {s: {"rows": sets[s]["rows"], "companies": len(sets[s]["companies"]),
                                "templates": len(sets[s]["templates"]), "locales": sets[s]["locales"]} for s in SPLITS}
        all_ids = [i for s in SPLITS for i in sets[s]["doc_ids"]]
        entry["duplicate_doc_ids_across_sample"] = len(all_ids) - len(set(all_ids))
        out["per_type"][t] = entry
        rows_all = [r for s in SPLITS for r in meta.get(f"{t}|{s}", [])]
        out["label_agreement"][t] = {"rows": len(rows_all),
                                     "document_type_equals_config": sum(1 for r in rows_all if r["document_type"] == t),
                                     "file_name_prefix_equals_config": sum(1 for r in rows_all if str(r["file_name"]).split("/")[0] == t)}
    out["totals"] = dict(out["totals"])
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--from-json")
    parser.add_argument("--out", default=str(RESULTS / "dataset_overlap_check.json"))
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    meta = json.loads(Path(args.from_json).read_text(encoding="utf-8")) if args.from_json else sample()
    result = analyse(meta)
    RESULTS.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps({"analysis": result, "sampled_metadata": meta}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(result["totals"], indent=1))
    print("wrote", args.out)


if __name__ == "__main__":
    main()

"""Build the DEVELOPMENT corpus for the classifier research (train + validation splits only; the test split is never touched here).

Why windows: the datasets-server returns up to 100 rows (metadata + PDF links) per request. One window gives ~10 companies, so a
handful of windows per class and split covers (nearly) every company, and PDF downloads are cheap. Documents are chosen with a cap per
(class, split, company) so that no company dominates. Intake and Reading are used UNCHANGED: the window rows are injected into
`intake_stage.fetch_row` for this process only, so every document gets the same deterministic id as before.

Outputs: Reading results in the shared evaluation cache (temp folder, same file names as the older scripts) and generator metadata in the
primary metadata cache. Resumable: documents already cached are skipped.

Run (from the project root; needs network):
    python ragab_nlp/evaluation/classifier_research/build_corpus.py
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import math
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C  # noqa: E402
import intake_stage  # noqa: E402
import reading_stage  # noqa: E402

DA = C.DA
META_KEYS = ("company", "layout", "theme", "variant", "locale", "company_locale", "pages", "company_sector", "company_country")


def get_window(config, split, offset, length=100):
    data = intake_stage.api_get(f"{intake_stage.BASE}/rows", {"dataset": intake_stage.DATASET, "config": config, "split": split,
                                                             "offset": offset, "length": length})
    return [(offset + i, x["row"]) for i, x in enumerate(data["rows"])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--splits", default="train,validation")
    ap.add_argument("--windows-train", type=int, default=6)
    ap.add_argument("--windows-validation", type=int, default=2)
    ap.add_argument("--cap-per-company", type=int, default=6)
    ap.add_argument("--types", default=",".join(C.TYPES))
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    if "test" in args.splits.split(","):
        sys.exit("STOP: the test split is reserved as the historical hold-out and is not part of the development corpus.")
    injected = {}
    original = intake_stage.fetch_row

    def fetch_row_from_window(config, split, offset):
        if (config, split, offset) in injected:
            return injected[(config, split, offset)], None
        return original(config, split, offset)
    intake_stage.fetch_row = fetch_row_from_window   # this process only; Intake's code is not edited

    t0 = time.time()
    for split in args.splits.split(","):
        n_win = args.windows_train if split == "train" else args.windows_validation
        for cfg in args.types.split(","):
            total = DA.CE.total_rows(cfg, split)
            if not total:
                print(f"{cfg}/{split}: no row count, skipped", flush=True)
                continue
            w = min(n_win, math.ceil(total / 100))
            starts = sorted({max(0, int(i * (total - 100) / max(1, w - 1))) for i in range(w)}) if w > 1 else [0]
            per_company, picked = {}, []
            for start in starts:
                for off, row in get_window(cfg, split, start):
                    k = row.get("company")
                    if per_company.get(k, 0) < args.cap_per_company:
                        per_company[k] = per_company.get(k, 0) + 1
                        picked.append((off, row))
                        injected[(cfg, split, off)] = row
            new = 0
            for off, row in picked:
                key = f"{split}__{cfg}__{off}"
                meta = {k: row.get(k) for k in META_KEYS}
                meta["source"] = C.source_of(row.get("variant"))
                meta["template"] = "|".join(str(row.get(k)) for k in ("layout", "theme", "variant"))
                DA.META_CACHE.mkdir(parents=True, exist_ok=True)
                (DA.META_CACHE / f"{key}.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
                if (DA.CE.CACHE / f"{key}.json").exists():
                    continue
                rec = intake_stage.run_intake(cfg, split, off)
                if rec["status"] != "accepted":
                    print(f"   {key}: intake {rec['failure']}", flush=True)
                    continue
                DA.CE.CACHE.mkdir(parents=True, exist_ok=True)
                (DA.CE.CACHE / f"{key}.json").write_text(json.dumps(reading_stage.read_document(rec), ensure_ascii=False), encoding="utf-8")
                new += 1
            print(f"{split:<10} {cfg:<24} windows={len(starts)} companies={len(per_company)} selected={len(picked)} newly_read={new}  [{time.time() - t0:.0f}s]", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()

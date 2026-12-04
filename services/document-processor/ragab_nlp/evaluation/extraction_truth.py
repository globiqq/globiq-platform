"""Answer keys for the Extraction evaluation (EVALUATION ONLY; never read by the pipeline).

For every Reading result already in the evaluation cache (OS temp folder, written by classification_eval.py and the
Phase 1.1 scripts) of the selected document types, fetches the SAME dataset row once more and keeps only the generator's
answer columns:

  rendered        field values AS PRINTED on the page (for example "$2,604.43", "10 Jan 2025")
  boxes           where the generator printed each of those values (page index, bbox in PDF points)
  extracted_data  the generator's structured record (numbers not as printed: quantity 1, unit "EA", total "2604.43")
  options         which optional parts the template printed (show_po_ref, show_order_id, ...)
  counterparty_role, locale, layout, variant

These are GENERATOR LABELS (the program that made the PDFs), not human-reviewed annotations. They are stored in
<OS temp>/ragab_nlp_truth_cache/<split>__<config>__<offset>.json, outside the repository, and are used only by
evaluation/extraction_eval.py to score the output. Nothing here is a runtime feature.

Run (from the project root; network, rate-limited by the datasets-server, so it waits and retries):
    python ragab_nlp/evaluation/extraction_truth.py --types invoice,purchase_order --pause 0.5
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "intake"))
import intake_stage  # noqa: E402

READING_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
TRUTH_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_truth_cache"
PRIORITY_TYPES = ["invoice", "purchase_order", "packing_slip", "shipping_order", "credit_note", "goods_received_note"]
KEEP = ("rendered", "boxes", "extracted_data", "options", "counterparty_role", "locale", "layout", "variant", "doc_id")


def cached_documents(types):
    for t in types:
        for f in sorted(READING_CACHE.glob(f"*__{t}__*.json")):
            split, config, offset = f.stem.split("__")
            yield split, config, int(offset)


def fetch_truth(split, config, offset):
    for attempt in range(12):
        try:
            row, _ = intake_stage.fetch_row(config, split, offset)
            break
        except intake_stage.IntakeError as err:
            if "429" not in err.message and "rate" not in err.message.lower():
                return None, err.message
            time.sleep(60)
    else:
        return None, "rate limited"
    truth = {k: row.get(k) for k in KEEP}
    for k in ("rendered", "boxes", "extracted_data", "options"):
        if isinstance(truth[k], str):
            truth[k] = json.loads(truth[k])
    truth["key"] = {"split": split, "config": config, "offset": offset}
    return truth, None


def main():
    parser = argparse.ArgumentParser(description="Fetch generator answer keys for the Extraction evaluation (evaluation only).")
    parser.add_argument("--types", default=",".join(PRIORITY_TYPES))
    parser.add_argument("--pause", type=float, default=0.5)
    args = parser.parse_args()
    TRUTH_CACHE.mkdir(parents=True, exist_ok=True)
    done = failed = skipped = 0
    for split, config, offset in cached_documents(args.types.split(",")):
        out = TRUTH_CACHE / f"{split}__{config}__{offset}.json"
        if out.exists():
            skipped += 1
            continue
        truth, error = fetch_truth(split, config, offset)
        if truth is None:
            failed += 1
            print(f"failed {split}/{config}/{offset}: {error}", file=sys.stderr, flush=True)
            continue
        out.write_text(json.dumps(truth, ensure_ascii=False), encoding="utf-8")
        done += 1
        if done % 25 == 0:
            print(f"fetched {done}", flush=True)
        time.sleep(args.pause)
    print(f"fetched {done}, already cached {skipped}, failed {failed}")


if __name__ == "__main__":
    main()

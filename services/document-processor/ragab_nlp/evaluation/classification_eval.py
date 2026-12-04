"""Classification evaluation for Understanding (document type). Evaluation only; not part of the pipeline.

Protocol (so a score means something):
  train       documents used to WRITE the label vocabulary and type anchors
  validation  used to check and adjust the rules (every adjustment makes it a development set)
  test        run ONCE at the end for the final number; not used for rule writing

The label is the dataset config name. It is read only HERE, to score the answer.
It is never given to the pipeline (no declared type), never used as a feature.

Documents are picked at evenly spaced row offsets of the chosen split (deterministic),
fetched one by one through Intake (remote, one PDF each), read by Reading and
understood by Understanding. Reading results are cached in the OS temp folder so a
re-run does not hit Hugging Face again (it rate-limits with HTTP 429; the harness waits and retries).

What the numbers are NOT: the dataset looks template-generated (unproven), so a high score here
says little about real documents; types with no dataset sample (PI, L/C, B/L, ...) are not tested.

Run (from the project root):
    python ragab_nlp/evaluation/classification_eval.py --split validation --per-type 10
    python ragab_nlp/evaluation/classification_eval.py --split test --per-type 10 --out test_result.json   # once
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
sys.path.insert(0, str(ROOT / "reading"))
sys.path.insert(0, str(ROOT / "understanding"))
import intake_stage  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

TYPES = ["account_statement", "credit_note", "employment_certificate", "goods_received_note", "inventory_report",
         "invoice", "packing_slip", "payslip", "purchase_order", "quote", "receipt", "shipping_order", "work_order"]
CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"


def fetch_and_read(config, split, offset, pause):
    cache_file = CACHE / f"{split}__{config}__{offset}.json"
    if cache_file.exists():
        return json.loads(cache_file.read_text(encoding="utf-8")), None
    for attempt in range(12):
        intake = intake_stage.run_intake(config, split, offset)
        failure = intake.get("failure") or {}
        if intake["status"] == "accepted" or "429" not in str(failure.get("message")):
            break
        print(f"   HTTP 429, waiting 60 s ({config}/{offset})", file=sys.stderr, flush=True)
        time.sleep(60)
    if intake["status"] != "accepted":
        return None, intake
    reading = reading_stage.read_document(intake)
    CACHE.mkdir(parents=True, exist_ok=True)
    cache_file.write_text(json.dumps(reading, ensure_ascii=False), encoding="utf-8")
    time.sleep(pause)
    return reading, intake


def total_rows(config, split):
    for attempt in range(12):
        try:
            _, total = intake_stage.fetch_row(config, split, 0)
            return total
        except intake_stage.IntakeError as err:
            if "429" not in err.message:
                return None
            time.sleep(60)
    return None


def main():
    parser = argparse.ArgumentParser(description="Document-type evaluation of Understanding on dataset documents.")
    parser.add_argument("--split", required=True, choices=("train", "validation", "test"))
    parser.add_argument("--per-type", type=int, default=10)
    parser.add_argument("--types", help="comma separated subset of dataset configs")
    parser.add_argument("--pause", type=float, default=1.0, help="seconds between documents")
    parser.add_argument("--shift", type=int, default=0,
                        help="added to every picked offset, to draw a fresh sample of the same split")
    parser.add_argument("--offline", action="store_true",
                        help="score only the Reading results already cached in the temp folder; no network")
    parser.add_argument("--out")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    config = pipeline.load_config(type_method="rules_baseline")
    types = args.types.split(",") if args.types else TYPES
    records, skipped = [], []
    for truth in types:
        if args.offline:
            offsets = sorted(int(f.stem.rsplit("__", 1)[1]) for f in CACHE.glob(f"{args.split}__{truth}__*.json"))
        else:
            total = total_rows(truth, args.split)
            if not total:
                print(f"{truth}: could not get the row count; skipped"); skipped.append(truth); continue
            n = min(args.per_type, total)
            offsets = sorted({min(int(i * total / n) + args.shift, total - 1) for i in range(n)})
        for offset in offsets:
            reading, intake = fetch_and_read(truth, args.split, offset, args.pause)
            if reading is None:
                skipped.append(f"{truth}/{offset}: intake {intake['failure']['code']}"); continue
            res = pipeline.understand(reading, config, declared_type=None)
            if res["status"] != "understood":
                predicted = "not_understood"
            else:
                tr = res["type_resolution"]
                predicted = tr["detected_type"] or "unresolved"
            records.append({"truth": truth, "offset": offset, "document_id": res["document_id"], "predicted": predicted,
                            "top": [(c["type"], c["score"]) for c in (res["type_resolution"] or {}).get("candidates", [])[:3]]})
        print(f"{truth:<24} done ({sum(1 for r in records if r['truth'] == truth)} docs)", flush=True)

    columns = sorted({r["predicted"] for r in records} | set(types))
    print(f"\nsplit={args.split}  documents scored={len(records)}  skipped={len(skipped)}")
    print(f"{'type':<24}{'n':>4}{'right':>7}{'wrong':>7}{'unres.':>8}{'no_text':>9}{'recall':>8}{'precision':>11}")
    for t in types:
        mine = [r for r in records if r["truth"] == t]
        right = sum(1 for r in mine if r["predicted"] == t)
        unresolved = sum(1 for r in mine if r["predicted"] == "unresolved")
        no_text = sum(1 for r in mine if r["predicted"] == "not_understood")
        wrong = len(mine) - right - unresolved - no_text
        said = [r for r in records if r["predicted"] == t]
        precision = f"{sum(1 for r in said if r['truth'] == t)}/{len(said)}"
        print(f"{t:<24}{len(mine):>4}{right:>7}{wrong:>7}{unresolved:>8}{no_text:>9}{(f'{right}/{len(mine)}' if mine else 'n/a'):>8}{precision:>11}")
    print("\nconfusion (rows = true type, columns = answer); only non-empty cells:")
    for t in types:
        cells = {c: sum(1 for r in records if r["truth"] == t and r["predicted"] == c) for c in columns}
        shown = ", ".join(f"{c}={n}" for c, n in cells.items() if n and c != t)
        if shown:
            print(f"  {t:<24} -> {shown}")
    if skipped:
        print("\nskipped:", skipped)
    if args.out:
        Path(args.out).write_text(json.dumps({"split": args.split, "records": records, "skipped": skipped},
                                             indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

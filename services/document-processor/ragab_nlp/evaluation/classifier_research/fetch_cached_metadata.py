"""Fetch (and cache) generator metadata for every Reading result already in the temp evaluation cache.

Metadata (company, layout, theme, variant, locale, pages) is used ONLY to group documents for leakage-safe splitting and to
report results per company/template/language. It is never a classifier feature. One request per missing row.
Run (from the project root):  python ragab_nlp/evaluation/classifier_research/fetch_cached_metadata.py
"""
import sys
sys.dont_write_bytecode = True
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
import dataset_access as DA  # noqa: E402

files = sorted(DA.CE.CACHE.glob("*.json"))
missing = [f for f in files if not (DA.META_CACHE / f.name).exists()]
print(f"{len(files)} cached readings, {len(missing)} without metadata", flush=True)
for i, f in enumerate(missing, 1):
    split, cfg, off = f.stem.split("__")
    DA.fetch_metadata(cfg, split, int(off))
    if i % 50 == 0:
        print(f"  {i}/{len(missing)}", flush=True)
    time.sleep(0.2)
print("done", flush=True)

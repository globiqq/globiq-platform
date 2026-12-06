"""Dev/test independence check for the synthetic dataset (report only; the dataset is never changed).

Compares the generator truth of the regular documents in each split. Each generated document is counted once (the 11
damage conditions of a document share the same printed text). For each category it reports how many distinct test
strings also occur in dev, and what share of the test occurrences they account for.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

from .fields import base_name, category_of

_ADDRESS = re.compile(r"^\d+\s+\S.*,\s*\S")  # heuristic: house number, street, then ', city'


def _synthetic(manifest: list[dict]) -> list[dict]:
    """Regular synthetic documents that carry generator metadata (real documents are not part of this check)."""
    return [m for m in manifest if m.get("source", "synthetic") == "synthetic" and not m.get("special")
            and all(k in m for k in ("doc_type", "family", "seed", "split"))]


def _base_docs(root: Path, split: str) -> list[dict]:
    manifest = _synthetic(json.loads((root / "manifest.json").read_text(encoding="utf-8")))
    stems = sorted({f"{m['doc_type']}_f{m['family']}_s{m['seed']}" for m in manifest if m["split"] == split})
    out = []
    for s in stems:
        p = root / "_base" / f"{s}.truth.json"
        if p.exists():
            out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def _strings(doc: dict) -> dict[str, list[str]]:
    f = doc.get("fields", {})
    vals = lambda pred: [v["raw_text"] for k, v in f.items() if v.get("raw_text") and pred(k)]
    items = [it["text"] for page in doc.get("items", []) for it in page]
    return {
        "party_names": vals(lambda k: base_name(k) in ("supplier_name", "buyer_name", "consignee"))
                       + [p["raw_text"] for p in doc.get("parties", []) if p.get("raw_text")],
        "addresses (heuristic)": [t for t in items if _ADDRESS.match(t)],
        "payment_terms": vals(lambda k: base_name(k) == "payment_terms"),
        "item_descriptions": vals(lambda k: base_name(k) == "item_description"),
        "identifiers": vals(lambda k: category_of(k) == "identifier"),
        "amounts": vals(lambda k: category_of(k) == "amount"),
        "labels (strings ending in ':')": [t for t in items if t.endswith(":")],
        "all printed strings": items,
    }


def analyze(root: Path) -> dict | None:
    dev, test = _base_docs(root, "dev"), _base_docs(root, "test")
    if not dev or not test:
        return None
    manifest = _synthetic(json.loads((root / "manifest.json").read_text(encoding="utf-8")))
    fam = {s: sorted({m["family"] for m in manifest if m["split"] == s}) for s in ("dev", "test")}
    types = {s: sorted({m["doc_type"] for m in manifest if m["split"] == s}) for s in ("dev", "test")}
    cats: dict[str, dict] = {}
    dev_sets: dict[str, set] = {}
    for d in dev:
        for k, v in _strings(d).items():
            dev_sets.setdefault(k, set()).update(v)
    test_occ: dict[str, list] = {}
    for d in test:
        for k, v in _strings(d).items():
            test_occ.setdefault(k, []).extend(v)
    for k, occ in test_occ.items():
        ds = dev_sets.get(k, set())
        distinct = set(occ)
        shared = distinct & ds
        cats[k] = {"test_distinct": len(distinct), "shared_distinct": len(shared),
                   "test_occurrences": len(occ), "shared_occurrences": sum(1 for o in occ if o in ds),
                   "share_of_test_occurrences": round(sum(1 for o in occ if o in ds) / len(occ), 4) if occ else None,
                   "examples": sorted(shared, key=lambda x: (-len(x), x))[:3]}
    return {"unit": "generated documents (one per type/family/seed; damage conditions not counted twice)",
            "documents": {"dev": len(dev), "test": len(test)},
            "layout_families": fam, "families_shared": sorted(set(fam["dev"]) & set(fam["test"])),
            "doc_types": types, "categories": cats}

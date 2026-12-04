"""Canonical document-type names: which label (id, name, alias) means which canonical type id.

Shared by every document-type method and by the declared-type check in the pipeline; it classifies nothing.
Moved here from type_classifier.py on 2026-11-24 so that the production path imports no rule-based module.
"""
import json
from pathlib import Path

from matching_view import fold


def load_type_names(path):
    """folded label -> canonical type id, from config/document_types.json (ids, names, aliases)."""
    registry = json.loads(Path(path).read_text(encoding="utf-8"))
    names = {}
    for t in registry["document_types"]:
        labels = [t["id"], t["name_en"]] + [a["label"] for a in t.get("aliases", [])]
        name = t["name_en"]
        if "(" in name:
            inner = name.split("(", 1)[1].rstrip(") ")
            labels.append(name.split("(")[0])
            if len(fold(inner).replace(" ", "")) <= 5:  # acronyms such as PO, GRN, L/C; not remarks like "dataset label"
                labels.append(inner)
        for label in labels:
            names.setdefault(fold(label), t["id"])
    return names


def canonical_type(label, names):
    return names.get(fold(label)) if label else None

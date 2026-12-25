"""Load the immutable release into plain pandas frames (read-only; strings stay strings)."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from .release import read_json, resolve_release

TABLES = ("markets", "products", "companies", "company_roles", "company_products", "listings", "rfqs", "offers")


def load_release_tables(data_root: Path, config: dict) -> dict[str, pd.DataFrame]:
    """Return one DataFrame per canonical module. Nested objects (price, provenance...) stay as dicts."""
    info = resolve_release(data_root, config)
    tables = {}
    for name in TABLES:
        doc = read_json(info["directory"] / f"{name}.json")
        tables[name] = pd.DataFrame(doc["records"])
    return tables


def mojibake_suspects(series: pd.Series) -> list[str]:
    """Names containing typical UTF-8-read-as-Latin-1 sequences (e.g. 'TÃ¼rkiye')."""
    return sorted(v for v in series.dropna().unique() if any(m in v for m in ("Ã", "Â", "â€")))

"""Shared test helpers: the committed synthetic fixtures, the tester's golden confirmations, and a cached real engine run."""
import copy
import json
from functools import lru_cache
from pathlib import Path

from excel_reconciliation.pipeline import run_reconciliation

FIX = Path(__file__).resolve().parent.parent / "fixtures" / "synthetic"
A_FILE, B_FILE = "SYN-A_po_outstanding_details.xlsx", "SYN-B_pending_received.xlsx"


def blobs():
    return {"a": (FIX / A_FILE).read_bytes(), "b": (FIX / B_FILE).read_bytes()}


def names():
    return {"a": A_FILE, "b": B_FILE}


def manifest():
    return json.loads((FIX / "manifest.json").read_text(encoding="utf-8"))


def golden():
    m = json.loads((FIX / "golden_mapping.json").read_text(encoding="utf-8"))
    return {"a": m["a"], "b": m["b"]}


def run(mapping=None, data=None):
    return run_reconciliation(data or blobs(), names(), mapping or golden())


@lru_cache(maxsize=1)
def golden_run_json():
    result, snaps = run()
    return json.dumps(result), json.dumps(snaps)


def golden_result():
    return json.loads(golden_run_json()[0])


def golden_snaps():
    return json.loads(golden_run_json()[1])


def mapping_with(changes_a=None, changes_b=None):
    m = copy.deepcopy(golden())
    for k, ch in (("a", changes_a), ("b", changes_b)):
        for key, val in (ch or {}).items():
            if key == "columns":
                m[k]["columns"].update(val)
            else:
                m[k][key] = val
    return m


def findings(result, **match):
    out = []
    for f in result["findings"]:
        if all((f.get(k) if k != "key" else (f.get("item") or {}).get("key")) == v for k, v in match.items()):
            out.append(f)
    return out

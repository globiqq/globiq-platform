"""Understanding Phase 3 / OI-22 evaluation: party regions, issuer, role outcomes, item-table rows (EVALUATION ONLY).

Compares Understanding's output on the cached Reading results with the GENERATOR answer keys of the same rows
(evaluation/extraction_truth.py): the printed name of each party the generator placed (parties.<key>.name) and the number
of item rows. These are generator labels of a template-generated dataset, not human review.

What is checked:
  regions  for each party heading found, the name line of the block linked to it equals the generator's name for the
           party that heading introduces (BILL TO -> bill_to, FOURNISSEUR/VENDOR -> vendor on a PO, SUPPLIER -> supplier
           on a GRN, CONSIGNEE -> consignee, ...). A generator party without any linked heading counts as missed.
  issuer   the issuer candidate's name line equals parties.issuer.name; outcome counts (resolved/ambiguous/unresolved)
  roles    outcome counts per role and type. For invoice-like types the generator's issuer/bill_to placement mirrors the
           guide 6.2 convention, so 'role right' means the name and region were found, NOT that the convention is right.
  tables   item rows found by table_regions.py versus the generator's item count

Run (from the project root; no network):
    python ragab_nlp/evaluation/party_roles_eval.py
"""
import sys

sys.dont_write_bytecode = True

import json
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "understanding"))
import pipeline  # noqa: E402

READING_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
TRUTH_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_truth_cache"
TYPES = ["invoice", "purchase_order", "packing_slip", "shipping_order", "credit_note", "goods_received_note"]
SETS = {"development": ("train",), "held_out": ("validation", "test")}
ROLE_KEY = {  # role -> generator party key, per type (mirrors guide 6.2 for invoice-like types: see the docstring)
    "supplier_seller": {"invoice": "issuer", "credit_note": "issuer", "packing_slip": "issuer", "purchase_order": "vendor",
                        "goods_received_note": "supplier"},
    "buyer": {"invoice": "bill_to", "credit_note": "bill_to", "packing_slip": "bill_to", "purchase_order": "issuer"},
    "consignee": {"shipping_order": "consignee"}, "carrier": {"shipping_order": "carrier"}, "shipper": {"shipping_order": "issuer"},
}


def label_key(label_id, doc_type):
    if label_id in ("supplier", "vendor"):
        return "vendor" if doc_type == "purchase_order" else "supplier"
    return label_id


def same(a, b):
    return a is not None and b is not None and " ".join(str(a).split()) == " ".join(str(b).split())


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    config = pipeline.load_config(type_method="rules_baseline")
    out = {}
    for set_name, splits in SETS.items():
        R, X, O, T = (defaultdict(lambda: defaultdict(int)) for _ in range(4))
        for split in splits:
            for t in TYPES:
                for rf in sorted(READING_CACHE.glob(f"{split}__{t}__*.json")):
                    tf = TRUTH_CACHE / rf.name
                    if not tf.exists():
                        continue
                    truth = json.loads(tf.read_text(encoding="utf-8"))
                    rd = truth["rendered"]
                    u = pipeline.understand(json.loads(rf.read_text(encoding="utf-8")), config)
                    p = u["parties"]
                    iss = p["issuer"]
                    got = iss["candidate"]["name_line"] if iss["candidate"] else None
                    X[t][f"{iss['outcome']}:{'right' if same(got, rd.get('parties.issuer.name')) else 'other'}"] += 1
                    keys_found = set()
                    for r in p["regions"]:
                        key = label_key(r["label_id"], t)
                        keys_found.add(key)
                        want = rd.get(f"parties.{key}.name")
                        if want is None:
                            R[(t, r["label_id"])]["no_key"] += 1
                            continue
                        v = r["value"]["first_line"] if r["value"] else None
                        R[(t, r["label_id"])][f"{r['association']}:{'right' if same(v, want) else 'wrong'}"] += 1
                    for k in rd:
                        if k.startswith("parties.") and k.endswith(".name") and k.split(".")[1] != "issuer" and k.split(".")[1] not in keys_found:
                            R[(t, "MISSED:" + k.split(".")[1])]["missed"] += 1
                    for role, by_type in ROLE_KEY.items():
                        role_out = p["roles"][role]
                        if t not in by_type:
                            O[(t, role)][role_out["outcome"]] += 1
                            continue
                        want = rd.get(f"parties.{by_type[t]}.name")
                        names = [c["name_line"] for c in role_out["candidates"]]
                        right = role_out["outcome"] == "resolved" and same(names[0], want)
                        O[(t, role)][role_out["outcome"] + (":right" if right else ":name_differs" if role_out["outcome"] == "resolved" else "")] += 1
                    rows = sum(x["row_count"] for x in u["item_tables"])
                    T[t]["documents"] += 1
                    T[t]["row_count_equal"] += int(rows == len(truth["extracted_data"].get("items") or []))
                    T[t]["gt_rows"] += len(truth["extracted_data"].get("items") or [])
                    T[t]["found_rows"] += rows
        out[set_name] = {"regions": {f"{a}|{b}": dict(v) for (a, b), v in R.items()}, "issuer": {k: dict(v) for k, v in X.items()},
                         "roles": {f"{a}|{b}": dict(v) for (a, b), v in O.items()}, "tables": {k: dict(v) for k, v in T.items()}}
    results = ROOT / "evaluation" / "results"
    (results / "party_roles_eval.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = ["# Understanding Phase 3 and OI-22: party regions, issuer, roles, item-table rows", "",
             "Answer keys: generator labels (template-generated dataset), not human review. For invoice-like types the generator's "
             "issuer/bill_to placement mirrors the guide 6.2 convention, so a 'right' role means name and region were found, not that "
             "the convention is approved. development = train split (the vocabulary was written from it); held_out = validation + test.", ""]
    for set_name, d in out.items():
        lines += [f"## {set_name}", "", "| type | item documents | rows key / found | documents with equal row count |", "|---|---:|---|---:|"]
        lines += [f"| {t} | {v['documents']} | {v['gt_rows']} / {v['found_rows']} | {v['row_count_equal']} |" for t, v in d["tables"].items()]
        lines += ["", "| type | issuer outcome:name |", "|---|---|"]
        lines += [f"| {t} | " + ", ".join(f"{k} {n}" for k, n in sorted(v.items())) + " |" for t, v in d["issuer"].items()]
        lines += ["", "| type, party heading | association:name |", "|---|---|"]
        lines += [f"| {k.replace('|', ', ')} | " + ", ".join(f"{a} {n}" for a, n in sorted(v.items())) + " |" for k, v in sorted(d["regions"].items())]
        lines += ["", "| type, role | outcome counts |", "|---|---|"]
        lines += [f"| {k.replace('|', ', ')} | " + ", ".join(f"{a} {n}" for a, n in sorted(v.items())) + " |" for k, v in sorted(d["roles"].items())]
        lines.append("")
    (results / "party_roles_eval.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()

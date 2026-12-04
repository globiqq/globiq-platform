"""Stage 04 Extraction evaluation (EVALUATION ONLY; not part of the pipeline).

Scores Extraction 0.1 on the Reading results in the evaluation cache against the GENERATOR answer keys fetched by
evaluation/extraction_truth.py (rendered values as printed, their boxes, the structured record, the template options).
The answer keys are generator labels, not human-reviewed annotations. They are read only HERE, to score the output;
nothing here is given to the pipeline (the type is detected by Understanding, never read from the dataset config).

Sets:
  development  the train split: the label wordings, column headings and party headings were written from it
  held_out     the validation and test splits: NOT used to write any Extraction rule. They were used earlier to adjust
               the document-type vocabulary (README section 11), so they are held out for Extraction only.

Reported separately (never one combined accuracy):
  header fields   per type and field: correct / wrong / ambiguous (with or without the right value among the
                  alternatives) / not_present while the key has a value (false absence) / not_present correctly /
                  a value while the key has none (false presence) / not covered
  value modes     'exact' = compared with the value AS PRINTED (rendered); 'digits' = the key is not as printed
                  (for example 2356.95 vs $2,356.95), so only the digits are compared: weaker evidence
  source refs     the evidence block box contains the centre of the generator's box for that value (same page)
  items           per type: row counts, and per column: correct / wrong / ambiguous / empty, plus whole-row association
  roles           supplier/buyer keys come from the generator's party names; for invoice-like types the generator's
                  'issuer'/'bill_to' mapping mirrors the guide 6.2 convention, so this checks name and region
                  extraction, NOT the business correctness of the convention

ML -> EXTRACTION BASELINE (2026-11-25): `--type-method ml` (the default) runs the real chain Reading -> Understanding (ACTIVE ML classifier)
-> Extraction. Every document is first accounted for by what the classifier did:
  correct_type            detected type == the type of the document (the config it came from; the answer key, never an input)
  unresolved              the classifier abstained: Extraction returns `type_unresolved` and claims no field (a CLASSIFICATION outcome)
  wrong_supported_type    another type that Extraction supports: Extraction ran under the wrong type (a CLASSIFICATION failure)
  wrong_unsupported_type  a type Extraction does not cover (for example receipt)
  not_understood          no readable text
Header fields, roles and item rows are scored ONLY for documents of the first group, so extraction errors are never mixed with
classification errors. The documents are also tagged by their relation to the ML model: `trained_on` (in the 390 training documents),
`threshold_selection` (the validation documents that chose the 0.26 threshold) or `unseen_by_ml` (neither): only the last group is
independent for the classifier. `--type-method rules_baseline` reproduces the earlier rule-based runs for comparison.

Run (from the project root; no network; needs the caches):
    python ragab_nlp/evaluation/extraction_eval.py --set development
    python ragab_nlp/evaluation/extraction_eval.py --set held_out
    python ragab_nlp/evaluation/extraction_eval.py --set held_out --type-method rules_baseline
Writes extraction_eval_<set>_<method>.json/.md (the earlier extraction_eval_<set>.* files are history and are not touched).
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
import re
import tempfile
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "extraction"))
import extraction_stage  # noqa: E402
import pipeline  # noqa: E402  (understanding/pipeline.py)

READING_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
TRUTH_CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_truth_cache"
RESULTS = ROOT / "evaluation" / "results"
SETS = {"development": ("train",), "held_out": ("validation", "test")}
TYPES = ["invoice", "purchase_order", "packing_slip", "shipping_order", "credit_note", "goods_received_note"]
INVOICE_LIKE = ("invoice", "credit_note", "packing_slip")


def digits(text):
    return re.sub(r"\D", "", str(text)) if text is not None else None


def g(d, *path):
    for p in path:
        if not isinstance(d, dict) or p not in d:
            return None
        d = d[p]
    return d


def header_truth(truth, doc_type):
    """{field: (value, mode, present, box_key)}; present = True/False/None (unknown)."""
    rd, ed, opt = truth["rendered"], truth["extracted_data"], truth.get("options") or {}
    refs = ed.get("refs") or {}
    tot = ed.get("totals") or {}
    t = {}
    t["document_reference"] = (rd.get("number"), "exact", True, "number")
    own = {"invoice": "invoice_number", "purchase_order": "po_number", "credit_note": "credit_note_reference",
           "goods_received_note": "grn_reference"}.get(doc_type)
    if own:
        t[own] = (rd.get("number"), "exact", True, "number")
    t["dates_by_role.date"] = (rd.get("issue_date"), "exact", True, "issue_date")
    sup_key = {"purchase_order": "vendor", "goods_received_note": "supplier"}.get(doc_type, "issuer" if doc_type in INVOICE_LIKE else None)
    if sup_key:
        v = rd.get(f"parties.{sup_key}.name")
        t["supplier_name"] = (v, "exact", v is not None or None, f"parties.{sup_key}.name")
    buy_key = {"purchase_order": "issuer"}.get(doc_type, "bill_to" if doc_type in INVOICE_LIKE else None)
    if buy_key:
        v = rd.get(f"parties.{buy_key}.name")
        t["buyer_name"] = (v, "exact", v is not None or None, f"parties.{buy_key}.name")
    if doc_type == "shipping_order":
        t["consignee"] = (rd.get("parties.consignee.name"), "exact", True, "parties.consignee.name")
        t["carrier"] = (rd.get("parties.carrier.name"), "exact", True, "parties.carrier.name")
        if "summary.freight" in rd:
            t["freight_charge"] = (rd["summary.freight"], "exact", True, "summary.freight")
        if "summary.declared_value" in rd:
            t["declared_value"] = (rd["summary.declared_value"], "exact", True, "summary.declared_value")
    elif refs.get("carrier"):
        t["carrier"] = (refs["carrier"], "exact", True, None)
    if "totals.total" in rd:
        t["total_value"] = (rd["totals.total"], "exact", True, "totals.total")
    if "refs.original_invoice" in rd:
        t["original_invoice_reference"] = (rd["refs.original_invoice"], "exact", True, "refs.original_invoice")
    if "reason" in rd:
        t["credit_reason"] = (rd["reason"], "exact", True, "reason")
    if "summary.packages" in rd:
        t["package_count"] = (rd["summary.packages"], "exact", True, "summary.packages")
    if "summary.total_weight" in rd:
        t["total_weight"] = (rd["summary.total_weight"], "exact", True, "summary.total_weight")
    if doc_type != "shipping_order" and tot.get("freight") not in (None, "0.00"):
        t["freight_charge"] = (tot["freight"], "digits", None, None)
    if tot.get("subtotal"):
        # French templates print 'Total HT' where English ones print 'Subtotal'; field_catalog keeps total_before_tax and
        # subtotal apart, so the key's subtotal is compared with the field the document's own heading feeds
        t["total_before_tax" if truth.get("locale") == "fr" else "subtotal"] = (tot["subtotal"], "digits", None, None)
    if tot.get("tax_total") not in (None, "0.00"):
        t["tax_amount"] = (tot["tax_total"], "digits", None, None)
    if doc_type in ("invoice", "packing_slip"):
        t["po_number"] = (refs.get("po_number"), "exact", bool(opt.get("show_po_ref")) and bool(refs.get("po_number")), None)
        t["sales_order_number"] = (refs.get("order_id"), "exact", bool(opt.get("show_order_id")) and bool(refs.get("order_id")), None)
    if doc_type == "goods_received_note" and refs.get("po_number"):
        t["po_number"] = (refs["po_number"], "exact", None, None)
    if doc_type == "shipping_order" and refs.get("order_id"):
        t["sales_order_number"] = (refs["order_id"], "exact", None, None)
    cid = refs.get("customer_id") or refs.get("account_number")
    if cid:
        t["customer_or_account_id"] = (cid, "exact", None, None)
    pt = g(ed, "extra", "payment_terms")
    if pt:
        t["payment_terms"] = (pt, "exact", None, None)
    for absent in ("incoterms", "net_weight", "gross_weight"):
        t[absent] = (None, "exact", False, None)
    return t


ITEM_TRUTH = {
    "col_item_code": lambda it, i, rd: (it.get("sku"), "exact_no_linebreak"),
    "col_description": lambda it, i, rd: (it.get("description"), "exact"),
    "col_quantity": lambda it, i, rd: (it.get("quantity"), "digits"),
    "col_ordered": lambda it, i, rd: (it.get("quantity"), "digits"),
    "col_shipped": lambda it, i, rd: (g(it, "extra", "shipped"), "digits"),
    "col_backordered": lambda it, i, rd: (g(it, "extra", "backordered"), "digits"),
    "col_received": lambda it, i, rd: (g(it, "extra", "received"), "digits"),
    "col_rejected": lambda it, i, rd: (g(it, "extra", "rejected"), "digits"),
    "col_accepted": lambda it, i, rd: (g(it, "extra", "accepted"), "digits"),
    "col_unit": lambda it, i, rd: (it.get("unit"), "exact"),
    "col_unit_price": lambda it, i, rd: (it.get("unit_price"), "digits"),
    "col_amount": lambda it, i, rd: ((rd[f"items.{i}.line_total"], "exact") if f"items.{i}.line_total" in rd else (it.get("line_total"), "digits")),
}
# col_weight is not scored: the key's weight is not the printed value (7.112 in the key, '7,11' printed), so no fair key exists


def same(got, want, mode):
    if got is None or want is None:
        return False
    if mode == "digits":
        return digits(got) == digits(want) and digits(want) != ""
    got = str(got).replace("-\n", "-")                    # a value broken at a hyphen keeps its line break in the raw text
    if mode == "exact_no_linebreak":
        return got.replace("\n", "") == str(want)
    return " ".join(got.split()) == " ".join(str(want).split())


def box_ok(evidence, truth, key):
    boxes = (truth.get("boxes") or {}).get(key) if key else None
    if not boxes or not evidence:
        return None
    for ev in evidence:
        x0, y0, x1, y1 = ev["bbox"]
        for b in boxes:
            bx = b["bbox"]
            cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
            if b.get("page", 0) + 1 == ev["page_number"] and x0 - 1 <= cx <= x1 + 1 and y0 - 1 <= cy <= y1 + 1:
                return True
    return False


def ml_relation_tags(bundle_dir):
    """document key -> relation to the active ML model, from its training report (never used by the pipeline)."""
    rep_ = json.loads((Path(bundle_dir) / "training_report.json").read_text(encoding="utf-8"))
    tags = {f"train__{m['type']}__{m['offset']}": "trained_on" for m in rep_["training_manifest"]}
    tags.update({f"validation__{m['type']}__{m['offset']}": "threshold_selection" for m in rep_["validation_manifest"] if m.get("used_for_threshold")})
    return tags


def classification_category(ext, doc_type):
    status, detected = ext["status"], ext["document_identity"]["document_type"]
    if status == "not_processed":
        return "not_understood", detected
    if status == "type_unresolved":
        return "unresolved", detected
    if detected == doc_type:
        return "correct_type", detected
    return ("wrong_supported_type" if status in ("extracted", "partial") else "wrong_unsupported_type"), detected


def evaluate(set_name, type_method="ml", models_dir=None):
    config, loaded = pipeline.load_config(type_method=type_method, models_dir=models_dir), extraction_stage.load_rules()
    tags = ml_relation_tags(config["type_resolver"].bundle["directory"]) if type_method == "ml" else {}
    CLS = defaultdict(lambda: defaultdict(int))          # (type, relation tag) -> category counts
    CLS_DETAIL = []                                      # documents that did not reach Extraction under the right type
    H = defaultdict(lambda: defaultdict(int))
    I = defaultdict(lambda: defaultdict(int))
    D = defaultdict(lambda: defaultdict(int))
    examples = defaultdict(list)
    for split in SETS[set_name]:
        for doc_type in TYPES:
            for rf in sorted(READING_CACHE.glob(f"{split}__{doc_type}__*.json")):
                tf = TRUTH_CACHE / rf.name
                if not tf.exists():
                    D[doc_type]["no_answer_key"] += 1
                    continue
                truth = json.loads(tf.read_text(encoding="utf-8"))
                reading = json.loads(rf.read_text(encoding="utf-8"))
                und = pipeline.understand(reading, config)
                ext = extraction_stage.extract(reading, und, loaded)
                D[doc_type]["documents"] += 1
                D[doc_type][f"status:{ext['status']}"] += 1
                cat, detected = classification_category(ext, doc_type)
                tag = tags.get(rf.stem, "unseen_by_ml") if type_method == "ml" else "n/a"
                D[doc_type][f"class:{cat}"] += 1
                CLS[(doc_type, tag)][cat] += 1
                CLS[(doc_type, tag)]["documents"] += 1
                if cat != "correct_type":
                    tr = und.get("type_resolution") or {}
                    mlb = tr.get("ml") or {}
                    CLS_DETAIL.append({"document": rf.stem, "true_type": doc_type, "relation_to_ml": tag, "category": cat, "detected_type": detected,
                                       "ml_top1": mlb.get("predicted_type"), "ml_probability": mlb.get("probability"), "reason": tr.get("reason")})
                    continue                                  # a classification outcome: extraction fields are NOT scored for it
                if ext["status"] not in ("extracted", "partial"):
                    continue
                fields = ext["header_fields"]
                for fid, (want, mode, present, box_key) in header_truth(truth, doc_type).items():
                    k = H[(doc_type, fid)]
                    k["mode:" + mode] += 1
                    f = fields.get(fid)
                    has_key = want is not None if present is None else present
                    if f is None:
                        k["not_covered"] += 1
                        continue
                    st = f["state"]
                    if f.get("instances"):
                        k["several_lines_kept"] += 1
                        continue
                    if st == "extracted":
                        if not has_key and present is False:
                            k["false_presence"] += 1
                            examples[(doc_type, fid)].append((rf.stem, "false_presence", f["raw_value"], want))
                        elif same(f["raw_value"], want, mode):
                            k["correct"] += 1
                            ok = box_ok(f["evidence"], truth, box_key)
                            if ok is not None:
                                k["source_checked"] += 1
                                k["source_correct"] += int(ok)
                        else:
                            k["wrong"] += 1
                            examples[(doc_type, fid)].append((rf.stem, "wrong", f["raw_value"], want))
                    elif st == "ambiguous":
                        alts = f.get("alternatives") or [f.get("raw_value")]
                        hit = any(same(a, want, mode) for a in alts if a)
                        k["ambiguous_with_right_value" if hit else "ambiguous_without_right_value"] += 1
                    elif st == "not_present":
                        if has_key:
                            k["false_absence"] += 1
                            examples[(doc_type, fid)].append((rf.stem, "false_absence", None, want))
                        else:
                            k["absent_correct"] += 1
                    else:
                        k["state:" + st] += 1
                cur = fields.get("currency")
                if cur:
                    total = truth["rendered"].get("totals.total")
                    k = H[(doc_type, "currency")]
                    symbol = (re.findall(r"[$€£¥]", total) or [None])[0] if total else None
                    if cur["state"] == "ambiguous" and symbol and cur.get("raw_value") == symbol:
                        k["symbol_kept_as_printed_and_ambiguous"] += 1
                    elif cur["state"] == "extracted":
                        k["extracted_code"] += 1
                    else:
                        k["other:" + cur["state"]] += 1
                # items
                gt_items = truth["extracted_data"].get("items") or []
                rows = [r for chain in ext["items"] for r in chain["rows"] if r["kind"] == "row"]
                ik = I[(doc_type, "_rows")]
                ik["documents"] += 1
                ik["gt_rows"] += len(gt_items)
                ik["found_rows"] += len(rows)
                ik["row_count_equal"] += int(len(rows) == len(gt_items))
                ik["alignment:" + "/".join(sorted({r["alignment"] for r in rows})) if rows else "alignment:none"] += 1
                for r in rows:
                    ik["rows_" + r["alignment"]] += 1
                rd = truth["rendered"]
                for i, (row, item) in enumerate(zip(rows, gt_items)):
                    row_ok, row_checked = True, False
                    for cell in row["cells"]:
                        fn = ITEM_TRUTH.get(cell["column"])
                        if not fn:
                            continue
                        want, mode = fn(item, i, rd)
                        ck = I[(doc_type, cell["column"])]
                        if want is None:
                            ck["no_key"] += 1
                            continue
                        row_checked = True
                        if cell["state"] == "ambiguous":
                            ck["ambiguous"] += 1
                            row_ok = False
                        elif cell.get("raw_value") is None:
                            ck["empty"] += 1
                            row_ok = row_ok and str(want) in ("", "0", "None")
                        elif same(cell["raw_value"], want, mode):
                            ck["correct"] += 1
                            if cell["column"] in ("col_description", "col_amount"):
                                key = f"items.{i}.description" if cell["column"] == "col_description" else f"items.{i}.line_total"
                                ok = box_ok([cell["evidence"]], truth, key)
                                if ok is not None:
                                    ck["source_checked"] += 1
                                    ck["source_correct"] += int(ok)
                        else:
                            ck["wrong"] += 1
                            row_ok = False
                            examples[(doc_type, cell["column"])].append((rf.stem, i, cell["raw_value"], want))
                    if row_checked:
                        ik["rows_checked"] += 1
                        ik["rows_all_cells_right"] += int(row_ok)
    return D, H, I, examples, CLS, CLS_DETAIL


def core_scoreboard(H, I, D):
    """The 12 core fields per MVP type, from the field results: what is correct, what is absent from the dataset, what is not covered."""
    mvp = ["invoice", "purchase_order", "packing_slip"]
    # (core field, header field id per type, item column per type)
    spec = [("supplier_name", {t: "supplier_name" for t in mvp}, None), ("buyer_name", {t: "buyer_name" for t in mvp}, None),
            ("invoice_number", {"invoice": "invoice_number"}, None), ("po_number", {t: "po_number" for t in mvp}, None),
            ("total_value", {t: "total_value" for t in mvp}, None), ("currency", {t: "currency" for t in mvp}, None),
            ("incoterms", {t: "incoterms" for t in mvp}, None), ("net_weight", {t: "net_weight" for t in mvp}, None),
            ("gross_weight", {t: "gross_weight" for t in mvp}, None),
            ("item_description", None, {t: "col_description" for t in mvp}), ("quantity", None, {"invoice": "col_quantity", "purchase_order": "col_quantity", "packing_slip": "col_shipped"}),
            ("uom", None, {t: "col_unit" for t in mvp})]
    out = {}
    for core, hdr, item in spec:
        row = {}
        for t in mvp:
            if hdr is not None:
                fid = hdr.get(t)
                k = H.get((t, fid)) if fid else None
                if fid is None or k is None:
                    row[t] = "not applicable / not covered"
                    continue
                if fid == "currency":
                    row[t] = {"symbol_kept_as_printed_and_ambiguous": k.get("symbol_kept_as_printed_and_ambiguous", 0), "extracted_code": k.get("extracted_code", 0),
                              "other": {a: b for a, b in k.items() if a.startswith("other:")}, "note": "a bare symbol is never converted (Stage 5)"}
                    continue
                n = sum(k.get(a, 0) for a in ("correct", "wrong", "ambiguous_with_right_value", "ambiguous_without_right_value", "false_absence", "absent_correct", "false_presence", "several_lines_kept", "not_covered"))
                row[t] = {"documents": n, "correct": k.get("correct", 0), "wrong": k.get("wrong", 0),
                          "ambiguous": k.get("ambiguous_with_right_value", 0) + k.get("ambiguous_without_right_value", 0), "false_absence": k.get("false_absence", 0),
                          "absent_correctly": k.get("absent_correct", 0), "false_presence": k.get("false_presence", 0), "several_lines_kept": k.get("several_lines_kept", 0),
                          "source_refs_right/checked": f"{k.get('source_correct', 0)}/{k.get('source_checked', 0)}"}
            else:
                col = item.get(t)
                k = I.get((t, col)) if col else None
                if k is None:
                    row[t] = "not applicable / not covered"
                    continue
                row[t] = {"cells_correct": k.get("correct", 0), "wrong": k.get("wrong", 0), "ambiguous": k.get("ambiguous", 0), "empty": k.get("empty", 0),
                          "no_key": k.get("no_key", 0), "source_refs_right/checked": f"{k.get('source_correct', 0)}/{k.get('source_checked', 0)}"}
        out[core] = row
    return out


def to_jsonable(d):
    return {"|".join(k) if isinstance(k, tuple) else k: dict(v) for k, v in d.items()}


def write_report(set_name, D, H, I, examples, CLS=None, CLS_DETAIL=None, type_method="ml"):
    RESULTS.mkdir(parents=True, exist_ok=True)
    board = core_scoreboard(H, I, D)
    data = {"set": set_name, "type_method": type_method, "splits": SETS[set_name], "answer_keys": "generator labels (not human-reviewed): SYNTHETIC DATASET RESULTS",
            "documents": to_jsonable(D), "classification_accounting": {"|".join(k): dict(v) for k, v in (CLS or {}).items()}, "classification_outcomes_not_reaching_extraction_correctly": CLS_DETAIL or [],
            "header_fields": to_jsonable(H), "items": to_jsonable(I), "core_fields_mvp_types": board,
            "examples_of_errors": {"|".join(k): v[:8] for k, v in examples.items()}}
    suffix = f"_{type_method}"
    (RESULTS / f"extraction_eval_{set_name}{suffix}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    lines = [f"# Extraction evaluation, type decided by `{type_method}`: {set_name} ({', '.join(SETS[set_name])} split{'s' if len(SETS[set_name]) > 1 else ''})", "",
             "**SYNTHETIC DATASET RESULTS.** Answer keys: generator labels of a template-generated dataset (not human-reviewed). Nothing here says how "
             "Extraction performs on real trade documents. 'exact' = compared with the value as printed; 'digits' = the key "
             "is not printed in that form, only digits compared (weaker). Fields and rows are scored only for documents whose type was detected correctly.", "",
             "## Classification accounting (what happened before Extraction)", "",
             "| type | relation to the ML model | documents | correct type | unresolved | wrong (supported type) | wrong (unsupported type) | not understood |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for (t, tag), c in sorted((CLS or {}).items()):
        lines.append(f"| {t} | {tag} | {c['documents']} | {c.get('correct_type', 0)} | {c.get('unresolved', 0)} | {c.get('wrong_supported_type', 0)} | {c.get('wrong_unsupported_type', 0)} | {c.get('not_understood', 0)} |")
    lines += ["", "## Documents", "",
             "| type | documents | statuses |", "|---|---:|---|"]
    for t in TYPES:
        d = D.get(t, {})
        lines.append(f"| {t} | {d.get('documents', 0)} | " + ", ".join(f"{k[7:]} {v}" for k, v in sorted(d.items()) if k.startswith("status:"))
                     + (f"; no answer key {d['no_answer_key']}" if d.get("no_answer_key") else "") + " |")
    lines += ["", "## Header fields", "",
              "| type | field | mode | correct | wrong | ambiguous (right value among alternatives / not) | false absence | absent correctly | false presence | not covered | source refs right/checked |",
              "|---|---|---|---:|---:|---|---:|---:|---:|---:|---|"]
    for (t, f), k in sorted(H.items()):
        if f == "currency":
            continue
        mode = "/".join(m[5:] for m in k if m.startswith("mode:"))
        lines.append(f"| {t} | {f} | {mode} | {k.get('correct', 0)} | {k.get('wrong', 0)} | {k.get('ambiguous_with_right_value', 0)} / "
                     f"{k.get('ambiguous_without_right_value', 0)} | {k.get('false_absence', 0)} | {k.get('absent_correct', 0)} | "
                     f"{k.get('false_presence', 0)} | {k.get('not_covered', 0)} | {k.get('source_correct', 0)}/{k.get('source_checked', 0)} |")
    lines += ["", "## Currency (raw mark as printed; never converted to a code)", "", "| type | outcome counts |", "|---|---|"]
    for (t, f), k in sorted(H.items()):
        if f == "currency":
            lines.append(f"| {t} | " + ", ".join(f"{a} {b}" for a, b in sorted(k.items()) if not a.startswith("mode")) + " |")
    lines += ["", "## Item rows", "", "| type | documents | rows (key / found) | documents with equal row count | rows checked | rows with every checked cell right | alignment outcomes per document |",
              "|---|---:|---|---:|---:|---:|---|"]
    for (t, c), k in sorted(I.items()):
        if c == "_rows":
            al = ", ".join(f"{a[10:]} {b}" for a, b in sorted(k.items()) if a.startswith("alignment:"))
            lines.append(f"| {t} | {k['documents']} | {k['gt_rows']} / {k['found_rows']} | {k['row_count_equal']} | {k.get('rows_checked', 0)} | "
                         f"{k.get('rows_all_cells_right', 0)} | {al} |")
    lines += ["", "## Item columns", "", "| type | column | correct | wrong | ambiguous | empty | source refs right/checked |", "|---|---|---:|---:|---:|---:|---|"]
    for (t, c), k in sorted(I.items()):
        if c != "_rows":
            lines.append(f"| {t} | {c} | {k.get('correct', 0)} | {k.get('wrong', 0)} | {k.get('ambiguous', 0)} | {k.get('empty', 0)} | "
                         f"{k.get('source_correct', 0)}/{k.get('source_checked', 0)} |")
    lines += ["", "## Error examples (first ones per field; full list in the JSON)", ""]
    for (t, f), v in sorted(examples.items()):
        lines.append(f"- {t} / {f}: " + "; ".join(str(x) for x in v[:3]))
    (RESULTS / f"extraction_eval_{set_name}{suffix}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Extraction 0.1 evaluation against generator answer keys (evaluation only).")
    parser.add_argument("--set", required=True, choices=sorted(SETS))
    parser.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"),
                        help="ml = the ACTIVE classifier (default); rules_baseline = the experimental baseline, for comparison")
    parser.add_argument("--models-dir", help="ML bundle folder (default: the active primary bundle)")
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        D, H, I, ex, CLS, CLS_DETAIL = evaluate(args.set, args.type_method, args.models_dir)
    except RuntimeError as err:
        sys.exit(f"ERROR: {err}")
    if args.no_write:
        print(json.dumps({"documents": to_jsonable(D), "header": to_jsonable(H), "items": to_jsonable(I),
                          "examples": {"|".join(k): v[:5] for k, v in ex.items()}}, indent=1, ensure_ascii=False))
    else:
        print(write_report(args.set, D, H, I, ex, CLS, CLS_DETAIL, args.type_method))


if __name__ == "__main__":
    main()

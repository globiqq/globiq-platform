"""Reproduce the three known Extraction/Understanding defects F-1, F-2, F-3 through the ACTIVE chain (ML type) and measure their footprint.

DIAGNOSTIC ONLY: nothing is fixed, tuned or written to the pipeline. Answer keys (generator labels) are read only to count affected documents.

  F-1  party heading and its address in ONE block: the address ends up inside the party name (synthetic PDF; the dataset never prints this layout)
  F-2  the Belgian legal form SPRL is not in `issuer_evidence.legal_forms`: the issuer stays `ambiguous` (real: train__credit_note__12)
  F-3  a column heading wrapped into two blocks ("Weight" / "(kg)"): an unknown column and an ambiguous row (real: validation__shipping_order__0)

For F-2 and F-3 the footprint is counted over all documents that have an answer key (the 628 documents of the extraction evaluation).

Run (from the project root; no network):
    python ragab_nlp/evaluation/extraction_known_defects_check.py
"""
import sys

sys.dont_write_bytecode = True

import json
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "extraction"))
sys.path.insert(0, str(ROOT / "reading"))
import extraction_stage  # noqa: E402
import pipeline  # noqa: E402
import reading_stage  # noqa: E402

CACHE = Path(tempfile.gettempdir()) / "ragab_nlp_eval_cache"
TRUTH = Path(tempfile.gettempdir()) / "ragab_nlp_truth_cache"
SYNTH = ROOT.parent / "manual_review_output" / "synthetic_pdfs" / "synth_invoice_heading_address_one_block.pdf"
TYPES = ("invoice", "purchase_order", "packing_slip", "shipping_order", "credit_note", "goods_received_note")


def run(reading, config, loaded):
    und = pipeline.understand(reading, config)
    return und, extraction_stage.extract(reading, und, loaded)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    config = pipeline.load_config()                       # the ACTIVE ML classifier
    base = pipeline.load_config(type_method="rules_baseline")
    loaded = extraction_stage.load_rules()
    out = {}

    # ---------------- F-1 (synthetic)
    if SYNTH.exists():
        reading = reading_stage.read_document(reading_stage.local_pdf_record(SYNTH))
        res = {}
        for label, cfg in (("active_ml", config), ("rules_baseline", base)):
            und, ext = run(reading, cfg, loaded)
            tr = und["type_resolution"]
            buyer = ((und.get("parties") or {}).get("roles", {}).get("buyer") or {}).get("candidates") or []
            f = ext["header_fields"].get("buyer_name", {})
            res[label] = {"type": tr["detected_type"], "type_status": tr["status"], "extraction_status": ext["status"],
                          "buyer_name_state": f.get("state"), "buyer_name_raw": f.get("raw_value"),
                          "buyer_candidate_name_text": [c.get("name_text") or c.get("name_line") for c in buyer][:2]}
        out["F-1"] = {"document": "SYNTHETIC synth_invoice_heading_address_one_block.pdf", **res,
                      "reproduced": any(r["buyer_name_raw"] and "\n" in str(r["buyer_name_raw"]) for r in res.values())}
    else:
        out["F-1"] = {"note": "synthetic PDF not found; run evaluation/manual_review/make_synthetic_pdfs.py"}

    # ---------------- F-2 and F-3: the named documents, then the footprint
    def doc(key):
        return json.loads((CACHE / f"{key}.json").read_text(encoding="utf-8"))
    und, ext = run(doc("train__credit_note__12"), config, loaded)
    f = ext["header_fields"].get("supplier_name", {})
    out["F-2_named_document"] = {"document": "train__credit_note__12", "type": und["type_resolution"]["detected_type"], "supplier_name_state": f.get("state"),
                                 "raw": f.get("raw_value"), "alternatives": f.get("alternatives"), "issuer_outcome": ((und.get("parties") or {}).get("issuer") or {}).get("outcome")}
    und, ext = run(doc("validation__shipping_order__0"), config, loaded)
    rows = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
    cols = [c for ch in ext["items"] for c in ch["column_ids"]]
    out["F-3_named_document"] = {"document": "validation__shipping_order__0", "type": und["type_resolution"]["detected_type"], "columns": cols,
                                 "rows": len(rows), "rows_ambiguous": sum(r["alignment"] == "ambiguous" for r in rows), "rows_unaligned": sum(r["alignment"] == "unaligned" for r in rows)}

    legal = defaultdict(lambda: Counter())
    sprl_by_type = defaultdict(Counter)
    amb_rows = defaultdict(Counter)
    unknown_col = Counter()
    docs = Counter()
    wrapped_names = Counter()
    for tf in sorted(TRUTH.glob("*.json")):
        t = tf.name.split("__")[1]
        if t not in TYPES or not (CACHE / tf.name).exists():
            continue
        truth = json.loads(tf.read_text(encoding="utf-8"))
        reading = json.loads((CACHE / tf.name).read_text(encoding="utf-8"))
        und, ext = run(reading, config, loaded)
        if ext["document_identity"]["document_type"] != t or ext["status"] not in ("extracted", "partial"):
            continue                                                       # classification outcome, not an extraction defect
        docs[t] += 1
        rd = truth["rendered"]
        sup_key = {"purchase_order": "vendor", "goods_received_note": "supplier"}.get(t, "issuer" if t in ("invoice", "credit_note", "packing_slip") else None)
        name = rd.get(f"parties.{sup_key}.name") if sup_key else None        # the same answer-key field the main evaluation uses
        f = ext["header_fields"].get("supplier_name")
        if name and f:
            form = name.split()[-1].strip(".,") if name.split() else ""
            legal[form][f["state"]] += 1
            if form == "SPRL":
                sprl_by_type[t][f["state"]] += 1
            raw = f.get("raw_value")
            if f["state"] == "extracted" and " ".join(str(raw).split()) != " ".join(name.split()):
                wrapped_names[t] += 1                                          # extracted, but not equal to the printed name (e.g. a wrapped name)
        rws = [r for c in ext["items"] for r in c["rows"] if r["kind"] == "row"]
        amb_rows[t]["rows"] += len(rws)
        amb_rows[t]["ambiguous"] += sum(r["alignment"] == "ambiguous" for r in rws)
        amb_rows[t]["unaligned"] += sum(r["alignment"] == "unaligned" for r in rws)
        if any(c is None for ch in ext["items"] for c in ch["column_ids"]):          # an item column whose heading was not recognised
            unknown_col[t] += 1
    out["F-2_footprint_supplier_name_state_by_issuer_legal_form"] = {k: dict(v) for k, v in sorted(legal.items())}
    out["F-2_SPRL_supplier_name_state_by_type"] = {t: dict(v) for t, v in sprl_by_type.items()}
    out["supplier_names_extracted_but_different_from_the_printed_name_by_type (wrapped names)"] = dict(wrapped_names)
    out["F-3_footprint_item_rows_by_type"] = {t: dict(v) for t, v in amb_rows.items()}
    out["F-3_documents_with_an_unknown_item_column"] = dict(unknown_col)
    out["documents_scored_by_type"] = dict(docs)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    (ROOT / "evaluation" / "results" / "extraction_known_defects_check.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

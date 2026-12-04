"""Stage 04 - Extraction (version 0.1: deterministic, text-layer PDFs only).

Input: a Reading result (Stage 02) and its Understanding result (Stage 03). Output: CANDIDATE field values, exactly as
printed, with the references Stage 06 Evidence will need (document id, page, block order, quote, block box, zone,
region, method, alternatives). Components:

  E1 candidate_matcher.py  printed headings paired with the value next to them
  E2 header_fields.py      header fields per document type, party names from Understanding's roles, currency as
                           printed, Incoterms only under its heading, field states
  E3 line_items.py         item rows: cells to columns without silent shifting, detail lines, multi-page tables

Rules (config/extraction_rules.json, proposal): only the six supported types are extracted (invoice, purchase order,
packing slip, shipping order, credit note, GRN). An unresolved document type gives NO field claims (the meaning of a
heading depends on the type); the heading/value pairs found are still listed under `candidates` for review. Pages that
were not processed make absence unclaimable (not_processed_failed, FS3). A field a type does not cover has no state.

Not here (later stages): normalization of dates, amounts, units and currencies (Interpretation), final evidence linking
(Evidence), the final result (Output), any comparison or reconciliation. No OCR, no ML, no network.

Run (from the project root):
    python ragab_nlp/extraction/extraction_stage.py --pdf some.pdf --summary
    python ragab_nlp/extraction/extraction_stage.py --reading-json reading.json --out extraction.json
    python ragab_nlp/extraction/extraction_stage.py --from-dataset --config invoice --offset 0 --summary
"""
import sys

sys.dont_write_bytecode = True

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "understanding"))
import candidate_matcher  # noqa: E402
import header_fields  # noqa: E402
import line_items  # noqa: E402

CONFIG_DIR = ROOT / "config"
VERSION = "0.1"


def load_rules(config_dir=CONFIG_DIR):
    config_dir = Path(config_dir)
    rules = json.loads((config_dir / "extraction_rules.json").read_text(encoding="utf-8"))
    catalog = json.loads((config_dir / "field_catalog.json").read_text(encoding="utf-8"))
    basis = {}
    for key in ("core_fields", "additional_fields", "ui_pending_fields", "type_specific_fields"):
        for f in catalog[key]:
            basis[f["id"]] = f["basis"]
    basis[catalog["total_weight_field"]["id"]] = catalog["total_weight_field"]["basis"]
    return {"rules": rules, "basis": basis}


def _item_field_states(chains, coverage_items, pages_skipped):
    """Per row: the core item fields the type covers, with a state even when the column does not exist."""
    for chain in chains:
        present_fields = set()
        for c in chain["columns"]:
            present_fields.add(c["column"])
        for row in chain["rows"]:
            if row["kind"] != "row":
                continue
            row["covered_fields"] = {}
            for fid in coverage_items:
                if fid in row["fields"]:
                    cell = row["fields"][fid]
                    row["covered_fields"][fid] = {"state": cell["state"], "raw_value": cell.get("raw_value"),
                                                  "alternatives": cell.get("alternatives")}
                elif row["alignment"] == "unaligned":
                    row["covered_fields"][fid] = {"state": "ambiguous", "raw_value": None,
                                                  "ambiguity_reason": "the row's cells could not be aligned with the columns; raw cells are kept"}
                elif any(cell.get("state") == "ambiguous" and cell.get("field_id") == fid for cell in row["cells"]):
                    row["covered_fields"][fid] = {"state": "ambiguous", "raw_value": None}
                else:
                    note = ("no column for this field in the table" if fid not in {c.get("field_id") for c in row["cells"]}
                            else "the cell is empty")
                    if fid == "quantity" and any(c.get("field_id", "") and c["field_id"].startswith("quantity_") for c in row["cells"]):
                        note += "; the table has separate quantity columns (ordered/shipped/received/...): they are separate fields and are not copied into quantity (guide 6.4)"
                    row["covered_fields"][fid] = {"state": "not_present", "raw_value": None, "basis": note}


def extract(reading, understanding, loaded):
    rules, basis = loaded["rules"], loaded["basis"]
    result = {"stage": "extraction", "version": VERSION, "status": None, "reason": None,
              "document_id": reading.get("document_id"), "source": reading.get("source"),
              "config_version": rules.get("config_version"),
              "document_identity": {"document_type": None, "type_source": None, "type_status": None, "document_reference": None,
                                    "document_version": None, "document_version_note": "not supplied by Intake; the application supplies it"},
              "header_fields": {}, "items": [], "candidates": [], "unmapped_candidates": [], "coverage": {},
              "notes": [], "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
    if understanding.get("status") != "understood":
        result.update(status="not_processed", reason=understanding.get("reason") or "not_understood")
        result["notes"].append("Understanding did not run on readable text; no field is claimed present or absent (FS3).")
        return result
    tr = understanding.get("type_resolution") or {}
    doc_type = tr.get("detected_type")
    declared = (tr.get("declared_type") or {}).get("canonical")
    result["document_identity"].update(document_type=doc_type, type_source="auto_detected" if doc_type else None,
                                       type_status=tr.get("status"), type_conflict=tr.get("conflict"),
                                       declared_type=declared)
    candidates = candidate_matcher.find_candidates(reading, understanding)
    result["candidates"] = [{k: c[k] for k in ("label_id", "label_quote", "value_raw", "method", "page_number")}
                            | {"evidence": c["value_evidence"] or c["label_evidence"]} for c in candidates]
    pages_skipped = [p["page_number"] for p in understanding["input"]["pages_skipped"]]
    if doc_type is None:
        result.update(status="type_unresolved", reason="document type unresolved")
        result["notes"].append("The meaning of a heading depends on the document type, so no field is assigned. "
                               "The heading/value pairs found are listed under 'candidates' for review.")
        return result
    if doc_type not in rules["supported_types"]:
        result.update(status="unsupported_type", reason=f"{doc_type} is not covered by Extraction {VERSION}")
        result["coverage"] = {"type": doc_type, "header": [], "item": [], "note": "not covered: no field is claimed present or absent"}
        result["notes"].append("Fields of this type are NOT reported as absent: Extraction does not cover this type yet.")
        return result
    if declared and declared != doc_type:
        result["notes"].append(f"Declared type '{declared}' conflicts with the detected type '{doc_type}'; extraction follows the "
                               "detected type and records the conflict (it is not resolved here).")
    fields = header_fields.extract_header(reading, understanding, candidates, rules, basis, doc_type, pages_skipped)
    result["header_fields"] = fields
    doc_ref = fields.get("document_reference")
    result["document_identity"]["document_reference"] = doc_ref
    chains = line_items.extract_rows(reading, understanding, rules)
    coverage_items = rules["type_coverage"][doc_type]["item"]
    _item_field_states(chains, coverage_items, pages_skipped)
    result["items"] = chains
    result["unmapped_candidates"] = header_fields.unmapped_candidates(candidates, rules, doc_type)
    result["coverage"] = {"type": doc_type, "header": rules["type_coverage"][doc_type]["header"], "item": coverage_items,
                          "not_covered_note": "fields not listed here are not covered for this type: no state is claimed"}
    result["summary"] = {
        "header_states": _count(f["state"] for f in fields.values()),
        "item_tables": len(chains), "item_rows": sum(c["row_count"] for c in chains),
        "row_alignment": _count(r["alignment"] for c in chains for r in c["rows"] if r["kind"] == "row")}
    if not chains:
        result["notes"].append("No item table was found; item fields are not claimed absent from the document.")
    result["status"] = "partial" if pages_skipped else "extracted"
    result["reason"] = f"pages {pages_skipped} not processed" if pages_skipped else "ok"
    return result


def _count(values):
    out = {}
    for v in values:
        out[v] = out.get(v, 0) + 1
    return out


def print_summary(res):
    print(f"{res['document_id']}  {res['status']} ({res['reason']})  type={res['document_identity']['document_type']}")
    for fid, f in sorted(res.get("header_fields", {}).items()):
        alt = f" alternatives={f['alternatives']}" if f.get("alternatives") else ""
        print(f"   {fid:<34} {f['state']:<22} {f.get('raw_value')!r}{alt}")
    for chain in res.get("items", []):
        print(f"   items {chain['table_ids']} rows={chain['row_count']} columns={chain['column_ids']}")
        for row in chain["rows"][:50]:
            vals = {c["column"]: (c.get("raw_value") if c["state"] != "ambiguous" else f"?{c.get('alternatives')}") for c in row["cells"]}
            print(f"      {row['row_id']:<12} {row['alignment']:<10} {vals}")
    for note in res["notes"]:
        print(f"   note: {note}")


def main():
    parser = argparse.ArgumentParser(description="Stage 04 - Extraction 0.1 (candidate field values, raw, with references).")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf")
    src.add_argument("--reading-json")
    src.add_argument("--from-dataset", action="store_true")
    parser.add_argument("--config", help="dataset config(s) to fetch with --from-dataset (never used as the type)")
    parser.add_argument("--split", default="train", choices=("train", "validation", "test"))
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--length", type=int, default=1)
    parser.add_argument("--declared-type")
    parser.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"),
                        help="how Understanding decides the document type: ml = primary (default); rules_baseline = experimental baseline")
    parser.add_argument("--models-dir", help="folder of the trained ML bundle (default: understanding/classification/ml/artifacts/primary)")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    import pipeline as understanding_pipeline   # understanding/pipeline.py (this module is named extraction_stage to avoid the clash)
    try:
        config = understanding_pipeline.load_config(type_method=args.type_method, models_dir=args.models_dir)
    except RuntimeError as err:   # MLClassifierUnavailable: no silent fallback, say how to train
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)
    loaded = load_rules()
    readings = []
    if args.reading_json:
        data = json.loads(Path(args.reading_json).read_text(encoding="utf-8"))
        readings = [(x["reading"] if "reading" in x else x) for x in (data if isinstance(data, list) else [data])]
    else:
        sys.path.insert(0, str(ROOT / "reading"))
        import reading_stage
        if args.pdf:
            readings = [reading_stage.read_document(reading_stage.local_pdf_record(args.pdf))]
        else:
            if not args.config:
                parser.error("--from-dataset needs --config")
            sys.path.insert(0, str(ROOT / "intake"))
            import intake_stage
            for cfg in args.config.split(","):
                for i in range(args.length):
                    readings.append(reading_stage.read_document(intake_stage.run_intake(cfg.strip(), args.split, args.offset + i)))
    results = []
    for r in readings:
        u = understanding_pipeline.understand(r, config, args.declared_type)
        results.append(extract(r, u, loaded))
    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.summary:
        for res in results:
            print_summary(res)
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all(r["status"] in ("extracted", "partial") for r in results) else 1)


if __name__ == "__main__":
    main()

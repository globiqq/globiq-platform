"""Stage 03 - Understanding (Phase 1 deterministic baseline + OI-22 regions + Phase 3 party roles).

Input: the result of Stage 02 Reading (page text, blocks with boxes, tables, page
statuses). Components, in order:

  U0 gate           skip pages that are not text_readable; say why a document cannot be understood
  U1 matching view  derived text for label matching (matching_view.py); raw text untouched
  U3 labels         known English/French labels found per block (label_matcher.py)
  U2b item tables   item-table regions from column headings + geometry (table_regions.py; OI-22 fix)
  U2 zones          position-based zones per block (zone_detector.py), item tables included
  U4 document type  PRIMARY: TF-IDF + Logistic Regression (classification/ml/ml_type_resolver.py), `unresolved` below the
                    stored confidence threshold. The former rule-based classifier (classification/rule_based/)
                    is an EXPERIMENTAL BASELINE only: explicit opt-in, never a fallback
  U5 parties        party regions, issuer, party roles with outcomes, context (party_roles.py; Phase 3)
  regions           what region every block belongs to (regions.py)

Not here: value extraction (Stage 04 Extraction), normalization, units/currency, field
states, OCR, comparison. A document type is never read from the dataset config or file name;
an optional declared type must be passed in explicitly (it comes from the application in the
real system) and is never overwritten.

The document type comes from the trained ML model (classification/ml/artifacts/primary/, trained with
classification/ml/train_primary.py). If that model is missing, load_config raises MLClassifierUnavailable and
says how to train it; nothing else answers in its place. Labels, zones and party roles do not
need the model's type except through `type_resolution`.

Vocabulary and anchors live in config/label_vocabulary.json and config/type_anchors.json (the
anchors are read only by the experimental rule baseline); type names and aliases come from
config/document_types.json.

Run (from the project root; the ML model must be trained first):
    python ragab_nlp/understanding/pipeline.py --pdf some.pdf --summary
    python ragab_nlp/understanding/pipeline.py --reading-json reading.json --summary
    python ragab_nlp/understanding/pipeline.py --from-dataset --config invoice --offset 0 --summary
    python ragab_nlp/understanding/pipeline.py --pdf some.pdf --summary --type-method rules_baseline   # experimental baseline
"""
import sys

sys.dont_write_bytecode = True  # keep the package folders free of __pycache__

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import label_matcher  # noqa: E402
import party_roles  # noqa: E402
import regions as region_assigner  # noqa: E402
import table_regions  # noqa: E402
import type_names  # noqa: E402
import zone_detector  # noqa: E402

CONFIG_DIR = HERE.parent / "config"
ML_DIR = HERE / "classification" / "ml"                 # PRIMARY document-type classifier
RULE_BASED_DIR = HERE / "classification" / "rule_based"  # EXPERIMENTAL baseline (explicit opt-in only)


DEFAULT_TYPE_METHOD = "ml"
TYPE_METHODS = ("ml", "rules_baseline")


def load_config(config_dir=CONFIG_DIR, type_method=DEFAULT_TYPE_METHOD, models_dir=None):
    """Understanding configuration.

    type_method="ml" (default): the primary TF-IDF + Logistic Regression classifier. Raises
        MLClassifierUnavailable (with the training command) if the model is not there.
    type_method="rules_baseline": the experimental rule-based baseline, only when asked for explicitly."""
    if type_method not in TYPE_METHODS:
        raise ValueError(f"unknown type_method {type_method!r}; use one of {TYPE_METHODS}")
    config_dir = Path(config_dir)
    index, vocabulary = label_matcher.load_vocabulary(config_dir / "label_vocabulary.json")
    attrs = {label["id"]: {k: label[k] for k in ("section", "refers_to") if k in label} for label in vocabulary["labels"]}
    config = {"index": index, "vocabulary": vocabulary, "prefixes": label_matcher.load_prefixes(vocabulary),
              "label_attrs": {k: v for k, v in attrs.items() if v},
              "lexicon": table_regions.build_lexicon(vocabulary),
              "party_rules": party_roles.load_rules(config_dir / "party_role_rules.json"),
              "names": type_names.load_type_names(config_dir / "document_types.json"),
              "type_method": type_method}
    if type_method == "ml":
        sys.path.insert(0, str(ML_DIR))
        import ml_type_resolver   # understanding/classification/ml/ (lazy: label/zone code does not need scikit-learn)
        config["type_resolver"] = ml_type_resolver.build_resolver(models_dir, config_dir / "document_types.json")
    else:
        sys.path.insert(0, str(RULE_BASED_DIR))
        import rule_baseline   # understanding/classification/rule_based/ (imported only when the baseline is requested)
        config["type_resolver"] = rule_baseline.build_resolver(config_dir / "type_anchors.json")
        config["anchors"] = config["type_resolver"].anchors
    return config


HINT_KINDS = ("document_title", "supporting", "party_label")   # the language hint uses these kinds only (as in Phase 1.1)


MIXED_MIN_MINORITY = 2     # a second language needs at least this many distinct labels ...
MIXED_MIN_SHARE = 0.25     # ... and at least this share of all language-specific labels to make the hint "mixed"


def language_hint(matches):
    """Language hint from labels that exist in only ONE language of the vocabulary (shared texts are ignored).
    One stray label of the other language does not turn a document into 'mixed'. A hint, not a language detection."""
    seen = {(m["page_number"], m["block_order"], m["label_id"], m["language"]) for m in matches}
    counts = {lang: sum(1 for s in seen if s[3] == lang) for lang in ("en", "fr")}
    total = counts["en"] + counts["fr"]
    if total == 0:
        hint = "unknown"
    else:
        major = "en" if counts["en"] >= counts["fr"] else "fr"
        minor = min(counts.values())
        hint = "mixed" if (minor >= MIXED_MIN_MINORITY and minor / total >= MIXED_MIN_SHARE) else major
        if counts["en"] == counts["fr"] and hint != "mixed":
            hint = "unknown"  # one label each: no basis to prefer a language
    return {"hint": hint, "label_counts": counts,
            "basis": f"labels that exist in only one language of the vocabulary; 'mixed' needs at least {MIXED_MIN_MINORITY} "
                     f"labels of the minority language and {int(MIXED_MIN_SHARE * 100)}% of the total; a hint, not a language detection"}


def understand(reading, config, declared_type=None):
    """Understanding result for one Reading result. Never raises on unusable input; says why instead."""
    result = {"stage": "understanding", "phase": "1 - zones/labels; type by ML (primary) or rules (experimental baseline); 3 - party roles (proposal)", "status": None, "reason": None,
              "document_id": reading.get("document_id"), "source": reading.get("source"),
              "config_version": config["vocabulary"].get("config_version"),
              "input": {"reading_status": reading.get("status"), "page_count": reading.get("page_count"),
                        "pages_used": [], "pages_skipped": []},
              "type_resolution": None, "language": None, "pages": [], "item_tables": [], "parties": None, "notes": [],
              "processed_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}

    # U0 gate
    if reading.get("status") in ("not_read", "failed") or not reading.get("pages"):
        result.update(status="not_understood", reason="reading_not_available")
        result["notes"].append(f"Reading status is '{reading.get('status')}': {reading.get('failure')}")
        return result
    usable = [p for p in reading["pages"] if p.get("status") == "text_readable"]
    result["input"]["pages_used"] = [p["page_number"] for p in usable]
    # provenance of the text each used page came from: "text_layer" (a plain Reading page has no field, so it is native PDF text) or "ocr"
    result["input"]["page_sources"] = {p["page_number"]: p.get("text_source") or "text_layer" for p in usable}
    result["input"]["pages_skipped"] = [{"page_number": p["page_number"], "status": p.get("status"),
                                         "needs_ocr": p.get("needs_ocr"),
                                         **({"text_source": p["text_source"]} if "text_source" in p else {})}   # only merged pages carry it
                                        for p in reading["pages"] if p.get("status") != "text_readable"]
    if not usable:
        needs_ocr = any(p.get("needs_ocr") in ("yes", "possible") for p in reading["pages"])
        result.update(status="not_understood", reason="needs_ocr" if needs_ocr else "no_readable_text")
        result["notes"].append("No page has a readable text layer. This does not mean the fields are missing: "
                               "the pages may need OCR (Asmaa's path).")
        return result
    if result["input"]["pages_skipped"]:
        result["notes"].append("Pages that are not text_readable were skipped, not treated as empty: "
                               + str([s["page_number"] for s in result["input"]["pages_skipped"]]))

    # U3 labels, U2b item tables, U2 zones
    matches = []
    for page in usable:
        matches += label_matcher.match_labels(page, config["index"], config.get("prefixes", ()))
    for m in matches:                       # only the labels added for Phase 3 / Extraction carry these attributes
        m.update(config.get("label_attrs", {}).get(m["label_id"], {}))
    item_tables = table_regions.find_item_tables(usable, config["lexicon"]) if "lexicon" in config else []
    zones = zone_detector.detect_zones(usable, item_tables)
    result["language"] = language_hint([m for m in matches if m["kind"] in HINT_KINDS])

    # U4 type: the resolver in the config decides (ML by default). There is no fallback between resolvers.
    resolver = config.get("type_resolver")
    if resolver is None:
        raise ValueError("this config has no type_resolver; build it with pipeline.load_config(...)")
    declared = type_names.canonical_type(declared_type, config["names"])
    result["type_resolution"] = resolver(pages=usable, matches=matches, zones=zones,
                                         declared_given=declared_type, declared_canonical=declared, config=config)

    # U5 parties and regions (Phase 3)
    result["item_tables"] = item_tables
    if "party_rules" in config:
        table_blocks = frozenset(table_regions.block_roles(item_tables))
        result["parties"] = party_roles.understand_parties(usable, matches, item_tables, zones, result["type_resolution"],
                                                           config["party_rules"], table_blocks)
        block_regions = region_assigner.assign_regions(usable, zones, matches, item_tables, result["parties"])
        for page in usable:
            for e in zones[page["page_number"]]:
                e["region"] = block_regions[page["page_number"]].get(e["block_order"], {"type": "unassigned"})
    result["pages"] = [{"page_number": p["page_number"], "zones": zones[p["page_number"]],
                        "label_matches": [m for m in matches if m["page_number"] == p["page_number"]]}
                       for p in usable]
    result["status"], result["reason"] = "understood", "ok"
    return result


def print_summary(res):
    print(f"{res['document_id']}  {res['status']} ({res['reason']})")
    for note in res["notes"]:
        print(f"   note: {note}")
    tr = res["type_resolution"]
    if not tr:
        return
    print(f"   type: {tr['status']} -> {tr['detected_type']}   ({tr['reason']})   declared check: {tr['declared_type']['check']}")
    if tr.get("ml"):
        ml = tr["ml"]
        print(f"   ml: {ml['predicted_type']} p={ml['probability']} (threshold {tr['decision_rule']['min_probability']}, "
              f"model {ml['model_version']}; probabilities are not calibrated)")
    for c in tr["candidates"][:3]:
        ev = "; ".join(f"{e['role']}:{e['label_id']}@p{e['page_number']}b{e['block_order']}" for e in c["evidence"][:4])
        print(f"      candidate {c['type']:<24} score={c['score']:<5} {ev}")
    zones = {}
    for page in res["pages"]:
        for z in page["zones"]:
            zones[z["zone"]] = zones.get(z["zone"], 0) + 1
    print(f"   language hint: {res['language']['hint']} {res['language']['label_counts']}   zones: {zones}")


def main():
    parser = argparse.ArgumentParser(description="Stage 03 - Understanding (Phase 1: zones, labels, document type).")
    src = parser.add_mutually_exclusive_group(required=True)
    src.add_argument("--pdf", help="read a local PDF with Reading, then understand it")
    src.add_argument("--reading-json", help="JSON written by reading_stage.py --out")
    src.add_argument("--from-dataset", action="store_true", help="Intake -> Reading -> Understanding on dataset documents")
    parser.add_argument("--config", help="dataset config(s), comma separated (with --from-dataset). Used only to fetch; never as the type")
    parser.add_argument("--split", default="train", choices=("train", "validation", "test"))
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--length", type=int, default=1)
    parser.add_argument("--declared-type", help="declared document type to compare with (as the application would supply it)")
    parser.add_argument("--type-method", default=DEFAULT_TYPE_METHOD, choices=TYPE_METHODS,
                        help="ml = primary classifier (default); rules_baseline = experimental baseline, comparison only")
    parser.add_argument("--models-dir", help="folder of the trained ML bundle (default: understanding/classification/ml/artifacts/primary)")
    parser.add_argument("--summary", action="store_true")
    parser.add_argument("--out")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        config = load_config(type_method=args.type_method, models_dir=args.models_dir)
    except RuntimeError as err:   # MLClassifierUnavailable: say how to train it, exit 2, no fallback
        print(f"ERROR: {err}", file=sys.stderr)
        sys.exit(2)

    readings = []
    if args.reading_json:
        loaded = json.loads(Path(args.reading_json).read_text(encoding="utf-8"))
        readings = [(x["reading"] if "reading" in x else x) for x in (loaded if isinstance(loaded, list) else [loaded])]
    else:
        sys.path.insert(0, str(HERE.parent / "reading"))
        import reading_stage
        if args.pdf:
            readings = [reading_stage.read_document(reading_stage.local_pdf_record(args.pdf))]
        else:
            if not args.config:
                parser.error("--from-dataset needs --config")
            sys.path.insert(0, str(HERE.parent / "intake"))
            import intake_stage
            for cfg in args.config.split(","):
                for i in range(args.length):
                    readings.append(reading_stage.read_document(
                        intake_stage.run_intake(cfg.strip(), args.split, args.offset + i)))

    results = [understand(r, config, args.declared_type) for r in readings]
    if args.out:
        Path(args.out).write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.summary:
        for r in results:
            print_summary(r)
    else:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    sys.exit(0 if all(r["status"] == "understood" for r in results) else 1)


if __name__ == "__main__":
    main()

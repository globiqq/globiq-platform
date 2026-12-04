"""Stage 06 - Evidence (graduation MVP, evidence rules ev-0.1.0).

Input : the Interpretation result (candidates + the references Extraction produced), the Reading result of the SAME document (page / block / text / box ground
        truth + the source digest recorded by Intake) and the Extraction result (to check that Interpretation preserved every reference). The PDF is OPTIONAL (digest re-check).
Output: one evidence record per field, field line (instance) and item cell, each with: deterministic evidence id, document identity bound to the exact content digest,
        the candidate (raw value, interpreted value, both statuses), every source reference with its own validation checks, an evidence status and provenance.

What this stage is NOT (owner decisions E1-E7, 2026-11-29): it does not match documents, does not produce findings, does not run business rules, does not approve anything,
does not change or invent a value, a reference, a box or a quote, and does not re-extract text. `location_verified` means ONLY that the cited location exists in Reading and
agrees with the quote and the candidate; it never means the value is true or approved. Value status (extraction / interpretation) and evidence status are kept separate.
The output is deterministic (no timestamps). Boxes are BLOCK-level: they mark the whole text block that contains the value, not the value itself.

Run (from the project root; the ML model must be trained, as for Extraction):
    python ragab_nlp/evidence/evidence_stage.py --pdf ragab_nlp/evaluation/manual_review/demo_pdfs/demo_B_purchase_order.pdf --summary
    python ragab_nlp/evidence/evidence_stage.py --reading-json r.json --extraction-json e.json --interpretation-json i.json --source-pdf p.pdf --report-dir out --out evidence.json
"""
import sys

sys.dont_write_bytecode = True

import argparse
import copy
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RULES_PATH = ROOT / "config" / "evidence_rules.json"
VERSION = "0.1"
STATUSES = ("location_verified", "location_partially_verified", "invalid_reference", "missing_evidence", "not_required", "not_available")
_RANK = {"location_verified": 0, "location_partially_verified": 1, "invalid_reference": 2}
HEX64 = re.compile(r"^[0-9a-f]{64}$")


def load_rules(path=None):
    return json.loads(Path(path or RULES_PATH).read_text(encoding="utf-8"))


# ------------------------------------------------------------------------------------------------------------ small helpers
def _canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _hash(prefix, obj):
    return prefix + hashlib.sha256(_canon(obj).encode("utf-8")).hexdigest()[:16]


def _norm(text):
    return " ".join(str(text).split()) if text is not None else ""


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _as_list(evidence):
    if evidence is None:
        return []
    return list(evidence) if isinstance(evidence, list) else [evidence]


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def _round_box(b):
    return [round(float(v), 3) for v in b] if isinstance(b, (list, tuple)) and len(b) == 4 and all(_num(v) for v in b) else b


# ------------------------------------------------------------------------------------------------------------ one reference
def _check(checks, cid, result, detail):
    checks.append({"check": cid, "result": result, "detail": detail})


def reference_id(ref, digest, document_id):
    if not isinstance(ref, dict):
        return _hash("ref_", {"scheme": "ev-id-1", "source_digest": digest, "document_id": document_id, "invalid": _canon(ref)})
    core = {"scheme": "ev-id-1", "source_digest": digest, "document_id": document_id, "page_number": ref.get("page_number"),
            "block_orders": ref.get("block_orders"), "block_no": ref.get("block_no"), "bbox": _round_box(ref.get("bbox")), "quote": ref.get("quote")}
    return _hash("ref_", core)


def check_reference(ref, ctx, raw_value, rules):
    """All checks for ONE reference. Returns (status, checks). Never raises; a malformed reference is an invalid reference."""
    checks = []
    if not isinstance(ref, dict):
        _check(checks, "EV-01", "fail", f"the reference is not an object ({type(ref).__name__})")
        return "invalid_reference", checks
    tol = rules["tolerances"]
    # EV-01 document identity
    rid = ref.get("document_id")
    if rid is None:
        _check(checks, "EV-01", "fail", "the reference carries no document id (required by the approved evidence_reference contract)")
    elif rid != ctx["document_id"]:
        _check(checks, "EV-01", "fail", f"the reference names document {rid!r}, Reading is document {ctx['document_id']!r}")
    else:
        _check(checks, "EV-01", "pass", "same document id as Reading")
    # EV-02 source digest
    if ctx["digest_state"] == "file_mismatch":
        _check(checks, "EV-02", "fail", f"the PDF file given has SHA-256 {ctx['file_sha256']}; the evidence is bound to {ctx['digest']}: a different source")
    elif ctx["digest_state"] == "missing":
        _check(checks, "EV-02", "unavailable", "Reading carries no valid content digest: the evidence cannot be bound to an exact source")
    elif ctx["digest_state"] == "file_verified":
        _check(checks, "EV-02", "pass", "bound to the content digest recorded by Intake; the PDF file was re-hashed and matches")
    else:
        _check(checks, "EV-02", "pass", "bound to the content digest recorded by Intake and carried by Reading; the PDF file was not re-hashed in this run")
    # EV-03 version
    ver, app = ref.get("document_version"), ctx["application_version"]
    if ver is None:
        if app is None:
            _check(checks, "EV-03", "not_applicable", "no application document version is supplied; the content digest is the version token of this MVP")
        else:
            _check(checks, "EV-03", "unavailable", f"an application version {app!r} is supplied but the reference does not name one")
    elif ver != app:
        _check(checks, "EV-03", "fail", f"the reference names version {ver!r}; the evidence is bound to application version {app!r} and digest {ctx['digest']}")
    else:
        _check(checks, "EV-03", "pass", f"version {ver!r} agrees")
    # EV-04 page
    pn = ref.get("page_number")
    page = ctx["pages"].get(pn) if isinstance(pn, int) and not isinstance(pn, bool) else None
    if page is None:
        _check(checks, "EV-04", "fail", f"page {pn!r} does not exist in Reading (pages 1..{ctx['page_count']})")
    else:
        _check(checks, "EV-04", "pass", f"page {pn} exists")
    # EV-05 text layer / EV-11 rotation
    if page is None:
        for cid in ("EV-05", "EV-11"):
            _check(checks, cid, "unavailable", "the page does not exist")
    else:
        src = ref.get("text_source")
        if page.get("status") != "text_readable" or src not in (None, "text_layer"):
            _check(checks, "EV-05", "unavailable", f"page status '{page.get('status')}', text source '{src}': not a plain text-layer page; coordinates between text layer and OCR are not agreed (OI-14)")
        else:
            _check(checks, "EV-05", "pass", "text-layer page")
        if page.get("rotation", 0):
            _check(checks, "EV-11", "unavailable", f"page rotation {page['rotation']}: boxes are in unrotated space (OI-25); the location cannot be shown on the page")
        else:
            _check(checks, "EV-11", "pass", "rotation 0")
    # EV-06 blocks / EV-12 single block
    orders = ref.get("block_orders")
    blocks = []
    if page is None:
        _check(checks, "EV-06", "unavailable", "the page does not exist")
        _check(checks, "EV-12", "unavailable", "the page does not exist")
    else:
        by_order = {b["order"]: b for b in page.get("blocks", [])}
        if not isinstance(orders, list) or not orders or not all(isinstance(o, int) and not isinstance(o, bool) for o in orders):
            _check(checks, "EV-06", "fail", f"block_orders {orders!r} is not a non-empty list of block numbers")
        else:
            missing = [o for o in orders if o not in by_order or by_order[o].get("type") != "text"]
            if missing:
                _check(checks, "EV-06", "fail", f"block(s) {missing} do not exist as text blocks on page {pn} (it has {len(by_order)} blocks)")
            else:
                blocks = [by_order[o] for o in orders]
                bn = ref.get("block_no")
                if bn is not None and len(blocks) == 1 and blocks[0].get("block_no") != bn:
                    _check(checks, "EV-06", "fail", f"block_no {bn} differs from Reading's block_no {blocks[0].get('block_no')} for block {orders[0]}")
                    blocks = []
                else:
                    _check(checks, "EV-06", "pass", f"block(s) {orders} exist on page {pn}")
        if isinstance(orders, list) and len(orders) == 1:
            _check(checks, "EV-12", "pass", "one block")
        elif isinstance(orders, list) and len(orders) > 1:
            _check(checks, "EV-12", "unavailable", f"the reference cites {len(orders)} blocks: only the union box can be verified, not which part carries the value")
        else:
            _check(checks, "EV-12", "unavailable", "no block cited")
    # EV-07 box in page / EV-08 box = blocks
    bbox = ref.get("bbox")
    if bbox is None:
        _check(checks, "EV-07", "unavailable", "no box: the location is explicitly unavailable (allowed by the contract; page-level support only)")
    elif not (isinstance(bbox, (list, tuple)) and len(bbox) == 4 and all(_num(v) for v in bbox)) or not (bbox[0] < bbox[2] and bbox[1] < bbox[3]):
        _check(checks, "EV-07", "fail", f"box {bbox!r} is not four finite numbers with x0<x1 and y0<y1")
    elif page is None:
        _check(checks, "EV-07", "unavailable", "the page does not exist")
    else:
        t = tol["bbox_in_page_points"]
        if bbox[0] < -t or bbox[1] < -t or bbox[2] > page["width"] + t or bbox[3] > page["height"] + t:
            _check(checks, "EV-07", "fail", f"box {_round_box(bbox)} lies outside the page ({page['width']:.1f} x {page['height']:.1f} pt)")
        else:
            _check(checks, "EV-07", "pass", "box inside the page")
    if bbox is None:
        _check(checks, "EV-08", "unavailable", "no box")
    elif not blocks:
        _check(checks, "EV-08", "unavailable", "the cited block(s) could not be resolved")
    elif not (isinstance(bbox, (list, tuple)) and len(bbox) == 4 and all(_num(v) for v in bbox)):
        _check(checks, "EV-08", "fail", "malformed box")
    else:
        union = [min(b["bbox"][0] for b in blocks), min(b["bbox"][1] for b in blocks), max(b["bbox"][2] for b in blocks), max(b["bbox"][3] for b in blocks)]
        t = tol["bbox_equals_block_points"]
        if all(abs(a - b) <= t for a, b in zip(bbox, union)):
            _check(checks, "EV-08", "pass", "box equals the Reading block box" if len(blocks) == 1 else "box equals the union of the cited Reading block boxes")
        else:
            _check(checks, "EV-08", "fail", f"box {_round_box(bbox)} differs from the Reading block box {_round_box(union)}")
    # EV-09 quote / EV-13 candidate
    quote = ref.get("quote")
    if quote is None or quote == "":
        _check(checks, "EV-09", "unavailable", "no quote (optional in the contract)")
    elif not blocks:
        _check(checks, "EV-09", "unavailable", "the cited block(s) could not be resolved")
    else:
        text = "\n".join(b.get("text") or "" for b in blocks)
        if str(quote) in text:
            _check(checks, "EV-09", "pass", "the quote is in the block text")
        elif _norm(quote) in _norm(text):
            _check(checks, "EV-09", "pass", "the quote is in the block text after collapsing white space")
        else:
            _check(checks, "EV-09", "fail", f"the quote {str(quote)[:60]!r} is not in the text of the cited block(s)")
    if raw_value is None or quote is None or quote == "":
        _check(checks, "EV-13", "not_applicable", "no raw value or no quote to compare")
    elif _norm(raw_value) in _norm(quote) or _norm(quote) in _norm(raw_value):
        _check(checks, "EV-13", "pass", "the raw value and the quote agree")
    else:
        _check(checks, "EV-13", "fail", f"the quote {str(quote)[:50]!r} does not contain the candidate's raw value {str(raw_value)[:50]!r}")
    # EV-10 precision label
    prec = ref.get("location_precision")
    if prec in rules["supported_location_precision"]:
        _check(checks, "EV-10", "pass", "block-level location, as Reading supports")
    else:
        _check(checks, "EV-10", "unavailable", f"location_precision {prec!r}: Reading has block boxes only; nothing finer can be verified")
    results = [c["result"] for c in checks]
    status = "invalid_reference" if "fail" in results else ("location_partially_verified" if "unavailable" in results else "location_verified")
    return status, checks


# ------------------------------------------------------------------------------------------------------------ record assembly
def _target_path(t):
    if t["kind"] == "item_cell":
        return f"item/{t.get('table_id')}/{t.get('row_id')}/{t.get('column_id')}"
    return f"header/{t['field_id']}" + (f"#{t['instance_index']}" if t.get("instance_index") is not None else "")


def _make_record(t, ctx, rules, ext_target, ext_info):
    """t: dict(kind, field_id, ..., raw_value, extraction_state, interp (the Interpretation node), refs (list))."""
    digest, doc = ctx["digest"], ctx["document_id"]
    refs = t["refs"]
    node = t["interp"]
    ref_items = []
    for r in refs:
        status, checks = check_reference(r, ctx, t["raw_value"], rules)
        ref_items.append({"reference_id": reference_id(r, digest, doc), "as_given": copy.deepcopy(r), "reference_status": status, "checks": checks})
    rec_checks = []
    # record-level checks: consistency with Extraction and preservation of the reference
    if ext_target is None:
        _check(rec_checks, "EV-14", "fail", "Extraction has no such field / cell: the candidate cannot be traced to Extraction")
        _check(rec_checks, "EV-15", "fail", "no Extraction target to compare the reference with")
    else:
        if t["raw_value"] == ext_target["raw_value"] and t["extraction_state"] == ext_target["state"]:
            _check(rec_checks, "EV-14", "pass", "raw value and extraction state equal Extraction's")
        else:
            _check(rec_checks, "EV-14", "fail", f"Interpretation holds raw {t['raw_value']!r} / state {t['extraction_state']!r}; Extraction holds raw {ext_target['raw_value']!r} / state {ext_target['state']!r}")
        if _canon(refs) == _canon(_as_list(ext_target["evidence"])):
            _check(rec_checks, "EV-15", "pass", "the reference list is identical to Extraction's" if refs else "no reference in either stage")
        else:
            _check(rec_checks, "EV-15", "fail", "Interpretation's reference list differs from Extraction's: the reference was not preserved")
    if t["kind"] == "item_cell":
        row = ext_info.get("row")
        if row is None or ext_target is None:
            _check(rec_checks, "EV-16", "fail", f"row {t.get('row_id')!r} / column {t.get('column_id')!r} not found in Extraction")
        elif row.get("table_id") != t.get("table_id") or row.get("page_number") != t.get("row_page"):
            _check(rec_checks, "EV-16", "fail", f"table or page of row {t.get('row_id')!r} differs from Extraction (table {row.get('table_id')!r}, page {row.get('page_number')!r})")
        else:
            wrong = [r["as_given"].get("page_number") for r in ref_items if isinstance(r["as_given"], dict) and r["as_given"].get("page_number") != row.get("page_number")]
            if wrong:
                _check(rec_checks, "EV-16", "fail", f"the cell's reference is on page {wrong[0]} but its row is on page {row.get('page_number')}")
            else:
                _check(rec_checks, "EV-16", "pass", "table, row, column and page agree with Extraction")
    state = t["extraction_state"]
    rec_fail = any(c["result"] == "fail" for c in rec_checks)
    if ref_items:
        worst = max((r["reference_status"] for r in ref_items), key=lambda s: _RANK[s])
        status = "invalid_reference" if rec_fail else worst
    elif rec_fail:
        status = "invalid_reference"
    elif state in ("not_present", "not_applicable"):
        status = "not_required"
    elif state == "not_processed_failed":
        status = "not_available"
    else:
        status = "missing_evidence"
    target = {k: t[k] for k in ("kind", "field_id", "instance_index", "table_id", "row_id", "column_id", "original_field_name", "column_label") if k in t}
    target["path"] = _target_path(t)
    distinct = list(dict.fromkeys(r["reference_id"] for r in ref_items))
    evidence_id = _hash("ev_", {"scheme": "ev-id-1", "source_digest": digest, "document_id": doc, "target": target["path"], "references": distinct})
    usable = [r for r in ref_items if r["reference_status"] != "invalid_reference" and isinstance(r["as_given"], dict) and r["as_given"].get("bbox") is not None]
    rec = {
        "evidence_id": evidence_id,
        "target": target,
        "document": {"document_id": doc, "source_digest": digest, "evidence_source_version": ctx["evidence_source_version"], "application_document_version": ctx["application_version"]},
        "candidate": {"raw_value": t["raw_value"], "extraction_state": state, "interpreted_value": node.get("interpreted_value"), "interpreted_type": node.get("interpreted_type"),
                      "interpretation_status": node.get("interpretation_status"), "unit": node.get("unit"), "alternatives": copy.deepcopy(node.get("alternatives") or []),
                      "interpretation_reason": node.get("reason")},
        "value_status": {"extraction_state": state, "interpretation_status": node.get("interpretation_status")},
        "evidence_status": status,
        "location_precision": "block" if usable else "none",
        "references": ref_items,
        "reference_ids": distinct,
        "record_checks": rec_checks,
        "provenance": {"extraction": {"stage_version": ext_info.get("extraction_version"), "config_version": ext_info.get("extraction_config_version"),
                                      "location_methods": sorted({r["as_given"].get("method") for r in ref_items if isinstance(r["as_given"], dict) and r["as_given"].get("method")})},
                       "interpretation": {"stage_version": ctx["interp_version"], "rules_version": node.get("rule_version"), "rule_id": node.get("rule_id")},
                       "reading": {"reader": ctx["reader"]},
                       "evidence": {"stage_version": VERSION, "rules_version": rules["rules_version"]}},
    }
    if t["kind"] == "item_cell" and not ref_items:
        rec["page_context"] = {"page_number": t.get("row_page"), "meaning": "the page of the row in Extraction: context only, NOT evidence (no box, quote or span exists)"}
    if rec_fail:
        rec["note"] = "a record-level check failed: this record cannot be trusted as evidence for the candidate"
    return rec


def _extraction_index(extraction):
    hdr = {}
    for fid, f in (extraction.get("header_fields") or {}).items():
        hdr[fid] = {"node": f, "instances": f.get("instances") or []}
    rows = {}
    for chain in extraction.get("items") or []:
        for row in chain.get("rows", []):
            if row.get("kind") == "row":
                rows[row.get("row_id")] = {"row": row, "cells": {c.get("column"): c for c in row.get("cells", [])}}
    return hdr, rows


def _targets(interp):
    """Interpretation nodes -> flat target list, in the document's own order."""
    out = []
    for fid, f in (interp.get("header_fields") or {}).items():
        if f.get("instances"):
            for i, inst in enumerate(f["instances"]):
                out.append({"kind": "header_field_instance", "field_id": fid, "instance_index": i, "raw_value": inst.get("raw_value"),
                            "extraction_state": inst.get("extraction_state"), "refs": _as_list(inst.get("evidence")), "interp": inst})
        else:
            out.append({"kind": "header_field", "field_id": fid, "raw_value": f.get("raw_value"), "extraction_state": f.get("extraction_state"),
                        "refs": _as_list(f.get("evidence")), "interp": f})
    for chain in interp.get("items") or []:
        for row in chain.get("rows", []):
            for c in row.get("cells", []):
                out.append({"kind": "item_cell", "field_id": c.get("original_field_name") or c.get("field_id"), "column_id": c.get("field_id"), "original_field_name": c.get("original_field_name"),
                            "column_label": c.get("column_label"), "table_id": row.get("table_id"), "row_id": row.get("row_id"), "row_page": row.get("page_number"),
                            "raw_value": c.get("raw_value"), "extraction_state": c.get("extraction_state"), "refs": _as_list(c.get("evidence")), "interp": c})
    return out


def _ext_target(t, hdr, rows):
    if t["kind"] == "item_cell":
        r = rows.get(t["row_id"])
        c = r["cells"].get(t["column_id"]) if r else None
        return ({"raw_value": c.get("raw_value"), "state": c.get("state"), "evidence": c.get("evidence")} if c else None), {"row": r["row"] if r else None}
    entry = hdr.get(t["field_id"])
    if entry is None:
        return None, {}
    f = entry["node"]
    if t["kind"] == "header_field_instance":
        if t["instance_index"] >= len(entry["instances"]):
            return None, {}
        i = entry["instances"][t["instance_index"]]
        return {"raw_value": i.get("raw_value"), "state": "extracted", "evidence": i.get("evidence")}, {}
    return {"raw_value": f.get("raw_value"), "state": f.get("state"), "evidence": f.get("evidence")}, {}


# ------------------------------------------------------------------------------------------------------------ document
def build_evidence(interpretation, reading, extraction, pdf_path=None, rules=None, application_document_version=None):
    """Evidence result for one document. Raises ValueError only when an input is not the stage it must be; every other problem is reported in the result."""
    rules = rules or load_rules()
    for name, obj, stage in (("interpretation", interpretation, "interpretation"), ("reading", reading, "reading"), ("extraction", extraction, "extraction")):
        if not isinstance(obj, dict) or obj.get("stage") != stage:
            raise ValueError(f"Evidence needs the {name} result (stage == {stage!r}); got {obj.get('stage') if isinstance(obj, dict) else type(obj).__name__!r}")
    ids = {"interpretation": interpretation.get("document_id"), "reading": reading.get("document_id"), "extraction": extraction.get("document_id")}
    digest = reading.get("intake_content_sha256")
    digest = digest if isinstance(digest, str) and HEX64.match(digest) else None
    ident = interpretation.get("document_identity") or {}
    result = {"stage": "evidence", "version": VERSION, "rules_version": rules["rules_version"], "status": None, "reason": None,
              "document_id": reading.get("document_id"), "source": copy.deepcopy(reading.get("source")),
              "source_identity": {"document_id": reading.get("document_id"), "source_digest": {"algorithm": "sha256", "value": digest, "origin": "recorded by Intake, carried in Reading (intake_content_sha256)"},
                                  "evidence_source_version": f"sha256:{digest}" if digest else None,
                                  "application_document_version": application_document_version,
                                  "application_document_version_note": "supplied by the application when it exists; null in this standalone MVP (the digest is a content token, not a business versioning system)",
                                  "source_file_check": {"status": "not_checked", "file": None, "computed_sha256": None}},
              "input_consistency": [], "document_identity": {k: ident.get(k) for k in ("document_type", "type_source", "type_status")},
              "inputs": {"interpretation": {"status": interpretation.get("status"), "rules_version": interpretation.get("rules_version")},
                         "extraction": {"status": extraction.get("status"), "version": extraction.get("version"), "config_version": extraction.get("config_version")},
                         "reading": {"status": reading.get("status"), "page_count": reading.get("page_count")}},
              "records": [], "index": {}, "summary": {}, "semantics": _semantics(rules), "notes": []}
    ic = result["input_consistency"]
    same = len({v for v in ids.values()}) == 1 and ids["reading"] is not None
    ic.append({"check": "IC-1", "result": "pass" if same else "fail", "detail": f"document ids {ids}"})
    if not same:
        result.update(status="rejected_inputs", reason="the three inputs do not describe the same document: no evidence is produced")
        return result
    ic.append({"check": "IC-2", "result": "pass" if digest else "unavailable",
               "detail": "content digest present in Reading" if digest else "Reading carries no valid SHA-256 digest: evidence cannot be bound to an exact source"})
    digest_state = "recorded" if digest else "missing"
    if pdf_path is not None:
        chk = result["source_identity"]["source_file_check"]
        chk["file"] = Path(pdf_path).name
        try:
            got = sha256_file(pdf_path)
        except OSError as err:
            chk.update(status="unreadable", detail=f"{type(err).__name__}: {err}")
            ic.append({"check": "IC-3", "result": "unavailable", "detail": f"the PDF file could not be read: {err}"})
        else:
            chk["computed_sha256"] = got
            if digest is None:
                chk["status"] = "no_recorded_digest"
                ic.append({"check": "IC-3", "result": "unavailable", "detail": "no recorded digest to compare the file with"})
            elif got == digest:
                chk["status"], digest_state = "verified", "file_verified"
                ic.append({"check": "IC-3", "result": "pass", "detail": "the PDF file's SHA-256 equals the recorded content digest"})
            else:
                chk["status"], digest_state = "digest_mismatch", "file_mismatch"
                ic.append({"check": "IC-3", "result": "fail", "detail": f"the PDF file's SHA-256 {got} differs from the recorded digest {digest}: this is not the document that was read"})
    if interpretation.get("status") != "interpreted":
        result.update(status="not_evidenced", reason=f"interpretation status '{interpretation.get('status')}': {interpretation.get('reason')}. No field was claimed, so there is no evidence to validate")
        result["notes"].append("Safe refusal: a document that was not interpreted (type unresolved or unsupported, not processed) has no evidence records.")
        result["summary"] = {"evidence_status": {"not_available": 0}, "records": 0, "document_level": "not_available"}
        return result
    if reading.get("status") in ("not_read", "failed") or not reading.get("pages"):
        result.update(status="not_evidenced", reason=f"Reading status '{reading.get('status')}': there is no page to validate the references against")
        return result
    pages = {p["page_number"]: p for p in reading["pages"]}
    ctx = {"document_id": reading.get("document_id"), "digest": digest, "digest_state": digest_state, "file_sha256": result["source_identity"]["source_file_check"]["computed_sha256"],
           "application_version": application_document_version, "pages": pages, "page_count": reading.get("page_count"),
           "evidence_source_version": result["source_identity"]["evidence_source_version"], "interp_version": interpretation.get("version"),
           "reader": f"{(reading.get('reader') or {}).get('library')} {(reading.get('reader') or {}).get('version')}"}
    hdr, rows = _extraction_index(extraction)
    for t in _targets(interpretation):
        ext_target, ext_info = _ext_target(t, hdr, rows)
        ext_info = dict(ext_info, extraction_version=extraction.get("version"), extraction_config_version=extraction.get("config_version"))
        result["records"].append(_make_record(t, ctx, rules, ext_target, ext_info))
    for i, rec in enumerate(result["records"]):
        entry = {"record": i, "document_id": rec["document"]["document_id"], "source_digest": digest, "evidence_source_version": ctx["evidence_source_version"],
                 "target_path": rec["target"]["path"], "kind": rec["target"]["kind"], "pages": sorted({r["as_given"].get("page_number") for r in rec["references"] if isinstance(r["as_given"], dict)}, key=lambda x: (x is None, x)),
                 "reference_ids": rec["reference_ids"], "evidence_status": rec["evidence_status"], "location_precision": rec["location_precision"],
                 "interpretation_status": rec["value_status"]["interpretation_status"]}
        if rec["evidence_id"] in result["index"]:
            raise ValueError(f"duplicate evidence id {rec['evidence_id']} for {rec['target']['path']}")
        result["index"][rec["evidence_id"]] = entry
    result["status"], result["reason"] = "evidenced", ("ok" if digest else "evidenced without a content digest: no record can be location_verified")
    result["summary"] = summarise(result)
    return result


def _semantics(rules):
    return {"location_verified": "source LOCATION support only (the cited block exists in Reading and agrees with the quote and the candidate); NOT human approval, NOT factual or business correctness",
            "precision": "block-level boxes mark the whole text block that contains the value, not the value itself",
            "value_vs_evidence": "value_status (Extraction state, Interpretation status) and evidence_status are separate: an ambiguous value with a valid location is still ambiguous",
            "statuses": rules["evidence_statuses"], "not_implemented": rules["not_implemented"],
            "comparison_ready": "a future comparison references each side by evidence_id (see index) together with the expected source digest; candidate, evidence, human-reviewed value and finding are separate things"}


def summarise(result):
    recs = result["records"]
    ev = Counter(r["evidence_status"] for r in recs)
    cross = Counter(f"{r['value_status']['interpretation_status']} / {r['evidence_status']}" for r in recs)
    failed = Counter(c["check"] for r in recs for ref in r["references"] for c in ref["checks"] if c["result"] == "fail")
    failed.update(c["check"] for r in recs for c in r["record_checks"] if c["result"] == "fail")
    limited = Counter(c["check"] for r in recs for ref in r["references"] for c in ref["checks"] if c["result"] == "unavailable")
    return {"records": len(recs), "evidence_status": {s: ev[s] for s in STATUSES if ev[s]}, "value_status_by_evidence_status": dict(sorted(cross.items())),
            "references": sum(len(r["references"]) for r in recs), "distinct_references": len({x for r in recs for x in r["reference_ids"]}),
            "failed_checks": dict(sorted(failed.items())), "unavailable_checks": dict(sorted(limited.items())),
            "by_kind": dict(Counter(r["target"]["kind"] for r in recs))}


# ------------------------------------------------------------------------------------------------------------ lookup (comparison-ready index)
def resolve(result, evidence_id, expected_source_digest=None, expected_document_id=None):
    """Resolve an evidence id to its record. NEVER silently switches version: a caller that names the digest/document it expects gets `version_mismatch` / `document_mismatch`
    when this evidence belongs to another source. Returns {"status": resolved | not_found | version_mismatch | document_mismatch, ...}."""
    idx = (result.get("index") or {}).get(evidence_id)
    if idx is None:
        return {"status": "not_found", "evidence_id": evidence_id, "reason": "no such evidence id in this result"}
    rec = result["records"][idx["record"]]
    if expected_document_id is not None and expected_document_id != idx["document_id"]:
        return {"status": "document_mismatch", "evidence_id": evidence_id, "expected": expected_document_id, "found": idx["document_id"]}
    if expected_source_digest is not None and expected_source_digest != idx["source_digest"]:
        return {"status": "version_mismatch", "evidence_id": evidence_id, "expected": expected_source_digest, "found": idx["source_digest"],
                "reason": "the evidence is bound to another content digest; it is not migrated to the expected one"}
    return {"status": "resolved", "evidence_id": evidence_id, "record": rec, "index": idx}


# ------------------------------------------------------------------------------------------------------------ chain + CLI
def run_chain(reading, config, extraction_rules, interp_rules=None, declared_type=None, pdf_path=None, rules=None):
    """Reading -> Understanding (config decides the classifier: the ACTIVE ML model by default) -> Extraction -> Interpretation -> Evidence."""
    sys.path.insert(0, str(ROOT / "interpretation"))
    import interpretation_stage
    und, ext, interp = interpretation_stage.run_chain(reading, config, extraction_rules, interp_rules, declared_type)
    return und, ext, interp, build_evidence(interp, reading, ext, pdf_path=pdf_path, rules=rules)


def _where(rec):
    refs = [r for r in rec["references"] if isinstance(r["as_given"], dict)]
    if not refs:
        return "-"
    a = refs[0]["as_given"]
    return f"p{a.get('page_number')} b{a.get('block_orders')}"


def print_summary(res, limit_rows=None):
    s = res["source_identity"]
    print(f"{res['document_id']}  {res['status']} ({res['reason']})  type={res['document_identity'].get('document_type')}  rules {res['rules_version']}")
    print(f"   source digest {s['source_digest']['value']}   evidence_source_version {s['evidence_source_version']}   application version {s['application_document_version']}   file check: {s['source_file_check']['status']}")
    for c in res["input_consistency"]:
        print(f"   {c['check']} {c['result']:<12}{c['detail']}")
    for n in res["notes"]:
        print(f"   note: {n}")
    if res["status"] != "evidenced":
        return
    for r in res["records"][:limit_rows]:
        t = r["target"]
        label = t["path"].replace("header/", "").replace("item/", "")
        print(f"   {r['evidence_id']}  {label:<40}{r['value_status']['interpretation_status']:<15}{r['evidence_status']:<28}{r['location_precision']:<6}{_where(r)}")
        bad = [f"{c['check']} {c['detail']}" for ref in r["references"] for c in ref["checks"] if c["result"] == "fail"] + [f"{c['check']} {c['detail']}" for c in r["record_checks"] if c["result"] == "fail"]
        for b in list(dict.fromkeys(bad))[:2]:                 # each distinct failure once (a duplicated reference would repeat it)
            print(f"        FAILED {b[:170]}{'...' if len(b) > 170 else ''}")
    sm = res["summary"]
    print(f"   summary: {sm['records']} records; evidence_status {sm['evidence_status']}; references {sm['references']} ({sm['distinct_references']} distinct); failed checks {sm['failed_checks'] or 'none'}")
    print("   location_verified = source LOCATION support only (block level); it never means the value is true or approved.")


def _load_json(path, what):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8-sig"))
        data = data[0] if isinstance(data, list) and len(data) == 1 and isinstance(data[0], dict) else data
        if isinstance(data, list):
            raise ValueError("the file holds several results; give a file with exactly one")
        return data
    except (OSError, ValueError) as err:
        print(f"ERROR: cannot read the {what} file '{path}': {type(err).__name__}: {err}", file=sys.stderr)
        sys.exit(2)


def main():
    ap = argparse.ArgumentParser(description="Stage 06 - Evidence (consumes Interpretation + Reading + Extraction output; the PDF is optional).")
    ap.add_argument("--pdf", help="local PDF: Reading -> Understanding (ML) -> Extraction -> Interpretation -> Evidence (the PDF is also re-hashed)")
    ap.add_argument("--reading-json")
    ap.add_argument("--extraction-json")
    ap.add_argument("--interpretation-json")
    ap.add_argument("--source-pdf", help="optional with the three JSON files: re-hash this PDF and compare with the recorded digest; needed for --report-dir")
    ap.add_argument("--application-version", help="application-assigned document version, when one exists (not supplied in the MVP)")
    ap.add_argument("--type-method", default="ml", choices=("ml", "rules_baseline"), help="ml = the ACTIVE classifier (default)")
    ap.add_argument("--models-dir")
    ap.add_argument("--declared-type")
    ap.add_argument("--summary", action="store_true")
    ap.add_argument("--out", help="write the evidence JSON here")
    ap.add_argument("--report-dir", help="write evidence_report.html and an annotated PDF COPY here (needs the PDF)")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    three = (args.reading_json, args.extraction_json, args.interpretation_json)
    if args.pdf and any(three):
        ap.error("give either --pdf or the three JSON files, not both (use --source-pdf with the JSON files)")
    if not args.pdf and not all(three):
        ap.error("give --pdf, or all of --reading-json, --extraction-json and --interpretation-json")
    rules = load_rules()
    pdf_for_render = args.pdf or args.source_pdf
    if args.pdf:
        sys.path.insert(0, str(ROOT / "understanding"))
        sys.path.insert(0, str(ROOT / "extraction"))
        sys.path.insert(0, str(ROOT / "reading"))
        sys.path.insert(0, str(ROOT / "interpretation"))
        import extraction_stage
        import interpretation_stage
        import pipeline
        import reading_stage
        try:
            config = pipeline.load_config(type_method=args.type_method, models_dir=args.models_dir)
        except RuntimeError as err:
            print(f"ERROR: {err}", file=sys.stderr)
            sys.exit(2)
        try:
            reading = reading_stage.read_document(reading_stage.local_pdf_record(args.pdf))
        except OSError as err:
            print(f"ERROR: cannot read '{args.pdf}': {type(err).__name__}: {err}", file=sys.stderr)
            sys.exit(2)
        _, _, _, res = run_chain(reading, config, extraction_stage.load_rules(), interpretation_stage.load_rules(), args.declared_type, pdf_path=args.pdf, rules=rules)
    else:
        reading, ext, interp = (_load_json(p, n) for p, n in zip(three, ("Reading", "Extraction", "Interpretation")))
        try:
            res = build_evidence(interp, reading, ext, pdf_path=args.source_pdf, rules=rules, application_document_version=args.application_version)
        except ValueError as err:
            print(f"ERROR: {err}", file=sys.stderr)
            sys.exit(2)
    if args.out:
        Path(args.out).write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    if args.report_dir:
        if not pdf_for_render:
            print("ERROR: --report-dir needs the PDF (--pdf or --source-pdf)", file=sys.stderr)
            sys.exit(2)
        sys.path.insert(0, str(HERE))
        import evidence_render
        info = evidence_render.write_report_files(res, reading, pdf_for_render, args.report_dir)
        print(f"report files: {json.dumps(info, ensure_ascii=False)}", file=sys.stderr)
    if args.summary:
        print_summary(res)
    else:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    sys.exit(0 if res["status"] == "evidenced" else 1)


if __name__ == "__main__":
    main()

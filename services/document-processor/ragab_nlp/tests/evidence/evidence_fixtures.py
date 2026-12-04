"""Shared helpers for the Stage 06 tests: a REAL small PDF (written with PyMuPDF into a temp folder) is read by the REAL Reading stage; the Extraction result is hand-built from
the real blocks (same shape as Stage 04); Interpretation is the REAL Stage 05 function. Nothing about Evidence is faked: only the Extraction result is written by hand, so a
test controls exactly which references exist and can tamper with them."""
import sys

sys.dont_write_bytecode = True

import copy
import hashlib
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parents[2]
for sub in ("reading", "extraction", "interpretation", "evidence", "understanding"):
    sys.path.insert(0, str(ROOT / sub))
import evidence_stage as EV  # noqa: E402
import interpretation_stage as I  # noqa: E402
import reading_stage as R  # noqa: E402

LINES_P1 = [("Invoice INV-2024-001", 60), ("Total $720.60", 120), ("Tax 10.00", 180), ("Tax 12.00", 240), ("Widget 3", 400), ("Gadget wrapped", 430)]
LINES_P2 = [("Continued Bolt 9", 100)]


def make_pdf(path, rotate_page2=False, second_page=True):
    doc = pymupdf.open()
    p1 = doc.new_page(width=595, height=842)
    for text, y in LINES_P1:
        p1.insert_text((50, y), text, fontsize=11)
    if second_page:
        p2 = doc.new_page(width=595, height=842)
        for text, y in LINES_P2:
            p2.insert_text((50, y), text, fontsize=11)
        if rotate_page2:
            p2.set_rotation(90)
    doc.save(str(path))
    doc.close()
    return Path(path)


def block_of(reading, page, startswith):
    for b in reading["pages"][page - 1]["blocks"]:
        if (b.get("text") or "").startswith(startswith):
            return b
    raise KeyError(startswith)


def ref(reading, page, startswith, quote=None, document_id=None):
    b = block_of(reading, page, startswith)
    return {"document_id": document_id or reading["document_id"], "document_version": None, "page_number": page, "block_orders": [b["order"]], "block_no": b["block_no"],
            "quote": quote if quote is not None else b["text"].strip(), "bbox": list(b["bbox"]), "location_precision": "block", "zone": "table", "region": "metadata",
            "text_source": "text_layer", "method": "same_block_next_line"}


def _cell(col, raw, state, evidence, label, **kw):
    c = {"column": col, "column_label": label, "field_id": col.replace("col_", ""), "raw_value": raw, "state": state, "note": None, "evidence": evidence}
    c.update(kw)
    return c


def build_docs(tmp_path, rotate_page2=False, second_page=True):
    """-> dict(pdf, reading, ext, interp). Fields: invoice_number (duplicate reference), total_value, currency (ambiguous, valid location), tax_amount (2 lines),
    incoterms (not_present), freight_charge (not_processed_failed); items: p1_t1_r1 (quantity, description), p1_t1_r2 (ambiguous description, NO reference), p2_t1_r1 (page 2)."""
    pdf = make_pdf(Path(tmp_path) / "doc.pdf", rotate_page2, second_page)
    rd = R.read_document(R.local_pdf_record(pdf))
    inv, tot = ref(rd, 1, "Invoice", "INV-2024-001"), ref(rd, 1, "Total", "$720.60")
    tax1, tax2 = ref(rd, 1, "Tax 10", "10.00"), ref(rd, 1, "Tax 12", "12.00")
    row = ref(rd, 1, "Widget", "Widget 3")
    hdr = {"invoice_number": {"field_id": "invoice_number", "level": "header", "raw_value": "INV-2024-001", "state": "extracted", "evidence": [inv, copy.deepcopy(inv)]},
           "total_value": {"field_id": "total_value", "level": "header", "raw_value": "720.60", "state": "extracted", "evidence": [tot]},
           "currency": {"field_id": "currency", "level": "header", "raw_value": "$", "state": "ambiguous", "evidence": [copy.deepcopy(tot)], "alternatives": [], "ambiguity_reason": "bare symbol"},
           "tax_amount": {"field_id": "tax_amount", "level": "header", "raw_value": "10.00", "state": "extracted", "evidence": [tax1],
                          "instances": [{"raw_value": "10.00", "evidence": [tax1], "label_quote": "Tax"}, {"raw_value": "12.00", "evidence": [tax2], "label_quote": "Tax"}]},
           "incoterms": {"field_id": "incoterms", "level": "header", "raw_value": None, "state": "not_present", "evidence": None},
           "freight_charge": {"field_id": "freight_charge", "level": "header", "raw_value": None, "state": "not_processed_failed", "evidence": None}}
    rows = [{"row_id": "p1_t1_r1", "page_number": 1, "table_id": "p1_t1", "kind": "row", "alignment": "resolved",
             "cells": [_cell("col_quantity", "3", "extracted", ref(rd, 1, "Widget", "3"), "Qty"), _cell("col_description", "Widget", "extracted", copy.deepcopy(row), "Description")]},
            {"row_id": "p1_t1_r2", "page_number": 1, "table_id": "p1_t1", "kind": "row", "alignment": "ambiguous",
             "cells": [_cell("col_description", None, "ambiguous", None, "Description", ambiguity_reason="wrapped", alternatives=["Gadget", "Gadget wrapped"])]}]
    chains = [{"table_ids": ["p1_t1"], "column_ids": ["col_quantity", "col_description"], "rows": rows}]
    if second_page:
        chains.append({"table_ids": ["p2_t1"], "column_ids": ["col_quantity"], "rows": [
            {"row_id": "p2_t1_r1", "page_number": 2, "table_id": "p2_t1", "kind": "row", "alignment": "resolved",
             "cells": [_cell("col_quantity", "9", "extracted", ref(rd, 2, "Continued", "9"), "Qty")]}]})
    ext = {"stage": "extraction", "version": "0.1", "status": "extracted", "reason": "ok", "document_id": rd["document_id"], "source": rd["source"], "config_version": "0.4.1",
           "document_identity": {"document_type": "invoice", "type_source": "auto_detected", "type_status": "detected"}, "header_fields": hdr, "items": chains,
           "candidates": [], "unmapped_candidates": [], "coverage": {}, "notes": [], "summary": {}}
    interp = I.interpret(copy.deepcopy(ext), I.load_rules())
    assert interp["status"] == "interpreted"
    return {"pdf": pdf, "reading": rd, "ext": ext, "interp": interp}


def evidence(d, **kw):
    return EV.build_evidence(copy.deepcopy(d["interp"]), copy.deepcopy(d["reading"]), copy.deepcopy(d["ext"]), **kw)


def rec(res, path):
    return next(r for r in res["records"] if r["target"]["path"] == path)


def evs(node):
    """every evidence dict inside an Extraction/Interpretation node (list, dict or None), by reference, so a test can tamper with it"""
    ev = node.get("evidence")
    return [] if ev is None else (ev if isinstance(ev, list) else [ev])


def both(d, mutate):
    """Apply the same change to the Extraction AND the Interpretation result (a CONSISTENT tamper: only the check under test fails, not the preservation check)."""
    d2 = copy.deepcopy(d)
    mutate(d2["ext"]["header_fields"], d2["ext"]["items"], "ext")
    mutate(d2["interp"]["header_fields"], d2["interp"]["items"], "interp")
    return d2


def failed(r):
    return sorted({c["check"] for x in r["references"] for c in x["checks"] if c["result"] == "fail"} | {c["check"] for c in r["record_checks"] if c["result"] == "fail"})


def unavailable(r):
    return sorted({c["check"] for x in r["references"] for c in x["checks"] if c["result"] == "unavailable"})


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

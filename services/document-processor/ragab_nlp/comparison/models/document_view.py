"""A read-only view over ONE Stage 07 (out-0.1) Output document: header candidates by field id, item rows with their cells, and the evidence of every value.

Nothing is corrected or completed here. A value that Output flags (ambiguous, unreadable, not present, unaligned row, partially verified or missing evidence) stays flagged and is reported to the
rules, which decide what it may be compared for.
"""
import sys

sys.dont_write_bytecode = True

from collections import defaultdict

UNTRUSTED_EXTRACTION = ("ambiguous", "unreadable", "not_processed_failed")
UNTRUSTED_INTERPRETATION = ("ambiguous", "invalid", "unsupported", "not_interpreted", "not_processed")
TRUSTED_INTERPRETATION = ("interpreted", "passed_through")


class DocumentView:
    def __init__(self, doc, source_path=None):
        self.doc = doc
        self.source_path = None if source_path is None else str(source_path)
        d = doc.get("document") or {}
        self.document_id = d.get("document_id")
        self.file_name = d.get("file_name")
        self.digest = ((doc.get("source_identity") or {}).get("source_digest") or {}).get("value")
        self.output_id = doc.get("output_id")
        self.document_type = (doc.get("classification") or {}).get("document_type")
        self.outcome = (doc.get("output_status") or {}).get("processing_outcome")
        self.header = defaultdict(list)
        for cand in doc.get("header_fields") or []:
            self.header[(cand.get("target") or {}).get("field_id")].append(cand)
        self.rows = []
        for table in doc.get("item_tables") or []:
            for row in table.get("rows") or []:
                self.rows.append(self._row(row))

    # -------------------------------------------------------------------------------------------------- rows
    @staticmethod
    def _row(row):
        cells, reasons = {}, []
        if row.get("alignment") != "resolved":
            reasons.append("ROW_ALIGNMENT_" + str(row.get("alignment")).upper())
        elif row.get("alignment_count") not in (1, None):
            reasons.append("ROW_ALIGNMENT_COUNT_%s" % row.get("alignment_count"))
        for cell in row.get("cells") or []:
            key = (cell.get("target") or {}).get("field_id")
            if key is None:
                reasons.append("CELL_WITHOUT_COLUMN")
                continue
            if key in cells:
                reasons.append("DUPLICATE_CELL_" + key)
                continue
            cells[key] = cell
            if cell.get("extraction_state") in UNTRUSTED_EXTRACTION:
                reasons.append("CELL_%s_%s" % (cell.get("extraction_state").upper(), key))
        if not (row.get("cells") or []):
            reasons.append("ROW_HAS_NO_CELLS")
        return {"row_id": row.get("row_id"), "table_id": row.get("table_id"), "page_number": row.get("page_number"), "alignment": row.get("alignment"),
                "alignment_basis": row.get("alignment_basis"), "cells": cells, "untrusted_reasons": sorted(set(reasons))}

    # -------------------------------------------------------------------------------------------------- header
    def header_candidates(self, field_id):
        return self.header.get(field_id, [])

    def header_conflict(self, field_id):
        c = self.header_candidates(field_id)
        return len(c) > 1 or any((x.get("target") or {}).get("kind") == "header_field_instance" for x in c)

    # -------------------------------------------------------------------------------------------------- identity of the document for a finding side
    def identity(self):
        return {"document_id": self.document_id, "source_digest": self.digest, "document_type": self.document_type, "output_id": self.output_id}


def evidence_location(cand):
    """The recorded location of a value, ONLY when Stage 06 verified (or partially verified) it. Otherwise None: a location is never reconstructed."""
    ev = (cand or {}).get("evidence") or {}
    if ev.get("evidence_status") not in ("location_verified", "location_partially_verified"):
        return None
    refs = ev.get("references") or []
    if not refs:
        return None
    g = refs[0].get("as_given") or {}
    return {"page_number": g.get("page_number"), "block_orders": g.get("block_orders"), "block_no": g.get("block_no"), "quote": g.get("quote"),
            "location_precision": g.get("location_precision") or ev.get("location_precision"), "reference_id": refs[0].get("reference_id"),
            "reference_status": refs[0].get("reference_status")}


def trust_of(cand, row=None):
    """-> (level, reasons). `verified_location`: Stage 06 verified the block that holds the value (block level only) and, for a cell, its row is resolved. Anything else is `limited`.
    This is a statement about WHERE the value was read, never that the value is correct."""
    reasons = []
    ev = ((cand or {}).get("evidence") or {}).get("evidence_status")
    if ev != "location_verified":
        reasons.append("EVIDENCE_" + str(ev).upper())
    if row is not None and row.get("untrusted_reasons"):
        reasons.extend(row["untrusted_reasons"])
    istat = ((cand or {}).get("interpreted") or {}).get("status")
    if istat is not None and istat not in TRUSTED_INTERPRETATION:
        reasons.append("INTERPRETATION_" + str(istat).upper())
    return ("verified_location" if not reasons else "limited"), sorted(set(reasons))


def side_reference(view, field_id, cand, normalized=None, row=None, path_hint=None, absent_reason=None):
    """The record of ONE value on ONE document for a finding. Never invents evidence: an absent value carries no evidence id."""
    base = dict(view.identity())
    base["field_id"] = field_id
    if cand is None or cand.get("extraction_state") == "not_present":
        # no value exists on this document: nothing is "present", no evidence id is shown, and the states Output recorded are kept so the absence stays explainable
        base.update({"present": False, "path": (cand.get("target") or {}).get("path") if cand else path_hint, "evidence_id": None, "raw_value": None, "interpreted_value": None, "normalized_value": None,
                     "extraction_state": cand.get("extraction_state") if cand else None, "interpretation_status": (cand.get("interpreted") or {}).get("status") if cand else None,
                     "evidence_status": (cand.get("evidence") or {}).get("evidence_status") if cand else None, "location": None, "row_id": None if row is None else row.get("row_id"),
                     "row_alignment": None if row is None else row.get("alignment"),
                     "absence_reason": absent_reason or ("Output records the field as not_present on the document" if cand else "Output has no candidate for this field"),
                     "trust": None, "trust_reasons": [], "uncertainty_codes": []})
        return base
    interp = cand.get("interpreted") or {}
    level, reasons = trust_of(cand, row)
    base.update({"present": True, "path": (cand.get("target") or {}).get("path"), "evidence_id": cand.get("evidence_id"), "raw_value": cand.get("raw_value"),
                 "interpreted_value": interp.get("value"), "normalized_value": normalized, "extraction_state": cand.get("extraction_state"),
                 "interpretation_status": interp.get("status"), "evidence_status": (cand.get("evidence") or {}).get("evidence_status"),
                 "location": evidence_location(cand), "row_id": None if row is None else row.get("row_id"), "row_alignment": None if row is None else row.get("alignment"),
                 "absence_reason": None, "trust": level, "trust_reasons": reasons,
                 "uncertainty_codes": sorted({u.get("code") for u in cand.get("uncertainty") or [] if u.get("code")})})
    return base

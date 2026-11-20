"""Document type proposal (spec section 5)."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .dictionary import DOC_TYPES
from .types import Line


@dataclass
class DocTypeResult:
    type: str | None
    method: str          # given_by_caller | title_match | label_evidence | undetermined
    evidence: str | None


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s.lower())).strip()


_TITLES = sorted(((t, d.name) for d in DOC_TYPES.values() for t in d.titles), key=lambda x: -len(x[0]))


def detect_doctype(lines: list[Line], given: str | None, label_fields: set[str] | None = None,
                   page_height: float | None = None) -> DocTypeResult:
    if given:
        return DocTypeResult(given, "given_by_caller", None)
    top = lines
    if page_height:
        top = [l for l in lines if l.page == 0 and l.box.y1 < 0.35 * page_height]
    for l in sorted(top, key=lambda l: (l.page, l.box.y0)):
        t = _norm(l.text)
        if not t or len(t.split()) > 6:
            continue
        for title, name in _TITLES:
            if t == title or (len(title.split()) > 1 and t.startswith(title)):
                return DocTypeResult(name, "title_match", l.text)
    f = label_fields or set()
    if len(f & {"bl_number", "vessel", "port_of_loading", "port_of_discharge", "shipped_on_board_date"}) >= 2:
        return DocTypeResult("bill_of_lading", "label_evidence", "transport labels")
    if "invoice_number" in f and "total_value" in f:
        return DocTypeResult("commercial_invoice", "label_evidence", "invoice labels")
    if len(f & {"net_weight", "gross_weight", "cbm", "package_count"}) >= 2 and "total_value" not in f:
        return DocTypeResult("packing_list", "label_evidence", "packing labels")
    if "po_number" in f and "payment_terms" in f and "invoice_number" not in f:
        return DocTypeResult("purchase_order", "label_evidence", "order labels")
    return DocTypeResult(None, "undetermined", None)

"""Ground-truth annotations for real documents (format: docs/GROUND_TRUTH_SCHEMA.md).

An annotation records what a person can see on the page, not what the value should be. Field states follow the
team's requested-fields guide: visible (exact text), unreadable (the place is there but a person cannot read it),
not_present (the field is not on this document), ambiguous (more than one reading; `alternatives`). Only annotations
with status `verified` (annotator + verifier + date) are evaluated. OCR output must never be copied into them.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from ..evaluation.fields import category_of
from ..evaluation.validation_eval import VALIDATOR_TYPE
from .dataset import DOC_TYPES

GT_VERSION = "globiq_gt/1.0"
STATUSES = ("visible", "unreadable", "not_present", "ambiguous")
LINE_STATUSES = ("visible", "unreadable")
DATE_FIELDS = ("invoice_date", "issue_date", "date", "shipped_on_board_date", "expiry_date")
# The critical fields of the v1.0 specification (any of the date fields counts as "Date").
CRITICAL_FIELDS = ("invoice_number", "currency", "quantity", "unit_price", "amount", "total_value", "net_weight",
                   "gross_weight", "cbm", "hs_code", "container_number", "iban") + DATE_FIELDS
# Field names that are known but carry no validator (text is still evaluated).
TEXT_FIELDS = ("supplier_name", "buyer_name", "consignee", "shipper", "notify_party", "incoterms", "uom",
               "item_description", "vessel", "voyage", "port_of_loading", "port_of_discharge", "country_of_origin",
               "manufacturer", "issuing_authority", "package_type", "payment_terms", "carrier", "destination")
QUALITY_TAGS = ("clean_scan", "low_res_scan", "digital_pdf", "photo", "blurry", "rotated", "skewed", "low_contrast",
                "shadow", "stamp", "signature", "handwriting", "overlapping_text", "multi_column", "table", "crumpled",
                "fax", "colour_background", "watermark", "noise", "cropped")


def field_types(name: str) -> tuple[str | None, str, bool]:
    """(validator type, category, critical) for a field name."""
    if name in DATE_FIELDS:
        return "date", "date", True
    vt = VALIDATOR_TYPE.get(name)
    return vt, category_of(name), name in CRITICAL_FIELDS


@dataclass(frozen=True)
class GTField:
    id: str
    page: int
    name: str
    status: str
    text: str | None
    bbox: tuple | None = None
    line_id: str | None = None
    row: int | None = None
    table: str | None = None
    unit: str | None = None
    decimals: int | None = None
    language: str | None = None
    alternatives: tuple = ()
    validator_type: str | None = None
    category: str = "other"
    critical: bool = False

    @property
    def key(self) -> str:
        """Name used for column / line grouping: 'cbm#0' for row 0 of a table, 'invoice_number' otherwise."""
        return self.name if self.row is None else f"{self.name}#{self.row}"


@dataclass
class GTPage:
    page: int
    width: int
    height: int
    quality: list
    lines: list


@dataclass
class GTDocument:
    doc_id: str
    doc_type: str
    language: str
    verified: bool
    annotation: dict
    pages: dict
    fields: list


@dataclass
class Report:
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    verified: bool = False


def skeleton(doc: dict) -> dict:
    """Draft annotation for a newly registered document (pages listed, no lines, no fields)."""
    return {"schema_version": GT_VERSION, "doc_id": doc["doc_id"], "doc_type": doc["doc_type"],
            "language": doc["language"], "annotation": {"status": "draft", "annotator": "", "notes": ""},
            "pages": [{"page": p["page"], "quality": list(doc.get("quality", [])), "lines": []} for p in doc["pages"]],
            "fields": []}


def _bbox_problem(b, w, h) -> str | None:
    if not (isinstance(b, (list, tuple)) and len(b) == 4 and all(isinstance(v, (int, float)) for v in b)):
        return "bbox must be [x0, y0, x1, y1]"
    x0, y0, x1, y1 = b
    if not (x0 < x1 and y0 < y1):
        return "bbox needs x0 < x1 and y0 < y1"
    if x0 < 0 or y0 < 0 or x1 > w or y1 > h:
        return f"bbox is outside the page ({w}x{h})"
    return None


def _decimals_problem(text: str, decimals: int) -> str | None:
    nums = re.findall(r"\d(?:[\d.,\s]*\d)?", text)
    if not nums:
        return "decimals given but the text has no number"
    m = re.search(r"[.,](\d+)$", nums[-1])
    got = len(m.group(1)) if m else 0
    if decimals > 0 and got != decimals:
        return f"decimals {decimals} does not match the text {text!r}"
    return None


def validate_gt(raw: dict, manifest_doc: dict) -> Report:
    rep = Report()
    E, W = rep.errors.append, rep.warnings.append
    if raw.get("schema_version") != GT_VERSION:
        E(f"schema_version must be {GT_VERSION!r}")
    if raw.get("doc_id") != manifest_doc["doc_id"]:
        E(f"doc_id {raw.get('doc_id')!r} does not match the manifest ({manifest_doc['doc_id']})")
    if raw.get("doc_type") not in DOC_TYPES:
        E(f"doc_type must be one of {DOC_TYPES}")
    if not raw.get("language"):
        E("language is required")
    ann = raw.get("annotation") or {}
    if ann.get("status") not in ("draft", "verified"):
        E("annotation.status must be draft or verified")
    if ann.get("status") == "verified":
        for k in ("annotator", "verified_by", "verified_on"):
            if not ann.get(k):
                E(f"a verified annotation needs annotation.{k}")
        if ann.get("verified_on") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(ann["verified_on"])):
            E("annotation.verified_on must be YYYY-MM-DD")
        who = [str(ann.get(k) or "").strip().lower() for k in ("annotator", "verified_by")]
        if who[0] and who[0] == who[1]:
            W("annotation: verified by the annotator; a second person should check every critical value")
    sizes = {p["page"]: (p["width"], p["height"]) for p in manifest_doc["pages"]}
    lines: dict[tuple, tuple] = {}  # (page, line id) -> (status, text)
    for p in raw.get("pages") or []:
        n = p.get("page")
        if n not in sizes:
            E(f"page {n} is not a page of this document")
            continue
        for tag in p.get("quality") or []:
            if tag not in QUALITY_TAGS:
                W(f"page {n}: unknown quality tag {tag!r}")
        seen = set()
        for ln in p.get("lines") or []:
            lid = ln.get("id")
            if not lid or lid in seen:
                E(f"page {n}: line ids must be present and unique ({lid!r})")
            seen.add(lid)
            lst = ln.get("status", "visible")
            if lst not in LINE_STATUSES:
                E(f"page {n} line {lid}: status must be one of {LINE_STATUSES}")
            elif lst == "visible" and (not isinstance(ln.get("text"), str) or not ln["text"].strip()):
                E(f"page {n} line {lid}: text is required")
            prob = _bbox_problem(ln.get("bbox"), *sizes[n])
            if prob:
                E(f"page {n} line {lid}: {prob}")
            lines[(n, lid)] = (lst, ln.get("text") or "")
    ids = set()
    for f in raw.get("fields") or []:
        fid, n, name, st = f.get("id"), f.get("page"), f.get("name"), f.get("status")
        where = f"field {fid}"
        if not fid or fid in ids:
            E(f"duplicate field id {fid!r}" if fid else "every field needs an id")
        ids.add(fid)
        if not isinstance(name, str) or not name:
            E(f"{where}: name is required")
            continue
        if st not in STATUSES:
            E(f"{where}: status must be one of {STATUSES}")
            continue
        if st == "not_present":
            continue
        if n not in sizes:
            E(f"{where}: page {n} is not a page of this document")
            continue
        vt, cat, crit = field_types(name)
        if vt is None and name not in TEXT_FIELDS:
            W(f"{where}: unknown field name {name!r} (evaluated as text, no validator)")
        text = f.get("text")
        if st in ("visible", "ambiguous") and not (isinstance(text, str) and text.strip()):
            E(f"{where}: a {st} field needs its exact text")
            continue
        if st == "unreadable" and text not in (None, ""):
            W(f"{where}: an unreadable field should have no text")
        if f.get("bbox") is None:
            if crit:
                W(f"{where}: critical field without bbox cannot be matched to the OCR output by position")
        else:
            prob = _bbox_problem(f["bbox"], *sizes[n])
            if prob:
                E(f"{where}: {prob}")
        if f.get("line_id") is not None:
            if (n, f["line_id"]) not in lines:
                E(f"{where}: line_id {f['line_id']!r} is not a line of page {n}")
            elif st in ("visible", "ambiguous") and lines[(n, f["line_id"])][0] == "unreadable":
                E(f"{where}: a {st} value cannot be on unreadable line {f['line_id']}")
            elif st == "visible" and text not in lines[(n, f["line_id"])][1]:
                E(f"{where}: text {text!r} is not in line {f['line_id']}")
        if f.get("decimals") is not None:
            if not isinstance(f["decimals"], int) or f["decimals"] < 0:
                E(f"{where}: decimals must be a non-negative integer")
            elif st == "visible":
                prob = _decimals_problem(text, f["decimals"])
                if prob:
                    E(f"{where}: {prob}")
        if f.get("row") is not None and not (isinstance(f["row"], int) and f["row"] >= 0):
            E(f"{where}: row must be a non-negative integer")
        if f.get("alternatives") and st != "ambiguous":
            W(f"{where}: alternatives are only used for ambiguous fields")
    rep.verified = ann.get("status") == "verified" and not rep.errors
    return rep


def parse_gt(raw: dict, manifest_doc: dict) -> GTDocument:
    rep = validate_gt(raw, manifest_doc)
    if rep.errors:
        raise ValueError(f"ground truth of {manifest_doc['doc_id']} is invalid: " + "; ".join(rep.errors))
    sizes = {p["page"]: (p["width"], p["height"]) for p in manifest_doc["pages"]}
    pages = {n: GTPage(n, w, h, [], []) for n, (w, h) in sizes.items()}
    for p in raw.get("pages") or []:
        pages[p["page"]].quality = list(p.get("quality") or [])
        pages[p["page"]].lines = list(p.get("lines") or [])
    out = []
    for f in raw.get("fields") or []:
        vt, cat, crit = field_types(f["name"])
        out.append(GTField(f["id"], f.get("page") or 0, f["name"], f["status"], f.get("text"),
                           tuple(f["bbox"]) if f.get("bbox") else None, f.get("line_id"), f.get("row"),
                           f.get("table"), f.get("unit"), f.get("decimals"), f.get("language") or raw["language"],
                           tuple(f.get("alternatives") or ()), vt, cat, crit))
    return GTDocument(raw["doc_id"], raw["doc_type"], raw["language"], rep.verified, raw.get("annotation") or {},
                      pages, out)

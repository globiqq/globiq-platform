"""Critical error classification for real-document evaluation (docs/CRITICAL_ERROR_ANALYSIS.md).

Every wrong, missing or unreadable-but-read critical value becomes one record with its full context: ground truth,
raw OCR reading, field, document, page, confidence, OCR pass, the review decision and its reasons, whether field
validation (rather than OCR evidence) detected it, and one or more error categories. Errors are only described here,
never fixed.
"""
from __future__ import annotations

import re

from ..evaluation.confusion import char_ops

CATEGORIES = {
    "missing_value": "no OCR line covers the value",
    "missing_short_numeric": "no OCR line covers a short number (1-3 digits)",
    "missing_decimal_point": "the decimal separator was lost ('1.68' -> '168')",
    "separator_changed": "same digits, different separators or grouping ('8911.46.92' -> '8911 46 92')",
    "incorrect_digit": "a digit read as another digit ('6,569.84' -> '6,969.84')",
    "confused_characters": "look-alike letter/digit confusion (0/O, 1/I/l, 5/S, 8/B, 2/Z, 6/G)",
    "incorrect_character": "another character substitution",
    "missing_characters": "characters dropped",
    "extra_characters": "characters added",
    "whitespace": "only spaces differ",
    "incorrect_currency": "currency symbol or code differs",
    "incorrect_date": "a date field read wrongly (with its character-level categories)",
    "merged_cells": "the value's OCR block also holds other annotated values",
    "broken_reading_order": "the value's parts were all read, in the wrong order ('MSCU 1234567' -> '1234567 MSCU')",
    "fragmented": "the value's box is split over two or more OCR blocks",
    "incorrect_bbox": "the OCR block box overlaps the annotated line box by less than IoU 0.5",
    "text_where_annotator_could_not_read": "OCR returned text where the annotator marked the value unreadable",
}
LOOKALIKE = {frozenset(p) for p in (("0", "O"), ("0", "o"), ("1", "I"), ("1", "l"), ("1", "|"), ("5", "S"),
                                     ("8", "B"), ("2", "Z"), ("6", "G"), ("0", "D"))}
CURRENCY = re.compile(r"[$€£¥]|\b[A-Z]{3}\b")
OCR_EVIDENCE = {"page_blurry", "page_occluded", "page_unreadable_region", "line_low_confidence", "line_occluded",
                "confidence_below_threshold", "no_confidence", "correction_not_auto_accepted"}


def _digits(s: str) -> str:
    return re.sub(r"\D", "", s)


def classify(v: dict) -> list[str]:
    gt, got = v.get("gt"), v.get("got")
    if v.get("status") == "unreadable":
        return ["text_where_annotator_could_not_read"]
    if got is None:
        return ["missing_short_numeric" if re.fullmatch(r"[\d.,\s]+", gt or "") and len(_digits(gt)) <= 3
                else "missing_value"]
    cats: list[str] = []
    if gt.replace(" ", "") == got.replace(" ", ""):
        cats.append("whitespace")
    elif len(gt.split()) > 1 and sorted(gt.split()) == sorted(got.split()):
        cats.append("broken_reading_order")
    else:
        if CURRENCY.findall(gt) != CURRENCY.findall(got):
            cats.append("incorrect_currency")
        # a decimal point exists only in number fields ('8911.46.92' is an HS code, its dots are not decimals)
        number = v.get("validator_type") in ("amount", "measure", "count")
        sep_gt = number and re.search(r"[.,]\d{1,3}$", re.sub(r"[^\d.,]", "", gt))
        if _digits(gt) == _digits(got):
            cats.append("missing_decimal_point" if sep_gt and not re.search(r"[.,]", got) else "separator_changed")
        else:
            if sep_gt and not re.search(r"[.,]", got):
                cats.append("missing_decimal_point")
            for op, a, b in char_ops(gt, got):
                if op == "S":
                    if a.isdigit() and b.isdigit():
                        cats.append("incorrect_digit")
                    elif frozenset((a, b)) in LOOKALIKE:
                        cats.append("confused_characters")
                    elif not ({a, b} <= set(".,") or a in "$€£¥" or b in "$€£¥"):
                        cats.append("incorrect_character")
                elif op == "D" and a not in " .,":
                    cats.append("missing_characters")
                elif op == "I" and b != " " and b not in ".,":
                    cats.append("extra_characters")
        if v.get("validator_type") == "date":
            cats.append("incorrect_date")
    if (v.get("other_values_in_block") or 0) >= 1:
        cats.append("merged_cells")
    if (v.get("blocks_on_value") or 0) >= 2:
        cats.append("fragmented")
    if v.get("line_box_iou") is not None and v["line_box_iou"] < 0.5:
        cats.append("incorrect_bbox")
    return list(dict.fromkeys(cats)) or ["incorrect_character"]


def error_records(values: list[dict], critical_only: bool = True) -> list[dict]:
    out = []
    for v in values:
        if critical_only and not v.get("critical"):
            continue
        wrong_visible = v["status"] == "visible" and not v.get("correct")
        read_unreadable = v["status"] == "unreadable" and v.get("got") is not None
        if not (wrong_visible or read_unreadable):
            continue
        reasons = list(v.get("reasons") or [])
        sent = v.get("decision") in ("needs_review", "rejected")
        out.append({
            "doc_id": v["doc_id"], "page": v["page"], "field_id": v.get("field_id"), "field": v["name"],
            "field_type": v.get("validator_type"), "category": v.get("category"), "status": v["status"],
            "gt": v.get("gt"), "got": v.get("got"), "confidence": v.get("confidence"), "ocr_pass": v.get("ocr_pass"),
            "decision": v.get("decision"), "reasons": reasons, "validation_status": v.get("validation_status"),
            "validation_detected": v.get("validation_status") in ("invalid", "corrected")
            or any(r not in OCR_EVIDENCE for r in reasons),
            "sent_to_review": sent, "equivalent": bool(v.get("equivalent")),
            "silent": v.get("decision") == "accepted" and not v.get("equivalent"),
            "categories": classify(v), "quality": v.get("quality"), "preprocessing": v.get("preprocessing"),
            "located_by": v.get("located_by")})
    return out

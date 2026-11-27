"""Review decision for one critical value: accepted, needs_review or rejected.

Combines the field-type validation result with the OCR evidence for the line the value came from (line confidence,
line and page quality flags). It never changes the value: `raw_value` is exactly what was passed in.

    accepted      the value is well formed as printed AND nothing in the OCR evidence speaks against it
    needs_review  the value may be right, but some evidence is weak (low confidence, flagged line or page, a correction
                  or repair would be needed, unknown field type); a person must check it against the image
    rejected      the value as read is not a valid value of its type (empty, bad format, failed checksum, ...);
                  a reading that is valid in more than one way (ambiguous, e.g. '1,234') is needs_review instead

A format check is never enough on its own: a valid IBAN or container check digit only says the reading is
consistent, not that it is the printed value. Every reason that applies is reported, not only the first.
"""
from __future__ import annotations

from dataclasses import dataclass, field

from .checks import CORRECTED, INVALID, UNCHECKED, VALID
from .context import FieldContext, explicit_decimals, precision_check

NUMBER_TYPES = ("amount", "measure")  # number types held to a decimal precision (counts are integers by definition)

ACCEPTED, NEEDS_REVIEW, REJECTED = "accepted", "needs_review", "rejected"
DECISIONS = (ACCEPTED, NEEDS_REVIEW, REJECTED)

# Line confidence (min word confidence, 0-100) below which a valid critical value is not auto-accepted. Same value
# as the OCR low_confidence threshold. Chosen on the synthetic development split (docs/REVIEW_DECISIONS.md): with
# blurry pages sent to review, 85-95 removed no further silent error there and only added review work.
ACCEPT_CONFIDENCE = 80.0
# Page quality flags that send every critical value on the page to review. On the development split, values on blurry
# pages that passed every line-level check still included errors; occluded / unreadable_region pages added review work
# without catching an extra error (line-level occlusion is checked per line). rotated / skewed are corrected by
# preprocessing. Callers can pass a different set (review_page_flags=...).
REVIEW_PAGE_FLAGS = ("blurry",)
REVIEW_LINE_FLAGS = {"low_confidence": "line_low_confidence", "occluded": "line_occluded"}


@dataclass(frozen=True)
class Review:
    decision: str
    field_type: str
    raw_value: str
    extracted_value: str | None
    validation_status: str
    reasons: tuple[str, ...]
    confidence: float | None = None
    source_box: list | None = None
    page_number: int | None = None
    candidates: tuple = field(default_factory=tuple)
    expected_format: dict | None = None   # v0.9: expected precision, where it came from, what was observed
    ocr_pass: str | None = None           # v0.9: OCR pass that produced the value's line, when the caller knows it

    def as_dict(self) -> dict:
        return {"decision": self.decision, "field_type": self.field_type, "raw_value": self.raw_value,
                "extracted_value": self.extracted_value, "validation_status": self.validation_status,
                "reasons": list(self.reasons), "confidence": self.confidence,
                "source_box": None if self.source_box is None else list(self.source_box),
                "page_number": self.page_number, "candidates": list(self.candidates),
                "expected_format": None if self.expected_format is None else dict(self.expected_format),
                "ocr_pass": self.ocr_pass}


def review(field_type: str, raw_value: str | None, *, confidence: float | None = None, quality_flags=(),
           page_flags=(), source_box=None, page_number: int | None = None,
           accept_confidence: float = ACCEPT_CONFIDENCE, review_page_flags=REVIEW_PAGE_FLAGS,
           decimal_separator: str | None = None, decimals: int | None = None,
           date_order: str | None = None, context=None, ocr_pass: str | None = None) -> Review:
    """Decide what may be done with one extracted critical value. See the module docstring.

    context (v0.9): FieldContext or dict with unit, decimals, expected_format, column_values, document_values.
    Declared decimals make a value without them invalid; column / document precision is evidence for review only."""
    from . import validate  # late import: field_validation/__init__ imports this module
    raw = "" if raw_value is None else str(raw_value)
    flagged = "low_confidence" in quality_flags
    ctx = FieldContext.coerce(context)
    reasons: list[str] = []
    expected = None
    if field_type in NUMBER_TYPES:
        decimals, ctx_reasons = explicit_decimals(decimals, ctx, decimal_separator)
        reasons += ctx_reasons
    res = validate(field_type, raw, decimal_separator=decimal_separator, decimals=decimals, date_order=date_order,
                   low_confidence=flagged)
    if field_type in NUMBER_TYPES:
        if decimals is not None:
            got = precision_check(field_type, res.value, None, decimal_separator)[0]["observed_decimals"] \
                if res.status == VALID else None
            expected = {"decimals": decimals, "source": "explicit", "unit": None, "support": None, "of": None,
                        "observed_decimals": got}
        elif res.status == VALID and (ctx is not None or field_type == "measure"):
            expected, prec_reasons = precision_check(field_type, res.value, ctx, decimal_separator)
            reasons += prec_reasons
    rejected = False
    candidates = tuple(res.candidates)
    if res.status == INVALID and res.reason == "ambiguous":
        reasons.append("ambiguous")  # valid under more than one reading (e.g. '1,234'): a person or a hint decides
    elif res.status == INVALID:
        rejected = True
        reasons.append(res.reason or "invalid")
    elif res.status == UNCHECKED:
        reasons.append(res.reason or "unchecked")
    elif res.status == CORRECTED:
        reasons += ["correction_not_auto_accepted", res.reason or "corrected"]
        if res.value is not None and res.value not in candidates:
            candidates = (res.value,) + candidates
    if ctx is not None:
        reasons += [r for r in ctx.consistency_reasons if r not in reasons]
    for flag, code in REVIEW_LINE_FLAGS.items():
        if flag in quality_flags:
            reasons.append(code)
    for flag in review_page_flags:
        if flag in page_flags:
            reasons.append(f"page_{flag}")
    if confidence is None:
        reasons.append("no_confidence")
    elif confidence < accept_confidence:
        reasons.append("confidence_below_threshold")
    if rejected:
        decision = REJECTED
    elif reasons or res.status != VALID:
        decision = NEEDS_REVIEW
    else:
        decision, reasons = ACCEPTED, ["checks_passed"]
    return Review(decision, field_type, raw, res.value if res.status == VALID else None, res.status, tuple(reasons),
                  confidence, None if source_box is None else list(source_box), page_number, candidates,
                  expected, ocr_pass)


def review_block_value(field_type: str, raw_value: str, block: dict, page: dict, trace: dict | None = None,
                       **kw) -> Review:
    """`review` for a value taken from one handoff-0.1 block; `page` is the response page that holds the block.

    The value must appear in the block text exactly as given (the value is located, never rebuilt). `trace`: the
    ocr_trace.json written beside the response (v0.9); when given, the block's OCR pass is recorded."""
    text = block.get("text") or ""
    if raw_value is None or str(raw_value) not in text:
        raise ValueError("raw_value must be a substring of the block text, exactly as read")
    if trace is not None and "ocr_pass" not in kw:
        kw["ocr_pass"] = next((b.get("source_pass") for p in trace.get("pages", [])
                               if p.get("page_number") == page.get("page_number")
                               for b in p.get("blocks", []) if b.get("block_id") == block.get("block_id")), None)
    return review(field_type, raw_value, confidence=block.get("confidence"),
                  quality_flags=block.get("quality_flags") or (), page_flags=page.get("quality_flags") or (),
                  source_box=block.get("bbox"), page_number=page.get("page_number"), **kw)

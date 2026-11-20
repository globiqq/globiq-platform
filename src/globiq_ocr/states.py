"""The six field states (spec section 7)."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .config import Thresholds
from .dictionary import FieldDef
from .extract import Candidate
from .normalize import (check_container, check_iban, check_swift, normalize_currency, normalize_date,
                        normalize_number, normalize_weight)
from .types import Box, Word

OCCLUDED_SHARE = 0.2  # share of a value box covered by an occlusion that counts as covered


@dataclass
class PageCoverage:
    page: int
    processed: bool
    full_quality: bool
    occlusions: list[Box] = field(default_factory=list)
    label_hits: dict[str, Box] = field(default_factory=dict)
    label_value_ink: dict[str, bool] = field(default_factory=dict)
    primary_pass: str = "A"  # pass whose reading is preferred on this page
    page_box: Box | None = None  # page outline in the frame of the candidates' boxes


@dataclass
class FieldDecision:
    state: str
    reasons: list[str]
    chosen: Candidate | None = None
    alternatives: list[Candidate] = field(default_factory=list)
    normalized: dict | None = None


def _norm_text(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip())


def _same_place(a: Candidate, b: Candidate) -> bool:
    return a.page == b.page and a.box.iou(b.box) > 0.2


def _occluded(box: Box, page: int, cov: list[PageCoverage]) -> bool:
    return any(box.coverage_by(o) >= OCCLUDED_SHARE for c in cov if c.page == page for o in c.occlusions)


_LETTER_TO_DIGIT = {"O": "0", "o": "0", "D": "0", "I": "1", "l": "1", "S": "5", "B": "8", "Z": "2"}
_DIGIT_TO_LETTER = {"0": "O", "1": "I", "5": "S", "8": "B", "2": "Z"}


def _lookalike_alternatives(kind: str, text: str) -> list[str]:
    """Plausible alternative readings when look-alike characters sit where they don't belong."""
    alts: list[str] = []
    if kind in ("number", "amount", "weight", "hs"):
        # inside numeric tokens, letters are look-alikes of digits
        def fix(tok: str) -> str:
            if re.search(r"\d", tok) and re.fullmatch(r"[\dOoDIlSBZ.,]+", tok):
                return "".join(_LETTER_TO_DIGIT.get(c, c) for c in tok)
            return tok
        cand = " ".join(fix(t) for t in text.split())
        if cand != text:
            alts.append(cand)
    elif kind in ("code", "container"):
        chars = list(text)
        changed = False
        for i, c in enumerate(chars):
            prev = chars[i - 1] if i else ""
            nxt = chars[i + 1] if i + 1 < len(chars) else ""
            if c in _LETTER_TO_DIGIT and (prev.isdigit() or nxt.isdigit()) and not (prev.isalpha() or nxt.isalpha()):
                chars[i] = _LETTER_TO_DIGIT[c]
                changed = True
            elif c in _LETTER_TO_DIGIT and prev.isdigit() and nxt.isdigit():
                chars[i] = _LETTER_TO_DIGIT[c]
                changed = True
        if changed:
            alts.append("".join(chars))
    return alts


def _with_text(c: Candidate, text: str) -> Candidate:
    return Candidate(c.field, text, c.label_text, c.words, c.page, c.link, c.pass_id + ":lookalike", c.row_ref)


def normalize_for(kind: str, raw: str) -> tuple[dict | None, str | None]:
    """(normalized, refusal_reason). Refusal reasons that make a field ambiguous are returned."""
    if kind in ("number", "amount"):
        tokens = [t for t in raw.split() if re.search(r"\d", t)]
        if not tokens:
            return None, None
        v, method = normalize_number(tokens[0])
        if v is None:
            return None, method
        ccy = [t for t in raw.split() if not re.search(r"\d", t)]
        out = {"value": v, "unit": None, "method": method}
        if kind == "amount" and ccy:
            code, _ = normalize_currency(ccy[0])
            out["unit"] = code
        return out, None
    if kind == "weight":
        v, unit = normalize_weight(raw)
        if v is None:
            return None, unit
        return {"value": v, "unit": unit, "method": "weight"}, None
    if kind == "date":
        iso, method = normalize_date(raw)
        return ({"value": iso, "unit": None, "method": method}, None) if iso else (None, method)
    if kind == "currency":
        code, method = normalize_currency(raw)
        return ({"value": code, "unit": None, "method": method}, None) if code else (None, method)
    return None, None


_AMBIGUOUS_REFUSALS = {"ambiguous_separator", "ambiguous_day_month", "ambiguous_symbol"}


def decide_state(fd: FieldDef, doctype: str | None, cands: list[Candidate], coverage: list[PageCoverage],
                 th: Thresholds) -> FieldDecision:
    applicability = fd.applicability.get(doctype) if doctype else None
    if not cands:
        if applicability == "N":
            return FieldDecision("not_applicable", ["field_not_applicable_to_type"])
        for c in coverage:
            box = c.label_hits.get(fd.name)
            if box is None:
                continue
            if any(box.coverage_by(o) > 0 or o.coverage_by(box) > 0 for o in c.occlusions):
                return FieldDecision("unreadable", ["occluded_by_stamp"])
            if c.label_value_ink.get(fd.name):
                return FieldDecision("unreadable", ["value_area_unreadable"])
            return FieldDecision("not_present", ["label_without_value"])
        if any(not c.processed for c in coverage):
            return FieldDecision("not_processed", ["page_not_processed"])
        if not all(c.full_quality for c in coverage):
            return FieldDecision("not_processed", ["coverage_incomplete"])
        return FieldDecision("not_present", ["not_found_on_clear_pages"])

    # prefer pass A / text layer as the primary reading; B confirms or contradicts
    primary = {c.page: c.primary_pass for c in coverage}
    ranked = sorted(cands, key=lambda c: (0 if c.pass_id in ("T", primary.get(c.page, "A")) else 1,
                                          c.page, c.box.y0))
    chosen = ranked[0]
    others = ranked[1:]
    same_place = [c for c in others if _same_place(c, chosen)]
    elsewhere = [c for c in others if not _same_place(c, chosen)]
    alternatives: list[Candidate] = []
    reasons: list[str] = []
    state = "extracted"

    def flag(s: str, reason: str) -> None:
        nonlocal state
        reasons.append(reason)
        if state == "extracted" or (state == "ambiguous" and s == "unreadable"):
            state = s

    conf_words = [w for w in chosen.words if w.conf is not None]
    if _occluded(chosen.box, chosen.page, coverage):
        good = [w for w in conf_words if w.conf >= th.accept_word_conf]
        if conf_words and len(good) >= 0.5 * len(conf_words):
            flag("ambiguous", "partly_occluded")
        else:
            flag("unreadable", "occluded_by_stamp")

    disagree = [c for c in same_place if _norm_text(c.raw_text) != _norm_text(chosen.raw_text)]
    if disagree:
        flag("ambiguous", "passes_disagree")
        alternatives += disagree
    distinct = {}
    for c in elsewhere:
        t = _norm_text(c.raw_text)
        if t != _norm_text(chosen.raw_text) and t not in distinct:
            distinct[t] = c
    if distinct:
        flag("ambiguous", "multiple_candidates")
        alternatives += list(distinct.values())
    if chosen.link == "between":
        flag("ambiguous", "between_labels")
    if not _occluded(chosen.box, chosen.page, coverage):
        b, h = chosen.box, max(chosen.box.height, 1.0)
        reach = Box(b.x0 - 1.5 * h, b.y0, b.x1 + 1.5 * h, b.y1)  # the value may continue under a stamp
        if any(reach.intersection(o) > 0 for c in coverage if c.page == chosen.page for o in c.occlusions):
            flag("ambiguous", "next_to_stamp")
    page_box = next((c.page_box for c in coverage if c.page == chosen.page), None)
    if page_box is not None:
        margin = 0.01 * page_box.width
        if chosen.box.x1 >= page_box.x1 - margin or chosen.box.x0 <= page_box.x0 + margin:
            flag("ambiguous", "touches_page_edge")

    if conf_words and min(w.conf for w in conf_words) < th.accept_word_conf:
        if any(w.conf >= th.accept_word_conf for w in conf_words):
            flag("ambiguous", "low_confidence")
        else:
            flag("unreadable", "low_confidence")

    alts = _lookalike_alternatives(fd.kind, chosen.raw_text)
    if alts:
        low = not conf_words or min(w.conf for w in conf_words) < th.lookalike_conf
        if low or fd.kind in ("number", "amount", "weight"):
            flag("ambiguous", "lookalike_characters")
            alternatives += [_with_text(chosen, a) for a in alts]

    normalized, refusal = normalize_for(fd.kind, chosen.raw_text)
    if refusal in _AMBIGUOUS_REFUSALS:
        flag("ambiguous", refusal)
    elif refusal in ("not_a_number", "not_a_weight") and fd.kind in ("number", "amount", "weight"):
        flag("ambiguous", "format_check_failed")
    elif fd.kind in ("number", "amount", "weight") and \
            sum(1 for t in chosen.raw_text.split() if re.search(r"\d", t)) > 1:
        flag("ambiguous", "format_check_failed")  # one field, one number: "77 71" may be 77.71
    if fd.kind in ("code", "container", "swift", "iban") and re.search(r"[^A-Za-z0-9\-/._ ]", chosen.raw_text):
        flag("ambiguous", "unexpected_character")
        fixed = chosen.raw_text.replace("$", "S").replace("§", "S")
        if fixed != chosen.raw_text:
            alternatives.append(_with_text(chosen, fixed))
    if fd.kind == "hs" and not re.fullmatch(r"\d{4}(\.?\d{2}){0,3}", chosen.raw_text.strip()):
        flag("ambiguous", "format_check_failed")
    if fd.kind == "container" and not check_container(chosen.raw_text):
        flag("ambiguous", "format_check_failed")
    if fd.kind == "iban" and not check_iban(chosen.raw_text):
        flag("ambiguous", "format_check_failed")
    if fd.kind == "swift" and not check_swift(chosen.raw_text):
        flag("ambiguous", "format_check_failed")

    if state != "extracted":
        normalized = normalized if state == "ambiguous" and refusal is None and not alts else None
        if state == "ambiguous" and (disagree or distinct or alts):
            normalized = None
    return FieldDecision(state, reasons, chosen, alternatives, normalized)

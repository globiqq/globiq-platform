"""Candidate field values with evidence (spec section 9, stage 9). Rule-based: labels, layout, formats."""
from __future__ import annotations

import re
from dataclasses import dataclass

from .dictionary import FIELDS, GENERIC_TAX_LABELS, OTHER_PARTY_ROLES
from .layout import find_value_for_label
from .types import Box, Line, Word


@dataclass
class Candidate:
    field: str
    raw_text: str
    label_text: str | None
    words: list[Word]
    page: int
    link: str          # same_line | below | between | from_total | table_cell | text_layer
    pass_id: str       # A (oriented) | B (cleaned) | T (PDF text layer)
    row_ref: int | None = None

    @property
    def box(self) -> Box:
        return Box.union_of([w.box for w in self.words])

    @property
    def min_conf(self) -> float | None:
        confs = [w.conf for w in self.words if w.conf is not None]
        return min(confs) if confs else None


@dataclass
class LabelHit:
    field: str          # dictionary field, "role:<name>" or "tax_generic"
    label_text: str
    box: Box
    line: Line
    n_words: int


def _norm_token(t: str) -> str:
    return re.sub(r"[^a-z0-9#/&]", "", t.lower())


def _edit1(a: str, b: str) -> bool:
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) <= 1
    if len(a) > len(b):
        a, b = b, a
    return any(b[:i] + b[i + 1:] == a for i in range(len(b)))


def _token_match(label_tok: str, text_tok: str) -> bool:
    if label_tok == text_tok:
        return True
    return len(label_tok) >= 5 and _edit1(label_tok, text_tok)


def _label_table() -> list[tuple[str, list[str]]]:
    rows: list[tuple[str, list[str]]] = []
    for f in FIELDS.values():
        for lab in f.labels:
            rows.append((f.name, lab.split()))
    for role, labs in OTHER_PARTY_ROLES.items():
        for lab in labs:
            rows.append((f"role:{role}", lab.split()))
    for lab in GENERIC_TAX_LABELS:
        rows.append(("tax_generic", lab.split()))
    rows.sort(key=lambda r: -sum(len(t) for t in r[1]))  # longest label wins
    return [(f, [_norm_token(t) for t in toks]) for f, toks in rows]


_LABELS = _label_table()


def match_labels(lines: list[Line]) -> list[LabelHit]:
    """Label phrases at the start of a segment, or right after another label's value is impossible to tell,
    so only segment-initial labels and labels following a colon-terminated value are accepted."""
    hits: list[LabelHit] = []
    for line in lines:
        toks = [_norm_token(w.text) for w in line.words]
        used = [False] * len(toks)
        for field, lab in _LABELS:
            n = len(lab)
            for i in range(len(toks) - n + 1):
                if any(used[i:i + n]):
                    continue
                # a label starts a segment, or follows a word ending with ':' (two pairs on one line)
                if i > 0 and not line.words[i - 1].text.endswith(":") and not used[i - 1]:
                    continue
                if all(_token_match(lab[k], toks[i + k]) for k in range(n)):
                    # bare labels must end the phrase: next token is a colon-word end or value
                    words = line.words[i:i + n]
                    if not words[-1].text.endswith(":") and i + n < len(toks) and field == "total_value" \
                            and lab == ["total"] and not re.search(r"\d", line.words[i + n].text):
                        continue
                    for k in range(i, i + n):
                        used[k] = True
                    hits.append(LabelHit(field, " ".join(w.text for w in words),
                                         Box.union_of([w.box for w in words]), line, n))
                    break
    return hits


_NUM_TOKEN = re.compile(r"^[\dOolISB.,]*\d[\dOolISB.,]*$")
_CCY_TOKEN = re.compile(r"^([A-Z]{3}|[$€£¥₹]|US\$|E£)$")
_UNIT_TOKEN = re.compile(r"^(kgs?|kilos?|kilograms?|lbs?|mt|tons?|tonnes?|g)\.?$", re.I)


def _shape(kind: str, words: list[Word]) -> list[Word]:
    """Keep the part of the value text that fits the field kind."""
    words = [w for w in words if w.text not in (":", "#", "-")]
    if not words:
        return []
    if kind == "code" or kind == "swift":
        return words[:1]
    if kind in ("number",):
        nums = [w for w in words if _NUM_TOKEN.match(w.text)]
        return nums[:1]
    if kind == "weight":
        for i, w in enumerate(words):
            if _NUM_TOKEN.match(w.text):
                if i + 1 < len(words) and _UNIT_TOKEN.match(words[i + 1].text):
                    return [w, words[i + 1]]
                return [w]
        return []
    if kind == "amount":
        for i, w in enumerate(words):
            if _NUM_TOKEN.match(w.text):
                if i > 0 and _CCY_TOKEN.match(words[i - 1].text):
                    return [words[i - 1], w]
                if i + 1 < len(words) and _CCY_TOKEN.match(words[i + 1].text):
                    return [w, words[i + 1]]
                return [w]
        return []
    if kind == "container":
        joined = "".join(w.text for w in words[:3])
        if re.match(r"[A-Z]{4}[\s-]?\d{6,7}", " ".join(w.text for w in words[:2])):
            return words[:2] if not re.fullmatch(r"[A-Z]{4}\d{7}", words[0].text) else words[:1]
        return words[:1] if joined else []
    if kind == "date":
        from .normalize import normalize_date
        for n in (3, 2, 1):  # longest leading run of words that reads as a date
            if len(words) >= n and normalize_date(" ".join(w.text for w in words[:n]))[1] not in ("not_a_date",):
                return words[:n]
        return words[:1]
    return words


def _party_block_owner(hit: LabelHit, party_hits: list[LabelHit]) -> str | None:
    above = [p for p in party_hits if p.box.y1 <= hit.box.y0 + 1 and p.box.x0 < hit.box.x1 and
             p.box.x1 + 3 * hit.box.height > hit.box.x0]
    if not above:
        return None
    owner = max(above, key=lambda p: p.box.y1)
    if owner.field == "supplier_name":
        return "supplier_tax_id"
    if owner.field == "buyer_name":
        return "buyer_tax_id"
    return None


def extract_header_fields(lines_by_pass: dict[str, list[Line]], page: int
                          ) -> tuple[list[Candidate], dict[str, dict[str, Box]]]:
    """Header and shipment-level candidates for every pass, and where each label was seen per pass."""
    cands: list[Candidate] = []
    seen: dict[str, dict[str, Box]] = {}
    for pass_id, lines in lines_by_pass.items():
        hits = match_labels(lines)
        boxes = [h.box for h in hits]
        seen[pass_id] = {}
        party_hits = [h for h in hits if h.field in ("supplier_name", "buyer_name", "consignee")
                      or h.field.startswith("role:")]
        for h in hits:
            field = h.field
            if field == "tax_generic":
                field = _party_block_owner(h, party_hits)
                if field is None:
                    continue
            seen[pass_id].setdefault(field, h.box)
            kind = FIELDS[field].kind if field in FIELDS else "party"
            for text, words, link in find_value_for_label(h.box, h.line, lines, boxes):
                shaped = _shape(kind, words)
                if not shaped:
                    continue
                raw = " ".join(w.text for w in shaped)
                cands.append(Candidate(field, raw, h.label_text, shaped, page, link, pass_id))
                if field == "total_value" and _CCY_TOKEN.match(shaped[0].text):
                    cands.append(Candidate("currency", shaped[0].text, h.label_text, [shaped[0]], page,
                                           "from_total", pass_id))
                elif field == "total_value" and len(shaped) == 2 and _CCY_TOKEN.match(shaped[1].text):
                    cands.append(Candidate("currency", shaped[1].text, h.label_text, [shaped[1]], page,
                                           "from_total", pass_id))
    return cands, seen

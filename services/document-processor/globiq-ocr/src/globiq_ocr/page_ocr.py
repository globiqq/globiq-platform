"""Read one page image: text lines, pixel boxes, reading order, engine confidence, image-quality flags.

OCR only (handoff 0.1): no document type, fields, tables or interpretation. Text is returned exactly as the
engine read it. Internally the page may be rotated, deskewed, upscaled and cleaned; every box is mapped back
to the pixels of the image that was delivered.
"""
from __future__ import annotations

import re
import statistics
import time
from dataclasses import dataclass, field

import cv2
import numpy as np

from .config import Limits, Thresholds
from .engines import OcrEngine, OcrTimeout
from .layout import build_lines, row_order
from .preprocess import prepare
from .quality import assess_page, flatten
from .text_signals import line_signals, page_convention
from .types import Box, Line, Word

# Rule text sent in engine.low_confidence_rule. Keep in step with assemble_blocks().
LOW_CONFIDENCE_RULE = (
    "Set on a line when the lowest Tesseract LSTM word confidence in the line is below {accept:g} (0-100 scale), "
    "or when a second Tesseract pass reads different text at the same place (over a cleaned copy of the page; on "
    "pages flagged blurry, the line is read from a sharpened copy and checked against a differently sharpened copy), "
    "or when the line's text has a shape that OCR errors produce: a grouped number followed by a space and two "
    "digits (41.144 31), a number grouped in the other number convention than the rest of the page uses (1.380 on "
    "a page that writes 1,234.56), or a long ungrouped number in a row of two or more numbers on a page that groups "
    "thousands. The text itself is never changed. "
    "Threshold and checks chosen on synthetic development documents; not universal."
)
CONFIDENCE_SEMANTICS = (
    "Tesseract {version} LSTM word confidence, 0-100 (higher = more certain; not a calibrated probability). "
    "A line's value is the lowest word confidence among its words."
)


@dataclass
class Block:
    text: str
    bbox: list[float] | None
    confidence: float | None
    flags: list[str] = field(default_factory=list)
    source_pass: str | None = None   # v0.9: pass that read the line (A gray, B cleaned, S1/S2 sharpened); not in handoff


@dataclass
class PageOCR:
    status: str                      # text_found | no_text_found | failed
    failure: dict | None
    width: int
    height: int
    quality_flags: list[str]
    blocks: list[Block]              # in reading order
    passes: dict = field(default_factory=dict)  # v0.9: primary / secondary pass, sharpened, passes run (no text)


def _text(words: list[Word]) -> str:
    return " ".join(w.text for w in sorted(words, key=lambda w: w.box.x0))


def _other_pass_text(line: Line, other: list[Line]) -> str | None:
    words = [w for l in other for w in l.words
             if line.box.x0 - 2 <= w.box.center[0] <= line.box.x1 + 2
             and line.box.y0 - 2 <= w.box.center[1] <= line.box.y1 + 2]
    return _text(words) if words else None


def _clip(b: Box, w: int, h: int) -> list[float]:
    return [round(min(max(b.x0, 0.0), w), 1), round(min(max(b.y0, 0.0), h), 1),
            round(min(max(b.x1, 0.0), w), 1), round(min(max(b.y1, 0.0), h), 1)]


OCCLUSION_WEAK_SHARE = 0.3  # share of words inside a coloured area that must read weakly to call it covering text


def confirm_occlusions(rgb: np.ndarray, regions: list[Box], words: list[Word], accept: float) -> list[Box]:
    """Keep coloured regions that actually cover text.

    A region covers text when at least 30% of the OCR words inside it are not confidently read, or when it contains strokes much
    darker than its own colour (dark text seen through a stamp). Coloured headers with readable white text,
    coloured titles and logos are therefore not occlusions.
    """
    if not regions:
        return []
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    out = []
    for r in regions:
        inside = [w for w in words if w.box.intersection(r) > 0.3 * w.box.area and w.conf is not None]
        weak = [w for w in inside if w.conf < accept]
        if weak and len(weak) >= OCCLUSION_WEAK_SHARE * len(inside):  # one weak logo letter is not enough
            out.append(r)
            continue
        x0, y0, x1, y1 = (int(v) for v in (r.x0, r.y0, r.x1, r.y1))
        patch = hsv[y0:y1, x0:x1]
        sat = patch[..., 1] > 70
        if sat.sum() < 50:
            continue
        v = patch[..., 2][sat].astype(np.int32)
        if (v < np.median(v) - 60).mean() > 0.008:  # dark strokes seen through the colour
            out.append(r)
    return out


def unread_ink(gray: np.ndarray, words: list[Word], occlusions: list[Box]) -> bool:
    """True when text-sized dark ink is present that no OCR word accounts for.

    Runs on the upright, deskewed page (prepared frame) so ruling lines stay straight and can be removed.
    """
    if not words:
        return False
    h = statistics.median(w.box.height for w in words) or 10.0
    ink = (flatten(gray) < 110).astype(np.uint8) * 255
    H, W = ink.shape
    # solid dark areas (header bars, filled boxes) are not text: letter strokes vanish under this opening, fills stay
    k_fill = max(9, int(min(H, W) * 0.012)) | 1
    dark = (gray < 120).astype(np.uint8) * 255  # raw tones: flattening turns a fill light and leaves scraps at its border
    fills = cv2.morphologyEx(dark, cv2.MORPH_OPEN, np.ones((k_fill, k_fill), np.uint8))
    ink[cv2.dilate(fills, np.ones((k_fill, k_fill), np.uint8)) > 0] = 0
    lines = cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (max(25, W // 20), 1)))
    lines |= cv2.morphologyEx(ink, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(25, H // 20))))
    ink[cv2.dilate(lines, np.ones((5, 5), np.uint8)) > 0] = 0
    for wd in words:
        b = wd.box
        ink[int(max(0, b.y0 - 4)):int(max(0, b.y1 + 4)), int(max(0, b.x0 - 4)):int(max(0, b.x1 + 4))] = 0
    for o in occlusions:
        ink[int(max(0, o.y0)):int(max(0, o.y1)), int(max(0, o.x0)):int(max(0, o.x1))] = 0
    k = max(3, int(h * 0.6))
    blobs = cv2.dilate(ink, np.ones((max(1, k // 3), k), np.uint8))
    n, labels, stats, _ = cv2.connectedComponentsWithStats(blobs)
    count = 0
    for i in range(1, n):
        x, y, bw, bh, area = stats[i]
        if 0.5 * h <= bh <= 3 * h and bw >= 2 * h:
            fill = (ink[y:y + bh, x:x + bw] > 0).mean()
            if fill > 0.08:  # text is dense ink; thin leftovers of rules and borders are not
                count += 1
    return count >= 2


# Unsharp-mask settings for pages assessed as blurry: (sigma in original-image pixels, amount). The sigma is scaled by
# the preprocessing upscale. Chosen on the synthetic development split; every setting tried (sigma 1.5-3, amount
# 1-3) improved blurred pages a lot, see docs/RELIABILITY_AUDIT.md. Real-world blur is not Gaussian: unverified.
SHARPEN_PRIMARY = (1.5, 3.0)
SHARPEN_CHECK = (2.0, 2.0)


def unsharp(gray: np.ndarray, sigma: float, amount: float) -> np.ndarray:
    """gray + amount * (gray - Gaussian(gray, sigma)), clipped to 0..255."""
    g = gray.astype(np.float32)
    return np.clip(g + amount * (g - cv2.GaussianBlur(g, (0, 0), sigma)), 0, 255).astype(np.uint8)


def _confident(line: Line, accept: float) -> bool:
    return any(w.conf is not None and w.conf >= accept for w in line.words)


def _confident_chars(line: Line, accept: float) -> int:
    return sum(sum(c.isalnum() for c in w.text) for w in line.words if w.conf is not None and w.conf >= accept)


def _strength(lines: list[Line], accept: float) -> float:
    return sum(len(w.text) for l in lines for w in l.words if w.conf is not None and w.conf >= accept)


def choose_passes(lines: dict[str, list[Line]], sharpened: bool, th: Thresholds) -> tuple[str, str]:
    """(primary, secondary). v0.7 rule: B if it reads > 1.1 x A's confident characters, else A. On pages with
    sharpened passes, S1 (checked against S2) replaces that choice only when it reads more confident characters than
    the chosen unsharpened pass, or always when sharpen_gate is off (v0.8)."""
    def strength(pid):
        return _strength(lines[pid], th.accept_word_conf)
    primary, secondary = ("B", "A") if strength("B") > 1.1 * strength("A") else ("A", "B")
    if sharpened and (not th.sharpen_gate or strength("S1") > strength(primary)):
        return "S1", "S2"
    return primary, secondary


_NUMBER = re.compile(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?|\d+(?:[.,]\d+)?")


def _fill_evidence(line: Line, th: Thresholds) -> bool:
    """Enough confident text to add a line the primary pass did not read: fill_min_confident_chars confident letters
    or digits, or a number read with confidence whatever its length (short package counts and quantities are real
    text; texture fragments are mostly letters and marks)."""
    if _confident_chars(line, th.accept_word_conf) >= th.fill_min_confident_chars:
        return True
    return all(w.conf is not None and w.conf >= th.accept_word_conf and _NUMBER.fullmatch(w.text) for w in line.words)


def _same_text(a: Line, b: Line) -> bool:
    return re.sub(r"\s", "", _text(a.words)) == re.sub(r"\s", "", _text(b.words))


def assemble_blocks(lines: dict[str, list[Line]], primary: str, secondary: str, transform, occlusions: list[Box],
                    W: int, H: int, th: Thresholds) -> list[Block]:
    """Blocks in reading order from the primary pass's lines, plus (fill_from_other_passes) lines another pass read
    where the primary pass read nothing. Text, boxes and confidences are taken as read; only flags are derived."""
    def strength(pid: str) -> float:
        return _strength(lines[pid], th.accept_word_conf)

    use = list(lines[primary])
    origin = {id(l): primary for l in use}
    added: set[int] = set()
    if th.fill_from_other_passes:
        others = sorted((p for p in lines if p != primary), key=strength, reverse=True)
        need_agreement = th.fill_require_agreement and len(others) > 1
        for pid in others:
            for l in lines[pid]:
                if not _confident(l, th.accept_word_conf) or any(l.box.intersection(u.box) > 0 for u in use):
                    continue
                if not _fill_evidence(l, th):
                    continue
                if need_agreement and not any(_same_text(l, m) and l.box.intersection(m.box) > 0
                                              for q in others if q != pid for m in lines[q]):
                    continue
                use.append(l)
                added.add(id(l))
                origin[id(l)] = pid

    to_orig = transform.to_original
    blocks: list[Block] = []
    for line in row_order(use):
        words = [w for w in line.words if w.text]
        if not words:
            continue
        text = _text(words)
        confs = [w.conf for w in words if w.conf is not None]
        conf = round(min(confs), 2) if confs else None
        bflags: list[str] = []
        # an added line exists only where the primary pass read nothing, so there is no second reading to compare
        other = None if id(line) in added else _other_pass_text(line, lines[secondary])
        disagree = other is not None and re.sub(r"\s", "", other) != re.sub(r"\s", "", text)
        if (conf is not None and conf < th.accept_word_conf) or disagree:
            bflags.append("low_confidence")
        box = to_orig(line.box)
        if any(box.intersection(o) > 0 for o in occlusions):
            bflags.append("occluded")
        blocks.append(Block(text, _clip(box, W, H), conf, bflags, origin.get(id(line))))

    if th.text_shape_checks:  # flags are only added; text, boxes and confidences stay as read
        convention = page_convention([b.text for b in blocks])
        for b in blocks:
            if "low_confidence" not in b.flags and line_signals(b.text, convention):
                b.flags.insert(0, "low_confidence")
    return blocks


def read_page(rgb: np.ndarray, dpi: float, engine: OcrEngine, limits: Limits, th: Thresholds) -> PageOCR:
    H, W = rgb.shape[:2]
    quality = assess_page(rgb, int(round(dpi)))
    # never decide "no text" from pixels alone: faint, sparse text looks blank to a pixel count
    prep = prepare(rgb, quality, int(round(dpi)))
    deadline = time.monotonic() + limits.page_timeout_s
    passes = [("A", prep.gray_oriented), ("B", prep.cleaned)]
    sharpened = th.sharpen_blurry and "blurry" in quality.issues
    if sharpened:
        for pid, (sigma, amount) in (("S1", SHARPEN_PRIMARY), ("S2", SHARPEN_CHECK)):
            passes.append((pid, unsharp(prep.gray_oriented, sigma * prep.upscale, amount)))
    lines: dict[str, list[Line]] = {}
    for pid, image in passes:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise OcrTimeout()
        lines[pid] = build_lines(engine.recognize(image, timeout_s=remaining), 0, th.line_gap_split)

    primary, secondary = choose_passes(lines, sharpened, th)

    to_orig = prep.transform.to_original
    primary_words = [Word(w.text, to_orig(w.box), w.conf) for l in lines[primary] for w in l.words]
    occlusions = confirm_occlusions(rgb, quality.occlusions, primary_words, th.accept_word_conf)

    flags: list[str] = []
    if prep.rotation_deg:
        flags.append("rotated")
    if prep.deskew_deg or "skewed" in quality.issues:
        flags.append("skewed")
    if "blurry" in quality.issues:
        flags.append("blurry")
    if "low_contrast" in quality.issues:
        flags.append("low_contrast")
    if quality.edge_cut:
        flags.append("cropped_edge")
    if occlusions:
        flags.append("occluded")

    blocks = assemble_blocks(lines, primary, secondary, prep.transform, occlusions, W, H, th)

    prep_words = [w for pid in lines for l in lines[pid] for w in l.words]
    prep_occl = [prep.transform.to_prepared(o) for o in occlusions]
    if unread_ink(prep.gray_oriented, prep_words, prep_occl):
        flags.append("unreadable_region")
    status = "text_found" if blocks else "no_text_found"
    return PageOCR(status, None, W, H, flags, blocks,
                   {"primary_pass": primary, "secondary_pass": secondary, "sharpened": sharpened,
                    "passes_run": list(lines)})

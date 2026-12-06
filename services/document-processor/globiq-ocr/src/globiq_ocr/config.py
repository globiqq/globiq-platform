from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    max_bytes: int = 25 * 1024 * 1024
    max_megapixels: float = 40.0
    page_timeout_s: float = 60.0


@dataclass(frozen=True)
class Thresholds:
    # Tesseract word confidence (0-100) below which a line is flagged low_confidence.
    accept_word_conf: float = 80.0
    # Also flag lines whose text has a shape OCR errors produce (text_signals.py). Never changes text.
    text_shape_checks: bool = True
    # Horizontal gap, in median word heights, that ends a line segment (layout.build_lines).
    line_gap_split: float = 1.2
    # On pages assessed as blurry, add two recognition passes over unsharp-masked copies of the page; the stronger
    # sharpening becomes the primary reading and the other one the agreement check (page_ocr.SHARPEN_*).
    sharpen_blurry: bool = True
    # Add a line read by another pass where the primary pass read nothing at all (no overlapping line) and the line
    # has at least one word at or above accept_word_conf. The added line keeps its own text, confidence and flags.
    fill_from_other_passes: bool = True
    # v0.9: a filled line needs at least this many confident (>= accept_word_conf) letters or digits, unless it is a
    # number read with confidence (short counts such as '4' or '26' are real text).
    fill_min_confident_chars: int = 3
    # v0.9, off by default: when the primary pass has more than one other pass beside it (pages with sharpened
    # passes), a filled line must be read the same way (spaces ignored) by two of them. On the synthetic development
    # split it lost real lines (line CER 1.20% -> 1.42%, critical values with no line 50 -> 66) and there is no
    # labelled real photo to show a benefit; available for real-document testing.
    fill_require_agreement: bool = False
    # v0.9, off by default: on blurry pages, the sharpened reading is primary only if it reads more confident text
    # than the better unsharpened pass (the v0.7 strength rule); otherwise the v0.7 choice between A and B stands.
    # On the synthetic development split it lowered exact reading of unit prices (97.9% -> 97.0%), quantities
    # (97.4% -> 96.8%) and amounts (99.9% -> 99.6%): confident-character counts are a poor judge on blurred pages.
    # It removed most fragment blocks on two of Ragab's photographed samples (no ground truth): test it on real
    # photographed documents before turning it on.
    sharpen_gate: bool = False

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

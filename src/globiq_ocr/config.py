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

from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    max_bytes: int = 25 * 1024 * 1024
    max_pages: int = 50
    max_megapixels: float = 40.0
    page_timeout_s: float = 60.0
    dpi: int = 300


@dataclass(frozen=True)
class Thresholds:
    # Tesseract word confidence (0-100) at or above which a word counts as read.
    accept_word_conf: float = 80.0
    # Look-alike characters in codes/numbers below this confidence make a value ambiguous.
    lookalike_conf: float = 90.0

"""End to end: the page reader adds low_confidence from text-shape signals and leaves the text unchanged."""
import pytest

from globiq_ocr.config import Limits, Thresholds
from globiq_ocr.engines import TesseractEngine
from globiq_ocr.page_ocr import LOW_CONFIDENCE_RULE, read_page

from helpers import text_image

LINES = [(150, 200, "Invoice Total: 1,234.56"), (150, 320, "Net Weight: 12,500.00 kg"),
         (150, 440, "Total Packages: 1.380"), (150, 560, "Gross Weight: 41.144 31"),
         (150, 680, "Description: Frozen Strawberries")]


@pytest.fixture(scope="module")
def pages():
    img = text_image(LINES)
    eng = TesseractEngine(lang="eng")
    on = read_page(img, 300, eng, Limits(), Thresholds())
    off = read_page(img, 300, eng, Limits(), Thresholds(text_shape_checks=False))
    return on, off


def _by_text(page, needle):
    return next(b for b in page.blocks if needle in b.text)


def test_text_shape_signals_add_the_flag(pages):
    on, off = pages
    for needle in ("1.380", "41.144 31"):
        assert "low_confidence" in _by_text(on, needle).flags
        assert "low_confidence" not in _by_text(off, needle).flags  # read with high confidence by Tesseract


def test_clean_lines_stay_unflagged(pages):
    on, _ = pages
    for needle in ("1,234.56", "12,500.00", "Strawberries"):
        assert "low_confidence" not in _by_text(on, needle).flags


def test_text_and_confidence_are_unchanged(pages):
    on, off = pages
    assert [(b.text, b.confidence, b.bbox) for b in on.blocks] == [(b.text, b.confidence, b.bbox) for b in off.blocks]


def test_rule_text_describes_the_new_signals():
    rule = LOW_CONFIDENCE_RULE.format(accept=80)
    assert "space and two digits" in rule and "number convention" in rule and "two or more numbers" in rule
    assert "upper-case word" not in rule

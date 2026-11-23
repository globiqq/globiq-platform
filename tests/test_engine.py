import hashlib

import cv2
import pytest

from globiq_ocr.engines import OcrTimeout, TesseractEngine
from globiq_ocr.platform_paths import IS_WINDOWS, tessdata_dir
from helpers import text_image


@pytest.fixture(scope="module")
def page():
    return cv2.cvtColor(text_image([(300, 400, "Invoice No: INV-00427"), (300, 500, "Total: USD 12,450.00")]),
                        cv2.COLOR_RGB2GRAY)


def test_recognizes_words_with_boxes(page, no_network):
    eng = TesseractEngine()
    words = eng.recognize(page, timeout_s=30)
    by = {w.text: w for w in words}
    assert "INV-00427" in by
    w = by["INV-00427"]
    assert 0 < w.conf <= 100
    assert 300 < w.box.x0 < w.box.x1 < 1500 and 380 < w.box.y0 < w.box.y1 < 470
    assert "12,450.00" in by


def test_model_digest_and_version():
    eng = TesseractEngine()
    with open(tessdata_dir() / "eng.traineddata", "rb") as f:
        assert eng.model_digest == hashlib.sha256(f.read()).hexdigest()
    assert eng.name == "tesseract" and eng.version.startswith("5.")


def test_timeout(page):
    with pytest.raises(OcrTimeout):
        TesseractEngine().recognize(page, timeout_s=0.001)

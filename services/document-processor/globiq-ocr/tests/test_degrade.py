import numpy as np

from globiq_ocr.evaluation.degrade import CONDITIONS, EXPECTED_FLAG, degrade_page
from helpers import text_image

ITEMS = [{"text": "2,500.00 kg", "box_px": [400.0, 1000.0, 700.0, 1040.0]},
         {"text": "INV-1", "box_px": [2200.0, 300.0, 2400.0, 340.0]}]


def page():
    return text_image([(400, 1000, "2,500.00 kg"), (2200, 300, "INV-1")])


def test_conditions_and_expected_flags():
    assert "photo" in CONDITIONS and EXPECTED_FLAG["stamp"] == "occluded" and "clean" not in EXPECTED_FLAG


def test_stamp_marks_covered_strings():
    img, items, _ = degrade_page(page(), "stamp", 1, ITEMS, 150)
    assert any(it.get("occluded") for it in items)


def test_rot90_moves_boxes_onto_text():
    img, items, _ = degrade_page(page(), "rot90", 1, ITEMS, 150)
    x0, y0, x1, y1 = (int(v) for v in items[0]["box_px"])
    assert (img[y0:y1, x0:x1] < 128).mean() > 0.05


def test_low_res_scales_boxes_and_dpi():
    img, items, dpi = degrade_page(page(), "low_res", 1, ITEMS, 150)
    assert dpi == 100 and abs(items[0]["box_px"][0] - 400 * img.shape[1] / 2480) < 1


def test_crop_marks_cut_strings():
    img, items, _ = degrade_page(page(), "crop_edge", 1, ITEMS, 150)
    assert items[1].get("cut") and not items[0].get("cut")


def test_upright_positions_are_kept():
    _, items, _ = degrade_page(page(), "rot90", 1, ITEMS, 150)
    assert items[0]["upright_px"] == ITEMS[0]["box_px"] and items[0]["box_px"] != ITEMS[0]["box_px"]

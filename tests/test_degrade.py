import numpy as np

from globiq_ocr.evaluation.degrade import CONDITIONS, degrade
from helpers import text_image

FIELDS = {"gross_weight": {"state": "extracted", "raw_text": "2,500.00 kg", "page": 0,
                           "box_px": [400.0, 1000.0, 700.0, 1040.0], "acceptable_states": ["extracted"]},
          "invoice_number": {"state": "extracted", "raw_text": "INV-1", "page": 0,
                             "box_px": [2200.0, 300.0, 2400.0, 340.0], "acceptable_states": ["extracted"]},
          "po_number": {"state": "not_present", "raw_text": None, "page": None, "box_px": None,
                        "acceptable_states": ["not_present"]}}


def page():
    return text_image([(400, 1000, "2,500.00 kg"), (2200, 300, "INV-1")])


def test_conditions_list():
    assert CONDITIONS == ["clean", "blur", "low_res", "skew", "rot90", "rot180", "noise_jpeg",
                          "shadow_low_contrast", "stamp", "crop_edge"]


def test_stamp_covers_target_field_and_relaxes_truth():
    img, fields, dpi = degrade(page(), "stamp", 1, FIELDS, 300)
    gw = fields["gross_weight"]
    assert set(gw["acceptable_states"]) == {"unreadable", "ambiguous"}
    x0, y0, x1, y1 = (int(v) for v in gw["box_px"])
    region = img[y0:y1, x0:x1].astype(int)
    assert (np.abs(region[..., 0] - region[..., 2]) > 40).mean() > 0.3  # coloured ink over the value
    assert "not_processed" in fields["po_number"]["acceptable_states"]


def test_rot90_moves_boxes():
    img, fields, _ = degrade(page(), "rot90", 1, FIELDS, 300)
    assert img.shape[:2] == (2480, 3508)
    x0, y0, x1, y1 = fields["gross_weight"]["box_px"]
    sub = img[int(y0):int(y1), int(x0):int(x1)]
    assert (sub < 128).mean() > 0.05  # text is still inside the moved box


def test_low_res_halves_boxes_and_dpi():
    img, fields, dpi = degrade(page(), "low_res", 1, FIELDS, 300)
    assert dpi == 150 and abs(img.shape[1] - 1240) <= 1
    assert abs(fields["gross_weight"]["box_px"][0] - 200) < 1


def test_crop_edge_marks_cut_fields():
    img, fields, _ = degrade(page(), "crop_edge", 1, FIELDS, 300)
    assert img.shape[1] < 2480
    assert "extracted" not in fields["invoice_number"]["acceptable_states"]
    assert fields["gross_weight"]["acceptable_states"] == ["extracted"]

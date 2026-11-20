import json

import numpy as np
import pypdfium2 as pdfium
import pytesseract
import pytest

from globiq_ocr.evaluation.generator import generate_document

TYPES = ["commercial_invoice", "packing_list", "bill_of_lading", "purchase_order"]


def test_deterministic(tmp_path):
    a = generate_document("commercial_invoice", 1, 7, tmp_path / "a")
    b = generate_document("commercial_invoice", 1, 7, tmp_path / "b")
    ta = json.loads(a.with_suffix("").with_suffix(".truth.json").read_text()) if False else \
        json.loads((a.parent / (a.stem + ".truth.json")).read_text())
    tb = json.loads((b.parent / (b.stem + ".truth.json")).read_text())
    assert ta == tb


@pytest.mark.parametrize("doc_type", TYPES)
def test_all_families_generate(tmp_path, doc_type):
    for fam in range(1, 7):
        p = generate_document(doc_type, fam, 1, tmp_path)
        t = json.loads((p.parent / (p.stem + ".truth.json")).read_text())
        assert t["doc_type"] == doc_type and t["page_lines"][0]
        states = {v["state"] for v in t["fields"].values()}
        assert "extracted" in states


def _render(pdf, page=0):
    doc = pdfium.PdfDocument(str(pdf))
    img = np.array(doc[page].render(scale=300 / 72).to_pil().convert("L"))
    doc.close()
    return img


@pytest.mark.parametrize("family", [1, 2, 3, 4, 5, 6])
def test_truth_boxes_land_on_text(tmp_path, family):
    p = generate_document("commercial_invoice", family, 3, tmp_path)
    t = json.loads((p.parent / (p.stem + ".truth.json")).read_text())
    img = _render(p)
    checked = 0
    for key, f in t["fields"].items():
        if f["state"] != "extracted" or f["page"] != 0 or checked >= 10:
            continue
        x0, y0, x1, y1 = (int(round(v)) for v in f["box_px"])
        crop = img[max(0, y0 - 6):y1 + 6, max(0, x0 - 6):x1 + 6]
        crop = np.pad(crop, 30, constant_values=255)
        txt = pytesseract.image_to_string(crop, config="--psm 7").strip()
        from globiq_ocr.evaluation.metrics import cer
        # the box must frame the value: allow OCR slips, not missing or extra words
        assert cer(f["raw_text"].replace(" ", ""), txt.replace(" ", "")) <= 0.15, (key, txt, f["raw_text"])
        checked += 1
    assert checked >= 5


def test_specials_generate(tmp_path):
    for sp in ["long_table", "lookalike_codes", "between_labels", "blank_value", "injection_text"]:
        dt = "packing_list" if sp == "between_labels" else "commercial_invoice"
        p = generate_document(dt, 1, 1, tmp_path, special=sp)
        t = json.loads((p.parent / (p.stem + ".truth.json")).read_text())
        if sp == "long_table":
            assert t["n_pages"] >= 2
        if sp == "blank_value":
            assert t["fields"]["po_number"]["state"] == "not_present"
        if sp == "between_labels":
            assert t["fields"]["net_weight"]["acceptable_states"] == ["ambiguous"]

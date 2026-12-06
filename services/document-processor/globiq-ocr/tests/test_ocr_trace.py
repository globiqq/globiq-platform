"""v0.9: which OCR pass produced each block, reported beside the response (never inside it: the handoff 0.1 schema
does not allow extra block fields). The trace holds no document text."""
import json

import numpy as np
from PIL import Image

from globiq_ocr.handoff import process_request, run_folder
from globiq_ocr.page_ocr import PageOCR

from helpers import text_image


def _request(tmp_path, n_pages=1):
    pages = []
    for k in range(1, n_pages + 1):
        img = text_image([(100, 100 + 60 * i, f"Invoice line {i} total 1,234.56") for i in range(8)], size=(1240, 900),
                         font_px=26)
        Image.fromarray(img).save(tmp_path / f"p{k}.png")
        pages.append({"page_number": k, "image_file": f"p{k}.png",
                      "image": {"format": "png", "width": 1240, "height": 900, "dpi": 150}, "rotation_applied_deg": 0})
    return {"schema_version": "ocr_request/0.1", "document_id": "d_7aace0000001", "pages": pages}


def test_trace_lists_the_pass_of_every_block_without_text(tmp_path):
    trace = {}
    resp = process_request(_request(tmp_path), tmp_path, trace=trace)
    page, tpage = resp["pages"][0], trace["pages"][0]
    assert tpage["page_number"] == 1 and tpage["primary_pass"] in ("A", "B", "S1") and tpage["sharpened"] is False
    assert [b["block_id"] for b in tpage["blocks"]] == [b["block_id"] for b in page["blocks"]]
    assert all(b["source_pass"] in ("A", "B", "S1", "S2") for b in tpage["blocks"])
    dumped = json.dumps(trace)
    assert all(b["text"] not in dumped for b in page["blocks"] if len(b["text"]) > 3)   # no document text


def test_response_is_identical_with_and_without_trace(tmp_path):
    req = _request(tmp_path)
    assert process_request(req, tmp_path) == process_request(req, tmp_path, trace={})


def test_run_folder_writes_the_trace_only_when_asked(tmp_path):
    out, inc = tmp_path / "out", tmp_path / "in"
    (out / "d_7aace0000001").mkdir(parents=True)
    req = _request(out / "d_7aace0000001")
    for p in req["pages"]:
        p["image_file"] = "d_7aace0000001/" + p["image_file"]
    (out / "d_7aace0000001" / "request.json").write_text(json.dumps(req))
    run_folder(out, inc)
    assert not (inc / "d_7aace0000001" / "ocr_trace.json").exists()
    run_folder(out, inc, trace=True)
    t = json.loads((inc / "d_7aace0000001" / "ocr_trace.json").read_text())
    assert t["document_id"] == "d_7aace0000001" and t["pages"][0]["blocks"]


def test_page_ocr_keeps_pass_information():
    p = PageOCR("text_found", None, 10, 10, [], [])
    assert p.passes == {}

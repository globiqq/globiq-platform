"""v1.0: evaluator self-check — synthetic documents converted into the real-document format (labelled synthetic)."""
import json

import numpy as np
from PIL import Image

from globiq_ocr.realworld import dataset as ds
from globiq_ocr.realworld import synthetic_check as sc
from globiq_ocr.realworld.ground_truth import validate_gt

from helpers import text_image


def _synthetic_root(tmp_path):
    """One packing list, one page at 150 DPI, in the layout eval/ocr uses (manifest, outgoing, truth, _base)."""
    src = tmp_path / "syn"
    did = "d_aaaaaaaaaaaa"
    (src / "outgoing" / did).mkdir(parents=True)
    (src / "truth").mkdir()
    (src / "_base").mkdir()
    img = text_image([(100, 100, "Invoice No: INV-7"), (100, 300, "15.58"), (400, 300, "Total 99.10")], size=(1200, 800))
    Image.fromarray(img).convert("L").save(src / "outgoing" / did / "p0001.png", dpi=(150, 150))
    req = {"schema_version": "ocr_request/0.1", "document_id": did, "pages": [
        {"page_number": 1, "image_file": f"{did}/p0001.png", "image": {"format": "png", "width": 1200, "height": 800,
                                                                         "dpi": 150}, "rotation_applied_deg": 0}]}
    (src / "outgoing" / did / "request.json").write_text(json.dumps(req))
    items = [{"text": "Invoice No: INV-7", "box_px": [98, 98, 420, 150]},
             {"text": "15.58", "box_px": [98, 298, 220, 350]},
             {"text": "Total 99.10", "box_px": [398, 298, 1300, 350], "cut": True}]  # runs off the page (crop)
    (src / "truth" / f"{did}.json").write_text(json.dumps({"document_id": did, "pages": {"1": {"items": items}}}))
    base_items = [[{"text": "Invoice No: INV-7", "box_px": [196, 196, 840, 300]},
                   {"text": "15.58", "box_px": [196, 596, 440, 700]},
                   {"text": "Total 99.10", "box_px": [796, 596, 1300, 700]}]]
    base = {"fields": {
        "invoice_number": {"state": "extracted", "raw_text": "INV-7", "page": 0, "box_px": [600, 196, 840, 300]},
        "cbm#0": {"state": "extracted", "raw_text": "15.58", "page": 0, "box_px": [196, 596, 440, 700]},
        "total_value": {"state": "extracted", "raw_text": "99.10", "page": 0, "box_px": [1100, 596, 1300, 700]},
        "iban": {"state": "not_present", "raw_text": None, "page": None, "box_px": None}},
        "items": base_items}
    (src / "_base" / "packing_list_f1_s1.truth.json").write_text(json.dumps(base))
    manifest = [{"document_id": did, "doc_type": "packing_list", "family": 1, "seed": 1, "condition": "crop_edge",
                 "special": None, "split": "dev"}]
    (src / "manifest.json").write_text(json.dumps(manifest))
    return src, did


def test_conversion_is_labelled_synthetic_and_keeps_the_pixels(tmp_path):
    src, did = _synthetic_root(tmp_path)
    mapping = sc.convert(src, tmp_path / "rw", split="dev")
    m = ds.load_dataset(tmp_path / "rw")
    assert m["source"] == "synthetic" and m["name"].startswith("SYNTHETIC")
    (doc,) = m["documents"]
    assert mapping == [{"doc_id": doc["doc_id"], "synthetic_id": did, "condition": "crop_edge"}]
    assert doc["doc_id"].startswith("syn_") and doc["pages"][0]["dpi"] == 150 and doc["quality"] == ["cropped"]
    a = np.array(Image.open(src / "outgoing" / did / "p0001.png").convert("RGB"))
    b = np.array(Image.open(tmp_path / "rw" / doc["pages"][0]["image"]).convert("RGB"))
    assert (a == b).all()


def test_converted_ground_truth_is_valid_and_maps_rows_hidden_and_absent_values(tmp_path):
    src, _ = _synthetic_root(tmp_path)
    sc.convert(src, tmp_path / "rw", split="dev")
    (doc,) = ds.load_dataset(tmp_path / "rw")["documents"]
    raw = json.loads((tmp_path / "rw" / "ground_truth" / f"{doc['doc_id']}.json").read_text())
    rep = validate_gt(raw, doc)
    assert rep.verified and not rep.errors
    assert "SYNTHETIC" in raw["annotation"]["notes"] and "not a person" in raw["annotation"]["annotator"]
    f = {x["name"]: x for x in raw["fields"]}
    assert f["invoice_number"]["text"] == "INV-7" and f["invoice_number"]["line_id"] == "l0"
    assert (f["cbm"]["row"], f["cbm"]["table"], f["cbm"]["line_id"]) == (0, "items", "l1")
    assert f["total_value"]["status"] == "unreadable" and f["total_value"]["text"] is None  # cut by the crop
    assert f["total_value"]["bbox"][2] == 1200 and f["total_value"]["line_id"] == "l2"  # box clipped to the page
    assert f["iban"]["status"] == "not_present"
    # lines in reading order; a line a person cannot read (cut, or under a stamp) is an unreadable line, no text
    lines = raw["pages"][0]["lines"]
    assert [ln["id"] for ln in lines] == ["l0", "l1", "l2"]
    assert lines[2]["status"] == "unreadable" and "text" not in lines[2]


def test_agreement_counts_same_and_different_readings_and_decisions():
    mapping = [{"doc_id": "syn_1", "synthetic_id": "d_1", "condition": "clean"}]
    ev = {"documents": [{"doc_id": "syn_1", "values": [
        {"page": 1, "key": "cbm#0", "critical": True, "status": "visible", "gt": "1.68", "got": "1.68",
         "correct": True, "decision": "accepted"},
        {"page": 1, "key": "amount#0", "critical": True, "status": "visible", "gt": "6,569.84", "got": "6,969.84",
         "correct": False, "decision": "needs_review"},
        {"page": 1, "key": "quantity#0", "critical": True, "status": "visible", "gt": "4", "got": None,
         "correct": False, "decision": "missing"}]}]}
    synth = {("d_1", 1, "cbm#0"): {"ref": "1.68", "got": "1.68", "wrong": False, "decision": {"convention": "accepted"}},
             ("d_1", 1, "amount#0"): {"ref": "6,569.84", "got": "6,969.84", "wrong": True,
                                      "decision": {"convention": "accepted"}},
             ("d_1", 1, "quantity#0"): {"ref": "4", "got": "4", "wrong": False, "decision": {"convention": "accepted"}}}
    a = sc.agreement(ev, mapping, synth)
    assert a["compared"] == 3 and a["same_reading"] == 2 and a["same_correctness"] == 2
    assert a["same_decision"] == 1
    assert {d["key"] for d in a["disagreements"]} == {"amount#0", "quantity#0"}
    assert a["only_realworld"] == 0 and a["only_synthetic"] == 0


def test_held_out_synthetic_documents_go_to_the_held_out_split(tmp_path):
    src, _ = _synthetic_root(tmp_path)
    sc.convert(src, tmp_path / "a", split="dev")
    sc.convert(src, tmp_path / "b", split="dev", dest_split="heldout")
    assert ds.load_dataset(tmp_path / "a")["documents"][0]["split"] == "dev"
    assert ds.load_dataset(tmp_path / "b")["documents"][0]["split"] == "heldout"


def test_selfcheck_end_to_end_on_a_saved_response(tmp_path):
    from test_realworld_eval import block
    src, did = _synthetic_root(tmp_path)
    resp = {"schema_version": "ocr_response/0.1", "document_id": did, "pages": [
        {"page_number": 1, "status": "text_found", "failure": None, "quality_flags": [],
         "image": {"width": 1200, "height": 800, "coordinate_system": "image_pixels_top_left"},
         "blocks": [block(0, "Invoice No: INV-7", [96, 96, 424, 152]), block(1, "15.58", [96, 296, 224, 352])]}]}
    (src / "incoming" / did).mkdir(parents=True)
    (src / "incoming" / did / "response.json").write_text(json.dumps(resp))
    out = sc.run_selfcheck(src, tmp_path / "rw", split="dev")
    a = out["agreement"]
    assert a["compared"] == 2 and a["same_reading"] == 2 and a["same_decision"] == 2
    md = (tmp_path / "rw" / "selfcheck.md").read_text()
    assert "SYNTHETIC" in md and "Same OCR reading at the value's place: 100.00% (2/2)" in md
    ev_md = (tmp_path / "rw" / "runs" / "synthetic-responses" / "results" / "evaluation.md").read_text()
    assert "SYNTHETIC DATASET" in ev_md


def test_selfcheck_command_line(tmp_path, capsys):
    from globiq_ocr.realworld.__main__ import main
    from test_realworld_eval import block
    src, did = _synthetic_root(tmp_path)
    resp = {"schema_version": "ocr_response/0.1", "document_id": did, "pages": [
        {"page_number": 1, "status": "text_found", "failure": None, "quality_flags": [],
         "image": {"width": 1200, "height": 800, "coordinate_system": "image_pixels_top_left"},
         "blocks": [block(0, "Invoice No: INV-7", [96, 96, 424, 152])]}]}
    (src / "incoming" / did).mkdir(parents=True)
    (src / "incoming" / did / "response.json").write_text(json.dumps(resp))
    assert main(["selfcheck", str(src), str(tmp_path / "rw"), "--split", "dev", "--seeds", "1"]) == 0
    assert "SYNTHETIC" in capsys.readouterr().out
    assert (tmp_path / "rw" / "selfcheck.md").exists()

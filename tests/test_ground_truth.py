"""v1.0: ground-truth annotation format (realworld.ground_truth). Only verified annotations are evaluated; the
validator reports every problem with its location instead of guessing."""
import copy

import pytest

from globiq_ocr.realworld import ground_truth as gt

MANIFEST_DOC = {"doc_id": "r_0123456789ab", "doc_type": "commercial_invoice", "language": "en",
                "pages": [{"page": 1, "image": "pages/r_0123456789ab/p0001.png", "width": 1240, "height": 1754, "dpi": 150}]}

GOOD = {
    "schema_version": "globiq_gt/1.0", "doc_id": "r_0123456789ab", "doc_type": "commercial_invoice", "language": "en",
    "annotation": {"status": "verified", "annotator": "A. Elbelsha", "verified_by": "M. Ragab", "verified_on": "2026-12-01"},
    "pages": [{"page": 1, "quality": ["photo", "blurry"],
               "lines": [{"id": "l1", "text": "Invoice No: INV-2026-0042", "bbox": [100, 100, 600, 130]},
                         {"id": "l2", "text": "1.68", "bbox": [900, 400, 980, 430]}]}],
    "fields": [
        {"id": "f1", "page": 1, "name": "invoice_number", "status": "visible", "text": "INV-2026-0042",
         "bbox": [330, 100, 600, 130], "line_id": "l1"},
        {"id": "f2", "page": 1, "name": "cbm", "row": 0, "table": "items", "status": "visible", "text": "1.68",
         "bbox": [900, 400, 980, 430], "unit": "m3", "decimals": 2},
        {"id": "f3", "page": 1, "name": "gross_weight", "status": "unreadable", "text": None, "bbox": [900, 450, 990, 480]},
        {"id": "f4", "page": 1, "name": "iban", "status": "not_present"},
    ],
}


def check(doc):
    return gt.validate_gt(doc, MANIFEST_DOC)


def test_good_annotation_has_no_errors():
    rep = check(GOOD)
    assert rep.errors == [] and rep.verified


def test_parsed_fields_carry_type_category_and_criticality():
    doc = gt.parse_gt(GOOD, MANIFEST_DOC)
    f = {x.id: x for x in doc.fields}
    assert (f["f2"].validator_type, f["f2"].category, f["f2"].critical) == ("measure", "quantity", True)
    assert f["f2"].key == "cbm#0" and f["f1"].key == "invoice_number"
    assert f["f3"].status == "unreadable" and f["f4"].status == "not_present"
    assert doc.pages[1].quality == ["photo", "blurry"]


def test_draft_annotation_is_reported_as_not_verified():
    d = copy.deepcopy(GOOD)
    d["annotation"] = {"status": "draft", "annotator": "A. Elbelsha"}
    rep = check(d)
    assert rep.errors == [] and not rep.verified


@pytest.mark.parametrize("mutate,message", [
    (lambda d: d["fields"][0].update(text=None), "visible field needs its exact text"),
    (lambda d: d["fields"][1].update(bbox=[900, 400, 1300, 430]), "outside the page"),
    (lambda d: d["fields"][1].update(status="blurred"), "status"),
    (lambda d: d["annotation"].pop("verified_by"), "verified_by"),
    (lambda d: d["fields"][0].update(page=2), "page 2"),
    (lambda d: d["fields"][1].update(decimals=3), "decimals"),
    (lambda d: d["fields"].append(dict(d["fields"][0])), "duplicate field id"),
    (lambda d: d["fields"][0].update(line_id="l9"), "line_id"),
    (lambda d: d["fields"][0].update(text="INV-0042"), "not in line"),
    (lambda d: d.update(doc_id="r_ffffffffffff"), "doc_id"),
    (lambda d: d["fields"][1].update(bbox=[980, 400, 900, 430]), "bbox"),
])
def test_problems_are_reported(mutate, message):
    d = copy.deepcopy(GOOD)
    mutate(d)
    rep = check(d)
    assert any(message in e for e in rep.errors), rep.errors


def test_unknown_field_name_is_a_warning_not_an_error():
    d = copy.deepcopy(GOOD)
    d["fields"].append({"id": "f9", "page": 1, "name": "vessel_eta", "status": "visible", "text": "12 Jan",
                        "bbox": [10, 10, 50, 30]})
    rep = check(d)
    assert rep.errors == [] and any("vessel_eta" in w for w in rep.warnings)
    f9 = next(f for f in gt.parse_gt(d, MANIFEST_DOC).fields if f.id == "f9")
    assert f9.validator_type is None and not f9.critical


def test_critical_field_without_bbox_is_a_warning():
    d = copy.deepcopy(GOOD)
    del d["fields"][1]["bbox"]
    rep = check(d)
    assert rep.errors == [] and any("bbox" in w for w in rep.warnings)


def test_ambiguous_field_keeps_its_alternatives():
    d = copy.deepcopy(GOOD)
    d["fields"].append({"id": "f5", "page": 1, "name": "quantity", "status": "ambiguous", "text": "100",
                        "alternatives": ["1000"], "bbox": [10, 500, 60, 530]})
    f5 = next(f for f in gt.parse_gt(d, MANIFEST_DOC).fields if f.id == "f5")
    assert f5.alternatives == ("1000",)


def test_critical_field_list_matches_the_specification():
    assert set(gt.CRITICAL_FIELDS) >= {"invoice_number", "invoice_date", "currency", "quantity", "unit_price", "amount",
                                       "total_value", "net_weight", "gross_weight", "cbm", "hs_code",
                                       "container_number", "iban"}


def test_unreadable_line_needs_a_box_but_no_text():
    doc = copy.deepcopy(GOOD)
    doc["pages"][0]["lines"].append({"id": "l3", "status": "unreadable", "bbox": [900, 450, 990, 480]})
    doc["fields"][2]["line_id"] = "l3"
    assert check(doc).errors == []
    doc["pages"][0]["lines"][2]["status"] = "smudged"
    assert any("status must be" in e for e in check(doc).errors)


def test_visible_field_cannot_sit_on_an_unreadable_line():
    doc = copy.deepcopy(GOOD)
    doc["pages"][0]["lines"][1] = {"id": "l2", "status": "unreadable", "bbox": [900, 400, 980, 430]}
    doc["fields"][1]["line_id"] = "l2"
    assert any("unreadable line" in e for e in check(doc).errors)


def test_json_schema_accepts_the_example_and_rejects_a_visible_value_without_text():
    jsonschema = pytest.importorskip("jsonschema")
    import json
    from pathlib import Path
    schema = json.loads((Path(__file__).parents[1] / "docs" / "ground_truth.schema.json").read_text())
    jsonschema.validate(GOOD, schema)
    bad = copy.deepcopy(GOOD)
    bad["fields"][0]["text"] = None
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(bad, schema)
    sk = gt.skeleton(MANIFEST_DOC)
    jsonschema.validate(sk, schema)


def test_verifier_should_be_a_second_person():
    doc = copy.deepcopy(GOOD)
    doc["annotation"]["verified_by"] = doc["annotation"]["annotator"]
    rep = check(doc)
    assert rep.verified and any("second person" in w for w in rep.warnings)
    assert not any("second person" in w for w in check(GOOD).warnings)

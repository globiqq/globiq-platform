"""Tests for the OCR handoff validator (ocr_handoff_validator.py) and the JSON Schemas.

SYNTHETIC inputs only (the contract examples and hand-built variations). They show the validator accepts the agreed shape and
rejects the listed mistakes; they say nothing about the quality of any OCR engine.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/ocr_handoff -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ocr_test_support as S  # noqa: E402

V = S.V


def codes(report, kind="errors"):
    return {e["code"] for e in report[kind]}


@pytest.fixture
def req():
    return S.example("example_request.json")


@pytest.fixture
def resp():
    return S.example("example_response.json")


# ------------------------------------------------------------------ valid
def test_contract_examples_are_valid_together(req, resp):
    assert V.validate_request(req)["valid"]
    report = V.validate_response(resp, req)
    assert report["valid"], report
    assert report["warnings"] == []


def test_response_without_request_is_still_checked_structurally(resp):
    assert V.validate_response(resp)["valid"]


def test_null_bbox_and_null_confidence_are_valid(resp):
    block = resp["pages"][0]["blocks"][2]
    assert block["bbox"] is None and block["confidence"] is None
    assert V.validate_response(resp)["valid"]


def test_word_level_blocks_are_accepted_but_not_regrouped(resp):
    resp["pages"][0]["blocks"][0]["level"] = "word"
    assert V.validate_response(resp)["valid"]


def test_confidence_scale_is_not_constrained(resp):
    resp["pages"][0]["blocks"][0]["confidence"] = 97.5   # an engine may report 0..100 or a log-probability
    resp["pages"][0]["blocks"][1]["confidence"] = -3.2
    assert V.validate_response(resp)["valid"]


# ------------------------------------------------------------------ invalid responses
def mutate(path_fn):
    def apply(resp):
        path_fn(resp)
        return resp
    return apply


INVALID_RESPONSES = {
    "schema_version_unsupported": lambda r: r.update(schema_version="ocr_response/9.9"),
    "document_id_invalid": lambda r: r.update(document_id="invoice_123"),
    "unexpected_field": lambda r: r.update(document_type="invoice"),
    "missing_field": lambda r: r.pop("engine"),
    "engine_identity_missing": lambda r: r["engine"].update(version=""),
    "status_invalid": lambda r: r["pages"][0].update(status="done"),
    "failure_required": lambda r: r["pages"][2].update(failure=None),
    "failure_not_allowed": lambda r: r["pages"][0].update(failure={"code": "x", "message": "y"}),
    "blocks_required": lambda r: r["pages"][0].update(blocks=[]),
    "blocks_not_allowed": lambda r: r["pages"][1].update(blocks=[S.ocr_block(0, "x", [0, 0, 5, 5])]),
    "image_required": lambda r: r["pages"][0].update(image=None),
    "coordinate_system_invalid": lambda r: r["pages"][0]["image"].update(coordinate_system="pdf_points"),
    "image_size_invalid": lambda r: r["pages"][0]["image"].update(width=0),
    "bbox_invalid": lambda r: r["pages"][0]["blocks"][0].update(bbox=[10, 10, 5, 5]),
    "bbox_wrong_length": lambda r: r["pages"][0]["blocks"][0].update(bbox=[1, 2, 3]),
    "reading_order_duplicate": lambda r: r["pages"][0]["blocks"][1].update(reading_order=0),
    "reading_order_invalid": lambda r: r["pages"][0]["blocks"][1].update(reading_order=-1),
    "block_id_duplicate": lambda r: r["pages"][0]["blocks"][1].update(block_id="p1-b0000"),
    "level_invalid": lambda r: r["pages"][0]["blocks"][0].update(level="paragraph"),
    "text_not_string": lambda r: r["pages"][0]["blocks"][0].update(text=123),
    "confidence_invalid": lambda r: r["pages"][0]["blocks"][0].update(confidence="high"),
    "wrong_type_flags": lambda r: r["pages"][0]["blocks"][0].update(quality_flags="low_confidence"),
}


@pytest.mark.parametrize("name", sorted(INVALID_RESPONSES))
def test_invalid_responses_are_rejected(name, req, resp):
    INVALID_RESPONSES[name](resp)
    report = V.validate_response(resp, req)
    assert not report["valid"]
    expected = {"bbox_wrong_length": "bbox_invalid", "wrong_type_flags": "wrong_type"}.get(name, name)
    assert expected in codes(report), (expected, report["errors"])


@pytest.mark.parametrize("extra", ["fields", "entities", "tables", "rows", "cells", "document_type", "semantic_type", "normalized_text"])
def test_semantic_keys_are_rejected_because_ocr_returns_text_only(extra, req, resp):
    resp["pages"][0]["blocks"][0][extra] = "anything"
    report = V.validate_response(resp, req)
    assert "unexpected_field" in codes(report)


def test_table_structure_on_a_page_is_rejected(req, resp):
    resp["pages"][0]["table"] = {"rows": [["a", "b"]]}
    assert "unexpected_field" in codes(V.validate_response(resp, req))


def test_non_object_inputs_are_rejected():
    assert codes(V.validate_response([])) == {"not_an_object"}
    assert codes(V.validate_request("x")) == {"not_an_object"}


# ------------------------------------------------------------------ request/response consistency
def test_mismatched_document_id_is_rejected(req, resp):
    resp["document_id"] = "d_000000000000"
    assert "document_id_mismatch" in codes(V.validate_response(resp, req))


def test_missing_page_is_rejected(req, resp):
    del resp["pages"][2]
    report = V.validate_response(resp, req)
    assert "page_missing" in codes(report)
    assert "page 3" in [e["message"] for e in report["errors"] if e["code"] == "page_missing"][0]


def test_duplicate_page_is_rejected(req, resp):
    resp["pages"].append(S.clone(resp["pages"][1]))
    assert "page_duplicate" in codes(V.validate_response(resp, req))


def test_unrequested_page_is_rejected(req, resp):
    resp["pages"].append(S.ocr_page(S.clone(req) | {"pages": req["pages"] + [S.clone(req["pages"][0]) | {"page_number": 9}]}, 9, status="no_text_found"))
    assert "page_unexpected" in codes(V.validate_response(resp, req))


def test_page_numbers_must_be_one_based(req, resp):
    resp["pages"][0]["page_number"] = 0
    assert "page_number_invalid" in codes(V.validate_response(resp, req))


def test_image_size_that_differs_from_the_request_is_rejected(req, resp):
    resp["pages"][0]["image"]["width"] = 1000
    assert "image_size_mismatch" in codes(V.validate_response(resp, req))


def test_out_of_order_pages_only_warn(req, resp):
    resp["pages"].reverse()
    report = V.validate_response(resp, req)
    assert report["valid"]
    assert "page_order" in codes(report, "warnings")


# ------------------------------------------------------------------ warnings (kept, never silently dropped)
def test_low_confidence_block_is_valid_and_kept(req, resp):
    report = V.validate_response(resp, req)
    block = resp["pages"][0]["blocks"][1]
    assert report["valid"] and block["quality_flags"] == ["low_confidence"] and block["text"] == "1O0O"


def test_low_confidence_flag_without_documented_rule_warns(req, resp):
    resp["engine"]["low_confidence_rule"] = None
    report = V.validate_response(resp, req)
    assert report["valid"] and "low_confidence_rule_missing" in codes(report, "warnings")


def test_low_confidence_flag_without_confidence_value_warns(req, resp):
    resp["pages"][0]["blocks"][1]["confidence"] = None
    assert "low_confidence_without_confidence" in codes(V.validate_response(resp, req), "warnings")


def test_confidence_without_semantics_warns(req, resp):
    resp["engine"]["confidence_semantics"] = None
    assert "confidence_semantics_missing" in codes(V.validate_response(resp, req), "warnings")


def test_normalized_coordinates_warn(req, resp):
    for b in resp["pages"][0]["blocks"]:
        if b["bbox"]:
            b["bbox"] = [0.1, 0.1, 0.4, 0.2]
    assert "bbox_looks_normalized" in codes(V.validate_response(resp, req), "warnings")


def test_bbox_far_outside_image_warns(req, resp):
    resp["pages"][0]["blocks"][0]["bbox"] = [100, 100, 5000, 200]
    report = V.validate_response(resp, req)
    assert report["valid"] and "bbox_out_of_image" in codes(report, "warnings")


def test_unknown_quality_flag_warns_but_is_kept(req, resp):
    resp["pages"][0]["quality_flags"].append("coffee_stain")
    report = V.validate_response(resp, req)
    assert report["valid"] and "unknown_quality_flag" in codes(report, "warnings")


def test_failed_page_with_low_confidence_elsewhere_is_not_a_failed_page(req, resp):
    assert resp["pages"][0]["status"] == "text_found" and "low_confidence" in resp["pages"][0]["blocks"][1]["quality_flags"]


def test_empty_text_block_warns(req, resp):
    resp["pages"][0]["blocks"][0]["text"] = "   "
    assert "empty_text" in codes(V.validate_response(resp, req), "warnings")


# ------------------------------------------------------------------ invalid requests
INVALID_REQUESTS = {
    "schema_version_unsupported": lambda r: r.update(schema_version="x"),
    "document_id_invalid": lambda r: r.update(document_id="invoice_pdf2"),
    "page_number_invalid": lambda r: r["pages"][0].update(page_number=0),
    "page_duplicate": lambda r: r["pages"][1].update(page_number=1),
    "page_order": lambda r: r["pages"].reverse(),
    "image_file_invalid": lambda r: r["pages"][0].update(image_file="../secret/p1.png"),
    "image_file_absolute": lambda r: r["pages"][0].update(image_file="/home/me/p1.png"),
    "image_file_drive": lambda r: r["pages"][0].update(image_file="C:/Users/me/p1.png"),
    "image_file_backslash": lambda r: r["pages"][0].update(image_file="d_9f2c41a7b3e8\\p0001.png"),
    "image_format_unsupported": lambda r: r["pages"][0]["image"].update(format="jpeg"),
    "image_size_invalid": lambda r: r["pages"][0]["image"].update(height=-5),
    "dpi_invalid": lambda r: r["pages"][0]["image"].update(dpi=0),
    "rotation_invalid": lambda r: r["pages"][0].update(rotation_applied_deg=45),
    "unexpected_field": lambda r: r.update(source="some/dataset"),
    "pages_invalid": lambda r: r.update(pages=[]),
}


@pytest.mark.parametrize("name", sorted(INVALID_REQUESTS))
def test_invalid_requests_are_rejected(name, req):
    INVALID_REQUESTS[name](req)
    report = V.validate_request(req)
    assert not report["valid"]
    expected = {"image_file_absolute": "image_file_invalid", "image_file_drive": "image_file_invalid",
                "image_file_backslash": "image_file_invalid"}.get(name, name)
    assert expected in codes(report), (expected, report["errors"])


def test_request_may_skip_pages_but_must_not_use_page_zero(req):
    req["pages"] = [req["pages"][0], req["pages"][2]]
    assert V.validate_request(req)["valid"]


# ------------------------------------------------------------------ image files and CLI
def test_image_files_are_checked(tmp_path):
    pdf = S.build_pdf(tmp_path / "scan.pdf", [{"text": S.INVOICE_PAGE, "image_only": True}])
    reading, report = S.prepare(tmp_path, pdf)
    root = tmp_path / "handoff" / "outgoing"
    assert V.check_images(report["request"], root)["valid"]
    (root / report["request"]["pages"][0]["image_file"]).unlink()
    assert "image_file_missing" in codes(V.check_images(report["request"], root))


def test_cli_exit_codes(tmp_path):
    import subprocess
    script = str(S.ROOT / "ocr_integration" / "ocr_handoff_validator.py")
    ok = subprocess.run([sys.executable, "-I", script, "--request", str(S.CONTRACT / "example_request.json"),
                         "--response", str(S.CONTRACT / "example_response.json")], capture_output=True, text=True)
    assert ok.returncode == 0 and "VALID" in ok.stdout
    bad = tmp_path / "bad.json"
    bad.write_text("{not json", encoding="utf-8")
    unreadable = subprocess.run([sys.executable, "-I", script, "--response", str(bad)], capture_output=True, text=True)
    assert unreadable.returncode == 2
    resp = S.example("example_response.json")
    resp["document_id"] = "d_000000000000"
    wrong = tmp_path / "wrong.json"
    wrong.write_text(json.dumps(resp), encoding="utf-8")
    mismatch = subprocess.run([sys.executable, "-I", script, "--request", str(S.CONTRACT / "example_request.json"),
                               "--response", str(wrong)], capture_output=True, text=True)
    assert mismatch.returncode == 1 and "document_id_mismatch" in mismatch.stdout


def test_validator_is_standalone_standard_library_only():
    text = (S.ROOT / "ocr_integration" / "ocr_handoff_validator.py").read_text(encoding="utf-8")
    imports = {line.split()[1].split(".")[0] for line in text.splitlines() if line.startswith(("import ", "from "))}
    assert imports <= {"sys", "argparse", "json", "math", "re", "struct", "pathlib"}, imports


# ------------------------------------------------------------------ JSON Schemas agree with the examples and the structural rules
jsonschema = pytest.importorskip("jsonschema")


def schema(name):
    return json.loads((S.CONTRACT / name).read_text(encoding="utf-8"))


def test_schema_files_accept_the_examples(req, resp):
    jsonschema.validate(req, schema("ocr_request.schema.json"))
    jsonschema.validate(resp, schema("ocr_response.schema.json"))


@pytest.mark.parametrize("name", ["unexpected_field", "status_invalid", "failure_required", "failure_not_allowed", "blocks_required",
                                  "blocks_not_allowed", "image_required", "coordinate_system_invalid", "document_id_invalid",
                                  "schema_version_unsupported", "missing_field", "level_invalid", "text_not_string", "confidence_invalid"])
def test_schema_rejects_the_structural_mistakes_the_validator_rejects(name, resp):
    INVALID_RESPONSES[name](resp)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(resp, schema("ocr_response.schema.json"))


@pytest.mark.parametrize("name", ["schema_version_unsupported", "document_id_invalid", "page_number_invalid", "image_file_invalid",
                                  "image_format_unsupported", "image_size_invalid", "dpi_invalid", "rotation_invalid", "unexpected_field",
                                  "pages_invalid"])
def test_request_schema_rejects_structural_mistakes(name, req):
    INVALID_REQUESTS[name](req)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(req, schema("ocr_request.schema.json"))

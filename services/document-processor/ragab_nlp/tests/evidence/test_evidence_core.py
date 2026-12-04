"""Stage 06 Evidence - contract and negative tests on a REAL small PDF -> REAL Reading -> hand-built Extraction -> REAL Interpretation (see evidence_fixtures.py).
Every test evaluates the real output of build_evidence(); the expected statuses are written out explicitly. All data is synthetic.

Run (from the project root):
    python -m pytest ragab_nlp/tests/evidence/test_evidence_core.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evidence_fixtures as F  # noqa: E402

EV = F.EV
RULES = EV.load_rules()
TOTAL, INV, CUR = "header/total_value", "header/invoice_number", "header/currency"
Q1, DESC1, DESC2, P2Q = "item/p1_t1/p1_t1_r1/col_quantity", "item/p1_t1/p1_t1_r1/col_description", "item/p1_t1/p1_t1_r2/col_description", "item/p2_t1/p2_t1_r1/col_quantity"


@pytest.fixture()
def d(tmp_path):
    return F.build_docs(tmp_path)


def _first_ref(nodes):
    return F.evs(nodes["total_value"])[0]


def _tamper_total(d, fn):
    """the same change to the total_value reference in Extraction and Interpretation (consistent tamper)"""
    def mut(hdr, items, _which):
        fn(F.evs(hdr["total_value"])[0])
    return F.both(d, mut)


# ------------------------------------------------------------------------------------------------ valid references, statuses, structure
def test_valid_references_are_location_verified(d):
    res = F.evidence(d)
    assert res["status"] == "evidenced" and res["summary"]["failed_checks"] == {}
    for path in (TOTAL, INV, Q1, DESC1, P2Q, "header/tax_amount#0", "header/tax_amount#1"):
        r = F.rec(res, path)
        assert r["evidence_status"] == "location_verified", path
        assert F.failed(r) == [] and F.unavailable(r) == []
        assert r["location_precision"] == "block"
        assert all(x["reference_status"] == "location_verified" for x in r["references"])


def test_value_status_and_evidence_status_are_separate(d):
    res = F.evidence(d)
    r = F.rec(res, CUR)                                 # extraction state ambiguous, but the location is valid
    assert r["value_status"] == {"extraction_state": "ambiguous", "interpretation_status": "ambiguous"}
    assert r["evidence_status"] == "location_verified"
    assert r["candidate"]["interpreted_value"] is None  # never confirmed by the valid location
    assert "location_verified" in res["semantics"] and "NOT human approval" in res["semantics"]["location_verified"]


def test_state_driven_statuses(d):
    res = F.evidence(d)
    assert F.rec(res, "header/incoterms")["evidence_status"] == "not_required"
    assert F.rec(res, "header/freight_charge")["evidence_status"] == "not_available"
    assert F.rec(res, DESC2)["evidence_status"] == "missing_evidence"
    assert set(r["evidence_status"] for r in res["records"]) <= set(EV.STATUSES)


def test_ambiguous_cell_without_reference_keeps_identity_and_invents_nothing(d):
    r = F.rec(F.evidence(d), DESC2)
    assert r["references"] == [] and r["reference_ids"] == [] and r["location_precision"] == "none"
    assert r["target"]["table_id"] == "p1_t1" and r["target"]["row_id"] == "p1_t1_r2" and r["target"]["column_id"] == "col_description"
    assert r["page_context"]["page_number"] == 1 and "NOT evidence" in r["page_context"]["meaning"]
    assert r["value_status"]["interpretation_status"] == "ambiguous"
    assert r["candidate"]["alternatives"] == ["Gadget", "Gadget wrapped"]
    blob = json.dumps(r)
    assert '"bbox"' not in blob and '"quote"' not in blob       # no fabricated box or quote anywhere in the record


def test_document_binding_and_source_version(d):
    res = F.evidence(d)
    s = res["source_identity"]
    assert s["source_digest"]["value"] == d["reading"]["intake_content_sha256"] == F.sha(d["pdf"])
    assert s["evidence_source_version"] == "sha256:" + F.sha(d["pdf"])
    assert s["application_document_version"] is None and "business versioning" in s["application_document_version_note"]
    for r in res["records"]:
        assert r["document"]["source_digest"] == s["source_digest"]["value"] and r["document"]["document_id"] == d["reading"]["document_id"]
        assert r["document"]["application_document_version"] is None


def test_item_rows_and_cells_keep_table_identity(d):
    res = F.evidence(d)
    r = F.rec(res, Q1)
    assert r["target"]["kind"] == "item_cell" and (r["target"]["table_id"], r["target"]["row_id"], r["target"]["column_id"]) == ("p1_t1", "p1_t1_r1", "col_quantity")
    assert r["target"]["column_label"] == "Qty" and r["candidate"]["raw_value"] == "3" and r["candidate"]["interpreted_value"] == "3"
    assert any(c["check"] == "EV-16" and c["result"] == "pass" for c in r["record_checks"])


def test_provenance_is_recorded(d):
    p = F.rec(F.evidence(d), TOTAL)["provenance"]
    assert p["interpretation"]["rules_version"] == "interp-0.1.0" and p["interpretation"]["rule_id"].startswith("INT-")
    assert p["extraction"]["stage_version"] == "0.1" and p["extraction"]["config_version"] == "0.4.1" and p["extraction"]["location_methods"] == ["same_block_next_line"]
    assert p["evidence"]["rules_version"] == "ev-0.1.0" and "pymupdf" in p["reading"]["reader"]


# ------------------------------------------------------------------------------------------------ source identity: digest, version
def test_pdf_file_with_matching_digest_is_verified(d):
    res = F.evidence(d, pdf_path=d["pdf"])
    assert res["source_identity"]["source_file_check"]["status"] == "verified"
    assert F.rec(res, TOTAL)["evidence_status"] == "location_verified"
    assert any(c["check"] == "IC-3" and c["result"] == "pass" for c in res["input_consistency"])


def test_changed_pdf_bytes_fail_source_identity_for_every_reference(d, tmp_path):
    other = tmp_path / "changed.pdf"
    other.write_bytes(Path(d["pdf"]).read_bytes() + b"\n% one more byte changes the digest")
    res = F.evidence(d, pdf_path=other)
    assert res["source_identity"]["source_file_check"]["status"] == "digest_mismatch"
    assert res["source_identity"]["source_digest"]["value"] == d["reading"]["intake_content_sha256"]      # the evidence stays bound to the ORIGINAL digest
    with_refs = [r for r in res["records"] if r["references"]]
    assert with_refs and all(r["evidence_status"] == "invalid_reference" and "EV-02" in F.failed(r) for r in with_refs)
    assert any(c["check"] == "IC-3" and c["result"] == "fail" for c in res["input_consistency"])


def test_wrong_digest_in_reading_fails_against_the_file(d):
    d2 = copy.deepcopy(d)
    d2["reading"]["intake_content_sha256"] = "0" * 64
    res = F.evidence(d2, pdf_path=d["pdf"])
    assert res["source_identity"]["source_file_check"]["status"] == "digest_mismatch"
    assert all(r["evidence_status"] == "invalid_reference" for r in res["records"] if r["references"])


def test_missing_digest_gives_at_most_partial(d):
    d2 = copy.deepcopy(d)
    d2["reading"]["intake_content_sha256"] = None
    res = F.evidence(d2)
    assert res["status"] == "evidenced" and "no record can be location_verified" in res["reason"]
    assert res["source_identity"]["evidence_source_version"] is None
    assert F.rec(res, TOTAL)["evidence_status"] == "location_partially_verified" and "EV-02" in F.unavailable(F.rec(res, TOTAL))


def test_unreadable_file_is_reported_not_raised(d, tmp_path):
    res = F.evidence(d, pdf_path=tmp_path / "nofile.pdf")
    assert res["source_identity"]["source_file_check"]["status"] == "unreadable"
    assert F.rec(res, TOTAL)["evidence_status"] == "location_verified"       # nothing was shown to be wrong; the file was simply not checked


def test_wrong_version_in_reference(d):
    d2 = _tamper_total(d, lambda r: r.update(document_version="2"))
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and F.failed(r) == ["EV-03"]


def test_application_version_supplied(d):
    ok = F.evidence(d, application_document_version="v7")
    r = F.rec(ok, TOTAL)
    assert r["document"]["application_document_version"] == "v7" and r["evidence_status"] == "location_partially_verified" and "EV-03" in F.unavailable(r)   # reference names none
    d2 = _tamper_total(d, lambda x: x.update(document_version="v7"))
    assert F.rec(F.evidence(d2, application_document_version="v7"), TOTAL)["evidence_status"] == "location_verified"
    d3 = _tamper_total(d, lambda x: x.update(document_version="v6"))
    assert F.rec(F.evidence(d3, application_document_version="v7"), TOTAL)["evidence_status"] == "invalid_reference"


def test_reference_to_another_document(d):
    d2 = _tamper_total(d, lambda r: r.update(document_id="doc_000000000000"))
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and F.failed(r) == ["EV-01"]


def test_reference_without_document_id(d):
    d2 = _tamper_total(d, lambda r: r.pop("document_id"))
    assert F.failed(F.rec(F.evidence(d2), TOTAL)) == ["EV-01"]


# ------------------------------------------------------------------------------------------------ negative: page, block, box, quote
def test_missing_page(d):
    for bad in (9, 0, -1, None, "1"):
        r = F.rec(F.evidence(_tamper_total(d, lambda x, b=bad: x.update(page_number=b))), TOTAL)
        assert r["evidence_status"] == "invalid_reference" and "EV-04" in F.failed(r), bad


def test_missing_block(d):
    for bad in ([999], [-1], [], None, ["a"]):
        r = F.rec(F.evidence(_tamper_total(d, lambda x, b=bad: x.update(block_orders=b))), TOTAL)
        assert r["evidence_status"] == "invalid_reference" and "EV-06" in F.failed(r), bad


def test_block_no_disagreement(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(block_no=x["block_no"] + 40))), TOTAL)
    assert "EV-06" in F.failed(r)


def test_invalid_coordinates(d):
    cases = {"outside page": [10, 10, 9999, 20], "negative": [-80, 10, 20, 20], "flipped": [200, 200, 100, 100], "nan": [float("nan"), 1, 2, 3], "three numbers": [1, 2, 3], "text": ["a", "b", "c", "d"]}
    for name, box in cases.items():
        r = F.rec(F.evidence(_tamper_total(d, lambda x, b=box: x.update(bbox=b))), TOTAL)
        assert r["evidence_status"] == "invalid_reference", name
        assert "EV-07" in F.failed(r) or "EV-08" in F.failed(r), name


def test_box_moved_inside_the_page_is_caught(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(bbox=[x["bbox"][0] + 40, x["bbox"][1] + 40, x["bbox"][2] + 40, x["bbox"][3] + 40]))), TOTAL)
    assert F.failed(r) == ["EV-08"]                         # inside the page (EV-07 passes) but not the block's box


def test_quote_mismatch(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(quote="999.99"))), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and "EV-09" in F.failed(r)


def test_quote_found_but_different_from_the_candidate(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(quote="Total"))), TOTAL)      # quote is IN the block, but the value 720.60 is not in the quote
    assert "EV-13" in F.failed(r) and "EV-09" not in F.failed(r)


def test_found_quote_never_means_factual_verification(d):
    res = F.evidence(d)
    assert "verified" not in EV.STATUSES                                  # there is no bare "verified" status
    assert not any(s in ("verified", "confirmed", "true", "approved") for s in {r["evidence_status"] for r in res["records"]})
    assert F.rec(res, TOTAL)["evidence_status"] == "location_verified"    # the quote is found: the LOCATION is verified, nothing more
    assert "never" in RULES["evidence_statuses"]["location_verified"].lower() or "NOTHING" in RULES["evidence_statuses"]["location_verified"]


def test_quote_with_different_white_space_is_traceable(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(quote="$720.60  "))), TOTAL)
    assert F.failed(r) == [] and r["evidence_status"] == "location_verified"


def test_missing_optional_quote_or_box_is_partial_not_invalid(d):
    no_quote = F.rec(F.evidence(_tamper_total(d, lambda x: x.pop("quote"))), TOTAL)
    assert no_quote["evidence_status"] == "location_partially_verified" and "EV-09" in F.unavailable(no_quote)
    no_box = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(bbox=None))), TOTAL)
    assert no_box["evidence_status"] == "location_partially_verified" and "EV-07" in F.unavailable(no_box) and no_box["location_precision"] == "none"


def test_precision_other_than_block_is_not_accepted_as_proof(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(location_precision="word"))), TOTAL)
    assert r["evidence_status"] == "location_partially_verified" and "EV-10" in F.unavailable(r)
    r2 = F.rec(F.evidence(d), TOTAL)
    assert r2["location_precision"] == "block"


def test_malformed_reference_object(d):
    def mut(hdr, items, _w):
        hdr["total_value"]["evidence"] = ["not a dict"]
    r = F.rec(F.evidence(F.both(d, mut)), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and "EV-01" in F.failed(r)


# ------------------------------------------------------------------------------------------------ consistency between stages
def test_interpretation_that_altered_a_reference_is_invalid(d):
    d2 = copy.deepcopy(d)
    F.evs(d2["interp"]["header_fields"]["total_value"])[0]["quote"] = "$720.60 "    # harmless-looking change, but the reference was not preserved
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and F.failed(r) == ["EV-15"]


def test_interpretation_that_added_a_reference_is_invalid(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["header_fields"]["total_value"]["evidence"].append(copy.deepcopy(d2["interp"]["header_fields"]["total_value"]["evidence"][0]))
    assert "EV-15" in F.failed(F.rec(F.evidence(d2), TOTAL))


def test_interpretation_that_invented_a_reference_for_an_ambiguous_cell_is_invalid(d):
    d2 = copy.deepcopy(d)
    cell = d2["interp"]["items"][0]["rows"][1]["cells"][0]
    cell["evidence"] = copy.deepcopy(F.ref(d["reading"], 1, "Gadget", "Gadget wrapped"))
    r = F.rec(F.evidence(d2), DESC2)
    assert r["evidence_status"] == "invalid_reference" and "EV-15" in F.failed(r)


def test_interpretation_that_changed_the_raw_value_is_invalid(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["header_fields"]["total_value"]["raw_value"] = "999.99"
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and "EV-14" in F.failed(r)


def test_interpretation_that_changed_the_extraction_state_is_invalid(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["header_fields"]["currency"]["extraction_state"] = "extracted"
    assert "EV-14" in F.failed(F.rec(F.evidence(d2), CUR))


def test_field_missing_from_extraction(d):
    d2 = copy.deepcopy(d)
    del d2["ext"]["header_fields"]["total_value"]
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "invalid_reference" and {"EV-14", "EV-15"} <= set(F.failed(r))


def test_record_level_failure_marks_even_a_not_required_record(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["header_fields"]["incoterms"]["raw_value"] = "FOB"
    assert F.rec(F.evidence(d2), "header/incoterms")["evidence_status"] == "invalid_reference"


def test_inputs_are_never_modified(d):
    snap = copy.deepcopy((d["interp"], d["reading"], d["ext"]))
    EV.build_evidence(d["interp"], d["reading"], d["ext"])
    assert (d["interp"], d["reading"], d["ext"]) == snap


def test_candidate_values_are_copied_unchanged(d):
    res = F.evidence(d)
    for r in res["records"]:
        if r["target"]["kind"] == "header_field":
            node = d["interp"]["header_fields"][r["target"]["field_id"]]
            assert r["candidate"]["raw_value"] == node["raw_value"] and r["candidate"]["interpreted_value"] == node.get("interpreted_value")
            assert r["value_status"]["interpretation_status"] == node["interpretation_status"]


# ------------------------------------------------------------------------------------------------ table identity, multi-page
def test_multi_page_document(d):
    res = F.evidence(d)
    r = F.rec(res, P2Q)
    assert r["evidence_status"] == "location_verified" and r["references"][0]["as_given"]["page_number"] == 2
    assert res["index"][r["evidence_id"]]["pages"] == [2]
    assert {x["page_number"] for x in d["reading"]["pages"]} == {1, 2}


def test_cell_reference_on_the_wrong_page_is_invalid(d):
    def mut(hdr, items, _w):
        items[1]["rows"][0]["cells"][0]["evidence"] = F.ref(d["reading"], 1, "Widget", "3")      # a real block, but on page 1 while the row is on page 2
    r = F.rec(F.evidence(F.both(d, mut)), P2Q)
    assert r["evidence_status"] == "invalid_reference" and "EV-16" in F.failed(r)      # (EV-13 also fails: that block does not hold the value 9)


def test_row_not_in_extraction(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["items"][0]["rows"][0]["row_id"] = "p1_t1_r99"
    r = F.rec(F.evidence(d2), "item/p1_t1/p1_t1_r99/col_quantity")
    assert r["evidence_status"] == "invalid_reference" and "EV-16" in F.failed(r)


def test_row_table_or_page_changed_by_interpretation(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["items"][1]["rows"][0]["page_number"] = 1
    assert "EV-16" in F.failed(F.rec(F.evidence(d2), P2Q))
    d3 = copy.deepcopy(d)
    d3["interp"]["items"][0]["rows"][0]["table_id"] = "p1_t9"
    assert "EV-16" in F.failed(F.rec(F.evidence(d3), "item/p1_t9/p1_t1_r1/col_quantity"))


def test_column_not_in_extraction_row(d):
    d2 = copy.deepcopy(d)
    d2["interp"]["items"][0]["rows"][0]["cells"][0]["field_id"] = "col_invented"
    assert "EV-16" in F.failed(F.rec(F.evidence(d2), "item/p1_t1/p1_t1_r1/col_invented"))


# ------------------------------------------------------------------------------------------------ scanned / rotated / multi-block
def test_scanned_page_is_at_most_partial(d):
    d2 = copy.deepcopy(d)
    d2["reading"]["pages"][0]["status"] = "likely_scanned"
    r = F.rec(F.evidence(d2), TOTAL)
    assert r["evidence_status"] == "location_partially_verified" and "EV-05" in F.unavailable(r) and F.failed(r) == []


def test_ocr_text_source_is_at_most_partial(d):
    r = F.rec(F.evidence(_tamper_total(d, lambda x: x.update(text_source="ocr"))), TOTAL)
    assert r["evidence_status"] == "location_partially_verified" and "OI-14" in [c["detail"] for c in r["references"][0]["checks"] if c["check"] == "EV-05"][0]


def test_rotated_page_limitation_is_reported(tmp_path):
    d = F.build_docs(tmp_path, rotate_page2=True)
    assert d["reading"]["pages"][1]["rotation"] == 90
    res = F.evidence(d)
    r = F.rec(res, P2Q)
    assert r["evidence_status"] == "location_partially_verified" and "EV-11" in F.unavailable(r)
    assert "OI-25" in [c["detail"] for c in r["references"][0]["checks"] if c["check"] == "EV-11"][0]
    assert F.rec(res, TOTAL)["evidence_status"] == "location_verified"       # page 1 is not rotated


def test_multi_block_reference_is_partial_and_checked_against_the_union(d):
    rd = d["reading"]
    b1, b2 = F.block_of(rd, 1, "Total"), F.block_of(rd, 1, "Tax 10")
    union = [min(b1["bbox"][0], b2["bbox"][0]), min(b1["bbox"][1], b2["bbox"][1]), max(b1["bbox"][2], b2["bbox"][2]), max(b1["bbox"][3], b2["bbox"][3])]

    def multi(x):
        x.update(block_orders=[b1["order"], b2["order"]], block_no=None, bbox=union)
    r = F.rec(F.evidence(_tamper_total(d, multi)), TOTAL)
    assert F.failed(r) == [] and r["evidence_status"] == "location_partially_verified" and F.unavailable(r) == ["EV-12"]
    r2 = F.rec(F.evidence(_tamper_total(d, lambda x: (multi(x), x.update(bbox=b1["bbox"])))), TOTAL)      # box of the first block only: not the union
    assert "EV-08" in F.failed(r2) and r2["evidence_status"] == "invalid_reference"


# ------------------------------------------------------------------------------------------------ identity: determinism, duplicates, conflicts
def test_ids_are_deterministic(d):
    a, b = F.evidence(d), F.evidence(d)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert all(i.startswith("ev_") and len(i) == 19 for i in a["index"]) and all(x.startswith("ref_") for r in a["records"] for x in r["reference_ids"])
    assert "processed_at" not in json.dumps(a) and len(a["index"]) == len(a["records"])


def test_a_different_source_digest_gives_entirely_different_ids(d):
    d3 = copy.deepcopy(d)
    d3["reading"]["intake_content_sha256"] = "ab" * 32
    changed = F.evidence(d3)
    assert len(changed["index"]) == len(F.evidence(d)["index"]) and not set(changed["index"]) & set(F.evidence(d)["index"])
    assert not {x for r in changed["records"] for x in r["reference_ids"]} & {x for r in F.evidence(d)["records"] for x in r["reference_ids"]}


def test_different_fields_in_the_same_block_have_different_ids(d):
    res = F.evidence(d)
    assert F.rec(res, TOTAL)["evidence_id"] != F.rec(res, CUR)["evidence_id"]
    assert F.rec(res, TOTAL)["reference_ids"] == F.rec(res, CUR)["reference_ids"]      # same cited location -> same reference id, different candidate -> different evidence id
    assert len({r["evidence_id"] for r in res["records"]}) == len(res["records"])


def test_duplicate_references_are_preserved_and_share_one_reference_id(d):
    r = F.rec(F.evidence(d), INV)
    assert len(r["references"]) == 2 and len(r["reference_ids"]) == 1
    assert r["references"][0]["reference_id"] == r["references"][1]["reference_id"] and r["references"][0]["as_given"] == r["references"][1]["as_given"]


def test_conflicting_candidates_stay_independent(d):
    res = F.evidence(d)
    a, b = F.rec(res, "header/tax_amount#0"), F.rec(res, "header/tax_amount#1")
    assert a["evidence_id"] != b["evidence_id"] and a["candidate"]["raw_value"] == "10.00" and b["candidate"]["raw_value"] == "12.00"
    assert a["references"][0]["as_given"]["block_orders"] != b["references"][0]["as_given"]["block_orders"]
    assert not any(r["target"]["path"] == "header/tax_amount" for r in res["records"])      # no 'selected' candidate is created


def test_id_does_not_depend_on_statuses_or_values(d):
    base = F.rec(F.evidence(d), TOTAL)["evidence_id"]
    d2 = copy.deepcopy(d)
    d2["interp"]["header_fields"]["total_value"]["interpreted_value"] = "1"
    assert F.rec(F.evidence(d2), TOTAL)["evidence_id"] == base       # the id names the reference, it is not a hash of an opinion about the value


# ------------------------------------------------------------------------------------------------ refusal, rejected inputs, wrong stage
def test_unresolved_type_gives_no_records(d):
    d2 = copy.deepcopy(d)
    d2["interp"].update(status="not_interpreted", reason="extraction status 'type_unresolved': nothing claimed", header_fields={}, items=[])
    res = F.evidence(d2)
    assert res["status"] == "not_evidenced" and res["records"] == [] and res["index"] == {} and "no evidence to validate" in res["reason"]


def test_inputs_of_different_documents_are_rejected(d):
    d2 = copy.deepcopy(d)
    d2["ext"]["document_id"] = "doc_ffffffffffff"
    res = F.evidence(d2)
    assert res["status"] == "rejected_inputs" and res["records"] == [] and any(c["check"] == "IC-1" and c["result"] == "fail" for c in res["input_consistency"])


def test_reading_not_available(d):
    d2 = copy.deepcopy(d)
    d2["reading"].update(status="not_read", pages=[])
    assert F.evidence(d2)["status"] == "not_evidenced"


def test_wrong_stage_inputs_raise(d):
    with pytest.raises(ValueError, match="interpretation"):
        EV.build_evidence(d["ext"], d["reading"], d["ext"])
    with pytest.raises(ValueError, match="reading"):
        EV.build_evidence(d["interp"], d["interp"], d["ext"])
    with pytest.raises(ValueError, match="extraction"):
        EV.build_evidence(d["interp"], d["reading"], d["interp"])
    with pytest.raises(ValueError):
        EV.build_evidence(None, d["reading"], d["ext"])


# ------------------------------------------------------------------------------------------------ comparison-ready lookup
def test_index_resolves_an_id_to_document_version_field_and_location(d):
    res = F.evidence(d)
    r = F.rec(res, TOTAL)
    got = EV.resolve(res, r["evidence_id"], expected_source_digest=F.sha(d["pdf"]), expected_document_id=d["reading"]["document_id"])
    assert got["status"] == "resolved" and got["record"] is r
    idx = got["index"]
    assert (idx["document_id"], idx["source_digest"], idx["target_path"], idx["pages"], idx["evidence_status"]) == (d["reading"]["document_id"], F.sha(d["pdf"]), TOTAL, [1], "location_verified")
    assert got["record"]["references"][0]["as_given"]["bbox"] and got["record"]["target"]["field_id"] == "total_value"


def test_resolve_never_switches_to_another_version(d):
    res = F.evidence(d)
    eid = F.rec(res, TOTAL)["evidence_id"]
    newer = EV.resolve(res, eid, expected_source_digest="f" * 64)
    assert newer["status"] == "version_mismatch" and "record" not in newer and newer["found"] == F.sha(d["pdf"])
    assert EV.resolve(res, eid, expected_document_id="doc_other")["status"] == "document_mismatch"
    assert EV.resolve(res, "ev_0000000000000000")["status"] == "not_found"


def test_two_sides_can_be_referenced_independently(d, tmp_path):
    (tmp_path / "other").mkdir()
    other = F.build_docs(tmp_path / "other")
    a, b = F.evidence(d), F.evidence(other)
    ida, idb = F.rec(a, TOTAL)["evidence_id"], F.rec(b, TOTAL)["evidence_id"]
    assert EV.resolve(a, ida)["status"] == "resolved" and EV.resolve(b, idb)["status"] == "resolved"
    assert F.rec(a, TOTAL)["candidate"] is not F.rec(b, TOTAL)["candidate"]          # separate objects: candidates, evidence and (future) findings stay apart
    for key in ("finding", "findings", "match", "human_reviewed_value", "approved"):
        assert key not in json.dumps({"records": a["records"], "index": a["index"]})


def test_stage_does_not_claim_comparison_or_approval(d):
    res = F.evidence(d)
    blob = json.dumps({"records": res["records"], "index": res["index"]}).lower()      # the records and the index; the semantics block names what is NOT implemented
    for word in ("discrepancy", "mismatch_found", "matched", "approved_by", "compliant"):
        assert word not in blob
    assert "matching or comparison of documents" in res["semantics"]["not_implemented"] and "automatic approval" in res["semantics"]["not_implemented"]


def test_rules_file_is_consistent_with_the_code():
    assert tuple(RULES["evidence_statuses"]) == EV.STATUSES and RULES["rules_version"] == "ev-0.1.0"
    assert set(RULES["checks"]) == {f"EV-{i:02d}" for i in range(1, 17)}
    assert RULES["supported_location_precision"] == ["block"]

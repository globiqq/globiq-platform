"""Row/item alignment, missing and ambiguous values at engine level, and evidence preservation (requirements 5, 7, 8) on real Stage 07 golden files.

Run (from the folder that contains ragab_nlp/):  python -m pytest ragab_nlp/tests/comparison -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import json
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comparison_support as S  # noqa: E402

from comparison.models import vocabulary as V  # noqa: E402

M, X, MV, AM, NC, RR = V.MATCH, V.MISMATCH, V.MISSING_VALUE, V.AMBIGUOUS, V.NOT_COMPARABLE, V.REQUIRES_REVIEW


def test_clean_pair_matches_item_by_item():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    o = S.outcomes(r)
    assert r["overall_assessment"]["result_category"] == V.C_MATCHED
    assert o["GP-01"] == M and o["GP-12:TI-M101"] == M and o["GP-13:TI-M101"] == M and o["GP-12:TI-M102"] == M and o["GP-13:TI-M102"] == M
    assert o["GP-03"] == MV  # the GRN has no buyer field in Output: reported, not hidden
    assert "UNITS_NOT_STATED" in r["overall_assessment"]["qualifiers"] and "RELATIONSHIP_ASSUMED_BY_FIXTURE" in r["overall_assessment"]["qualifiers"]


# ------------------------------------------------------------------------------------------------------------- 5. row alignment
def test_row_order_does_not_change_the_result():
    g, p = S.clone("grn_base"), S.clone("po_base")
    base = S.outcomes(S.compare(g, p))
    p["item_tables"][0]["rows"].reverse()
    S.refresh(p)
    assert S.outcomes(S.compare(g, p)) == base


def test_rows_are_joined_on_the_item_code_only_never_on_the_description():
    g = S.clone("grn_base")
    S.set_value(S.cell(g, "TI-M102", "item_code"), "TI-M777")  # same description as the PO's TI-M102, different code
    S.refresh(g)
    o = S.outcomes(S.compare(g, S.golden("po_base")))
    assert o["GP-10:TI-M777"] == RR and o["GP-10:TI-M102"] == RR
    assert not any(k.startswith("GP-12:TI-M777") for k in o)


def test_duplicate_item_codes_are_ambiguous_and_never_summed():
    g = S.clone("grn_base")
    S.set_value(S.cell(g, "TI-M102", "item_code"), "TI-M101")
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    f = S.finding(r, "GP-10:TI-M101")
    assert f["outcome"] == AM and f["reason_codes"] == ["ITEM_CODE_DUPLICATED"]
    assert not any(x["finding_id"].startswith(("GP-12:TI-M101", "GP-13:TI-M101")) for x in r["findings"])
    assert r["overall_assessment"]["result_category"] != V.C_MATCHED


def test_a_row_without_an_item_code_is_ambiguous():
    g = S.clone("grn_base")
    c = S.cell(g, "TI-M102", "item_code")
    c["raw_value"], c["extraction_state"] = None, "not_present"
    c["interpreted"].update({"status": "not_present", "value": None})
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    assert any(f["reason_codes"] == ["ITEM_KEY_MISSING"] and f["outcome"] == AM for f in r["findings"])
    assert S.outcomes(r)["GP-10:TI-M102"] in (RR, AM)  # the PO item is NOT called matched


def test_an_unaligned_row_is_never_joined_and_the_counterpart_is_ambiguous_not_missing():
    g, p = S.golden("grn_base"), S.clone("po_base")
    row = S.rows(p)[1]
    row["alignment"], row["cells"] = "unaligned", []
    S.refresh(p)
    r = S.compare(g, p)
    f = S.finding(r, "GP-10:rows:B")
    assert f["outcome"] == RR and f["reason_codes"] == ["ROW_UNTRUSTED"]
    assert S.finding(r, "GP-10:TI-M102")["outcome"] == AM  # the GRN item may sit in the unaligned PO row
    assert r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT
    assert r["processing_quality"]["B"]["untrusted_table_rows"][0]["row_id"] == row["row_id"]


def test_real_pipeline_row_with_an_empty_cell_blocks_matched():
    r = S.compare(S.golden("grn_missing_cell"), S.golden("po_base"))
    assert r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT
    assert "UNTRUSTED_TABLE_ROWS" in r["processing_quality"]["A"]["flags"]
    assert not any(f["outcome"] == X for f in r["findings"])  # nothing is asserted as a mismatch on an untrusted row
    r2 = S.compare(S.golden("inv_base"), S.golden("so_missing_cell"))
    assert r2["overall_assessment"]["result_category"] == V.C_INSUFFICIENT and not any(f["outcome"] == X for f in r2["findings"])


def test_items_missing_on_one_side_are_reported_by_pair_semantics():
    cn = S.golden("cn_full")
    inv = S.clone("inv_base")
    S.rows(inv)  # the invoice has both items; drop one from the CREDIT note: an invoice item need not be credited (no finding)
    cn2 = S.clone("cn_full")
    cn2["item_tables"][0]["rows"] = cn2["item_tables"][0]["rows"][:1]
    S.refresh(cn2)
    r = S.compare(cn2, inv)
    assert not any(f["finding_id"].startswith("CI-10") for f in r["findings"])
    assert S.outcomes(r)["CI-12:BK-R201"] == M
    # the reverse: a credited item that is not on the invoice IS reported
    inv2 = S.clone("inv_base")
    inv2["item_tables"][0]["rows"] = inv2["item_tables"][0]["rows"][:1]
    S.refresh(inv2)
    r = S.compare(cn, inv2)
    assert S.outcomes(r)["CI-10:HL-K330"] == RR


# ------------------------------------------------------------------------------------------------------------- 7. missing and ambiguous values
def test_an_absent_link_reference_leaves_the_pair_unmatched():
    g = S.clone("grn_base")
    c = S.header(g, "po_number")
    c["raw_value"], c["extraction_state"] = None, "not_present"
    c["interpreted"].update({"status": "not_present", "value": None})
    c["evidence"]["evidence_status"] = "not_required"
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    assert S.outcomes(r)["GP-01"] == MV and r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT
    assert any("required check" in b for b in r["overall_assessment"]["blocking_reasons"])


def test_an_ambiguous_quantity_is_ambiguous_not_a_match_or_zero():
    g = S.clone("grn_base")
    c = S.cell(g, "TI-M101", "quantity_received")
    c["extraction_state"] = "ambiguous"
    c["raw_value"] = None
    c["interpreted"].update({"status": "not_processed", "value": None})
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    assert S.outcomes(r)["GP-13:TI-M101"] == AM and r["overall_assessment"]["result_category"] != V.C_MATCHED


def test_partial_receipt_is_for_a_human_and_never_a_match():
    r = S.compare(S.golden("grn_partial"), S.golden("po_base"))
    f = S.finding(r, "GP-13:TI-M101")
    assert f["outcome"] == RR and f["reason_codes"] == ["RECEIVED_LESS_THAN_ORDERED"] and f["normalized"] == {"A": "468", "B": "550"}
    assert S.finding(r, "GP-12:TI-M101")["outcome"] == M  # the ordered figure printed on the GRN still equals the PO
    assert r["overall_assessment"]["result_category"] == V.C_POTENTIAL_MISMATCH and r["overall_assessment"]["human_review_needed"]


def test_different_units_on_a_real_pair():
    inv, ps = S.clone("inv_base"), S.clone("ps_base")
    for d, unit in ((inv, "EA"), (ps, "BOX")):
        for t in d["item_tables"]:
            for rw in t["rows"]:
                for c in rw["cells"]:
                    if c["target"]["field_id"] in ("quantity", "quantity_shipped"):
                        c["interpreted"]["unit"] = unit
    S.refresh(inv)
    S.refresh(ps)
    r = S.compare(inv, ps)
    assert S.finding(r, "IP-12:BK-R201")["outcome"] == NC and r["overall_assessment"]["result_category"] == V.C_NOT_COMPARABLE


def test_a_missing_value_in_a_supporting_check_does_not_hide_a_material_match_but_stays_visible():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    issue = next(u for u in r["unresolved_issues"] if u["rule_id"] == "GP-03")
    assert issue["severity"] == "info"


# ------------------------------------------------------------------------------------------------------------- 8. evidence preservation
PAIRS = [("grn_base", "po_base"), ("grn_partial", "po_base"), ("inv_base", "ps_base"), ("inv_base", "so_base"), ("ps_base", "so_base"), ("cn_full", "inv_base"), ("ps_partial", "so_base")]


def _index(doc):
    return {c["evidence_id"]: c for c in S.O._all_candidates(doc["header_fields"], doc["item_tables"])}


@pytest.mark.parametrize("a,b", PAIRS)
def test_every_compared_value_carries_the_evidence_of_its_source_value(a, b):
    da, db = S.golden(a), S.golden(b)
    r = S.compare(da, db)
    idx = {"A": {}, "B": {}}
    for tag, view in (("first", da), ("second", db)):
        idx[tag] = _index(view)
    by_digest = {da["source_identity"]["source_digest"]["value"]: _index(da), db["source_identity"]["source_digest"]["value"]: _index(db)}
    assert r["findings"]
    for f in r["findings"]:
        for tag in ("A", "B"):
            s = f["sides"][tag]
            assert s["document_id"] and s["source_digest"] and s["document_type"]
            if s["present"]:
                src = by_digest[s["source_digest"]][s["evidence_id"]]  # the evidence id exists in THAT document: nothing invented
                assert s["raw_value"] == src["raw_value"]
                assert s["extraction_state"] == src["extraction_state"] and s["interpretation_status"] == src["interpreted"]["status"]
                assert s["evidence_status"] == src["evidence"]["evidence_status"]
                ref = src["evidence"]["references"][0]["as_given"]
                assert s["location"]["page_number"] == ref["page_number"] and s["location"]["quote"] == ref["quote"] and s["location"]["block_orders"] == ref["block_orders"]
                assert s["path"] == src["target"]["path"]
            else:
                assert s["evidence_id"] is None and s["location"] is None and s["raw_value"] is None


def test_no_location_is_reconstructed_when_stage_06_did_not_verify_it():
    g = S.clone("grn_base")
    c = S.header(g, "po_number")
    c["evidence"]["evidence_status"] = "missing_evidence"
    S.refresh(g)
    r = S.compare(g, S.golden("po_base"))
    side = S.finding(r, "GP-01")["sides"]["A"]
    assert side["evidence_status"] == "missing_evidence" and side["location"] is None and side["trust"] == "limited"
    assert side["evidence_id"] == c["evidence_id"]  # the id is Stage 06's own; only the location is withheld
    assert S.finding(r, "GP-01")["outcome"] == M  # equal values stay equal ...
    assert r["overall_assessment"]["result_category"] == V.C_INSUFFICIENT  # ... but a material match on unverified evidence cannot be called matched
    assert "COMPARED_VALUES_WITH_LIMITED_TRUST" in r["processing_quality"]["A"]["flags"]


def test_raw_and_normalised_values_are_both_kept():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    f = S.finding(r, "GP-04")
    assert f["sides"]["A"]["raw_value"] == "18 Dec 2024" and f["sides"]["A"]["normalized_value"] == "2024-12-18" and f["sides"]["B"]["raw_value"] == "2024-12-18"
    f = S.finding(r, "GP-02")
    assert f["sides"]["A"]["raw_value"] == "Northgate Cycle Supply Ltd" and f["sides"]["A"]["normalized_value"] == "northgate cycle supply ltd"


def test_the_result_links_the_stage_06_artifacts_of_both_documents():
    r = S.compare(S.golden("grn_base"), S.golden("po_base"))
    for key in ("first", "second"):
        assert r["inputs"][key]["source_digest"] and r["inputs"][key]["output_id"]
        assert isinstance(r["inputs"][key]["artifacts"], list)


def test_inputs_are_not_modified_by_a_comparison():
    g, p = S.golden("grn_base"), S.golden("po_base")
    before = json.dumps([g, p], sort_keys=True)
    S.compare(g, p)
    assert json.dumps([g, p], sort_keys=True) == before

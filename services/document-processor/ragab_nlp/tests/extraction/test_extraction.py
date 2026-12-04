"""Stage 04 Extraction 0.1 tests on SYNTHETIC documents (tests/fixtures/synthetic_docs.py; every value is invented).

They pin behaviour (field identity, item rows, failure handling, evidence), not performance on documents:
evaluation/extraction_eval.py measures that, on dataset documents, against generator labels.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/extraction -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "extraction"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import candidate_matcher  # noqa: E402
import extraction_stage as E  # noqa: E402
import pipeline as U  # noqa: E402  (understanding/pipeline.py)
import synthetic_docs as S  # noqa: E402


@pytest.fixture(scope="module")
def cfg():
    return U.load_config(type_method="rules_baseline"), E.load_rules()


def run(doc, cfg, declared=None):
    config, loaded = cfg
    return E.extract(doc, U.understand(doc, config, declared), loaded)


def field(res, fid):
    return res["header_fields"][fid]


def rows(res):
    return [r for chain in res["items"] for r in chain["rows"] if r["kind"] == "row"]


def cell(row, column):
    return next(c for c in row["cells"] if c["column"] == column)


def simple_invoice(*extra_blocks, title="INVOICE"):
    p = S.Page(1)
    p.add(470, 30, 556, 41, "Testing Goods Ltd").add(455, 59, 556, 100, "1 Test Road", "10001 Town", "billing@test.example")
    p.add(81, 73, 208, 101, title)
    for b in extra_blocks:
        p.add(*b)
    return S.reading(p)


# --- field identity -----------------------------------------------------------------------------------------------
def test_invoice_number_and_order_number_stay_apart(cfg):
    res = run(S.invoice_modern(), cfg)
    assert field(res, "invoice_number")["raw_value"] == "NW-INV-0042"
    assert field(res, "sales_order_number")["raw_value"] == "SO77881"
    assert field(res, "invoice_number")["raw_value"] != field(res, "sales_order_number")["raw_value"]


def test_po_number_and_sales_order_number_stay_apart(cfg):
    res = run(S.packing_slip_two_pages(), cfg)
    assert field(res, "po_number")["raw_value"] == "PO-RX-4410"
    assert field(res, "sales_order_number")["raw_value"] == "SO90901"


def test_on_a_purchase_order_its_own_number_is_the_po_number(cfg):
    assert field(run(S.po_sidebar_fr(), cfg), "po_number")["raw_value"] == "LB-PO-0310"


def test_total_subtotal_freight_and_tax_are_different_fields(cfg):
    res = run(S.invoice_modern(), cfg)
    assert field(res, "total_value")["raw_value"] == "$177.24"
    assert field(res, "subtotal")["raw_value"] == "$153.00"
    assert field(res, "freight_charge")["raw_value"] == "$12.00"
    assert field(res, "tax_amount")["raw_value"] == "$12.24" and field(res, "tax_rate")["raw_value"] == "8%"


def test_a_unit_price_is_never_the_document_total(cfg):
    res = run(S.invoice_modern(), cfg)
    prices = {cell(r, "col_unit_price")["raw_value"] for r in rows(res)}
    assert field(res, "total_value")["raw_value"] not in prices
    assert all(cell(r, "col_unit_price")["field_id"] == "unit_price" for r in rows(res))


def test_total_ht_is_not_the_total_value_but_total_ttc_is(cfg):
    res = run(S.po_sidebar_fr(), cfg)
    assert field(res, "total_before_tax")["raw_value"] == "650,00 €"
    assert field(res, "total_value")["raw_value"] == "804,00 €" == field(res, "total_after_tax")["raw_value"]


def test_declared_value_and_freight_are_never_the_total_on_a_shipping_order(cfg):
    res = run(S.shipping_order_with_details(), cfg)
    assert field(res, "declared_value")["raw_value"] == "$455.00" and field(res, "freight_charge")["raw_value"] == "$22.50"
    assert "total_value" not in res["header_fields"]                     # not covered on shipping orders: no claim at all


def test_consignee_is_not_the_buyer_and_shipper_not_the_supplier(cfg):
    res = run(S.shipping_order_with_details(), cfg)
    assert field(res, "consignee")["raw_value"] == "Ana Lopez"
    assert "buyer_name" not in res["header_fields"] and "supplier_name" not in res["header_fields"]


def test_supplier_is_not_the_manufacturer(cfg):
    doc = S.invoice_modern(extra_party=("MANUFACTURER", ["Forge Works GmbH", "1 Werkstrasse"]))
    assert field(run(doc, cfg), "supplier_name")["raw_value"] == "Northwind Cycles Ltd"


def test_net_gross_and_total_weight_are_three_fields(cfg):
    doc = simple_invoice((345, 400, 550, 410, "Net weight", "12.0 kg"), (345, 420, 550, 430, "Gross weight", "13.5 kg"),
                         (345, 440, 550, 450, "Total weight", "13.5 kg"), title="PACKING SLIP")
    res = run(doc, cfg)
    assert field(res, "net_weight")["raw_value"] == "12.0 kg"
    assert field(res, "gross_weight")["raw_value"] == "13.5 kg"
    assert field(res, "total_weight")["raw_value"] == "13.5 kg"


def test_weights_are_not_present_when_not_printed_and_never_filled_from_total_weight(cfg):
    res = run(S.shipping_order_with_details(), cfg)
    assert field(res, "total_weight")["raw_value"] == "9.10 kg"
    assert field(res, "net_weight")["state"] == "not_present" and field(res, "net_weight")["raw_value"] is None
    assert field(res, "gross_weight")["state"] == "not_present"


def test_a_missing_value_is_not_zero_and_a_printed_zero_stays_zero(cfg):
    res = run(S.credit_note_original_invoice(), cfg)
    assert field(res, "freight_charge")["state"] == "not_present" and field(res, "freight_charge")["raw_value"] is None
    grn = run(S.grn_modern(), cfg)
    second = rows(grn)[1]
    assert cell(rows(grn)[0], "col_rejected")["raw_value"] == "0" and cell(rows(grn)[0], "col_rejected")["state"] == "extracted"
    assert cell(second, "col_rejected")["raw_value"] == "1"


def test_a_printed_dash_is_an_empty_cell_not_a_zero(cfg):
    disc = cell(rows(run(S.invoice_modern(), cfg))[0], "col_discount")
    assert disc["raw_value"] == "–" and disc["state"] == "not_present"


def test_original_invoice_reference_is_not_the_credit_notes_own_number(cfg):
    res = run(S.credit_note_original_invoice(), cfg)
    assert field(res, "credit_note_reference")["raw_value"] == "CS-CN-0055"
    assert field(res, "original_invoice_reference")["raw_value"] == "CS-INV-0900"
    assert len(field(res, "original_invoice_reference")["evidence"]) == 2        # printed twice, same value: two evidence entries
    assert "invoice_number" not in res["header_fields"]


def test_raw_values_are_never_normalized(cfg):
    res = run(S.po_sidebar_fr(), cfg)
    assert field(res, "dates_by_role.date")["raw_value"] == "14/02/2025"         # not converted to ISO
    assert field(res, "total_value")["raw_value"] == "804,00 €"                  # separators and symbol kept


def test_a_bare_currency_symbol_is_ambiguous_and_kept_as_printed(cfg):
    cur = field(run(S.invoice_modern(), cfg), "currency")
    assert cur["state"] == "ambiguous" and cur["raw_value"] == "$" and "symbol" in cur["ambiguity_reason"]


def test_an_explicit_currency_code_is_extracted_as_written(cfg):
    doc = simple_invoice((345, 400, 550, 410, "Total", "1,250.00 USD"))
    cur = field(run(doc, cfg), "currency")
    assert cur["state"] == "extracted" and cur["raw_value"] == "USD"


def test_different_currency_marks_are_ambiguous(cfg):
    doc = simple_invoice((345, 400, 550, 410, "Subtotal", "€100.00"), (345, 420, 550, 430, "Total", "$110.00"))
    assert field(run(doc, cfg), "currency")["state"] == "ambiguous"


def test_incoterms_only_under_its_heading(cfg):
    labelled = simple_invoice((40, 400, 120, 410, "Incoterms", "FOB Shanghai"))
    inc = field(run(labelled, cfg), "incoterms")
    assert inc["state"] == "extracted" and inc["raw_value"] == "FOB Shanghai"
    loose = simple_invoice((40, 400, 300, 410, "Goods shipped FOB as agreed"))
    inc = field(run(loose, cfg), "incoterms")
    assert inc["state"] == "ambiguous" and inc.get("raw_value") == "Goods shipped FOB as agreed"
    none = field(run(simple_invoice((40, 400, 300, 410, "Freight terms", "Collect")), cfg), "incoterms")
    assert none["state"] == "not_present"                                        # 'Collect' is not an Incoterm


def test_two_tax_lines_are_both_kept_not_reported_as_a_conflict(cfg):
    doc = simple_invoice((345, 400, 550, 410, "Tax 4%", "$4.00"), (345, 420, 550, 430, "Tax 8.2%", "$8.20"))
    tax = field(run(doc, cfg), "tax_amount")
    assert tax["state"] == "extracted" and [i["raw_value"] for i in tax["instances"]] == ["$4.00", "$8.20"]


def test_conflicting_values_for_one_field_are_ambiguous(cfg):
    doc = simple_invoice((300, 150, 400, 160, "Number", "INV-1"), (300, 170, 400, 180, "Date", "1 Jan 2025"),
                         (300, 190, 400, 200, "Number", "INV-2"))
    f = field(run(doc, cfg), "invoice_number")
    assert f["state"] == "ambiguous" and f["alternatives"] == ["INV-1", "INV-2"] and f["raw_value"] is None


def test_a_heading_without_value_does_not_take_its_neighbours_value(cfg):
    doc = simple_invoice((300, 150, 400, 160, "Number"), (300, 200, 400, 210, "Something else"))
    f = field(run(doc, cfg), "invoice_number")
    assert f["state"] == "not_present" and f["raw_value"] is None and "FS7" in f["basis"]


def test_missing_label_gives_not_present_with_its_basis(cfg):
    f = field(run(S.invoice_modern(), cfg), "incoterms")
    assert f["state"] == "not_present" and "configured" in f["basis"]


# --- item rows ----------------------------------------------------------------------------------------------------
def test_each_row_keeps_its_own_quantity_price_and_amount(cfg):
    rs = rows(run(S.invoice_modern(), cfg))
    assert [(cell(r, "col_description")["raw_value"], cell(r, "col_quantity")["raw_value"], cell(r, "col_amount")["raw_value"])
            for r in rs] == [("Trail Helmet, Red", "2", "$90.00"), ("Bottle Cage", "10", "$45.00"), ("Chain Lube 100 ml", "3", "$18.00")]
    assert all(r["alignment"] == "resolved" for r in rs)


def test_detail_lines_are_additional_description_of_their_row_not_new_items(cfg):
    rs = rows(run(S.shipping_order_with_details(), cfg))
    assert len(rs) == 2
    assert rs[0]["details"][0]["field_id"] == "item_additional_description"
    assert rs[0]["details"][0]["raw_value"].startswith("Steel touring frame")


def test_an_empty_cell_is_never_filled_by_shifting_its_neighbour(cfg):
    doc = S.shipping_order_with_details()
    doc["pages"][0]["blocks"][[b["text"] for b in doc["pages"][0]["blocks"]].index("1\n8.40\n$420.00\n")]["bbox"][0] = 401.0
    second = rows(run(doc, cfg))[1]                      # the first row no longer teaches where Qty starts
    assert cell(second, "col_declared_value")["raw_value"] == "$35.00"
    assert cell(second, "col_quantity")["state"] == "ambiguous" and cell(second, "col_weight")["state"] == "ambiguous"
    assert set(cell(second, "col_quantity")["alternatives"]) == {"1", None}


def test_column_starts_learned_from_resolved_rows_settle_the_empty_cell(cfg):
    second = rows(run(S.shipping_order_with_details(), cfg))[1]
    assert cell(second, "col_quantity")["raw_value"] == "1" and cell(second, "col_weight")["state"] == "not_present"
    assert "column_starts_learned" in second["alignment_basis"]


def test_missing_uom_column_gives_not_present_uom_per_row(cfg):
    r = rows(run(S.invoice_modern(), cfg))[0]
    assert r["covered_fields"]["uom"]["state"] == "not_present" and "no column" in r["covered_fields"]["uom"]["basis"]


def test_empty_unit_cell_and_present_unit_cell(cfg):
    rs = rows(run(S.packing_slip_two_pages(), cfg))
    assert cell(rs[0], "col_unit")["raw_value"] == "EA" and cell(rs[0], "col_unit")["field_id"] == "uom"
    assert cell(rs[-1], "col_unit")["state"] == "not_present" and cell(rs[-1], "col_ordered")["raw_value"] == "2"


def test_separate_quantity_columns_are_not_copied_into_quantity(cfg):
    r = rows(run(S.grn_modern(), cfg))[1]
    assert {c["field_id"] for c in r["cells"]} >= {"quantity_ordered", "quantity_received", "quantity_rejected", "quantity_accepted"}
    assert r["covered_fields"]["quantity"]["state"] == "not_present" and "separate" in r["covered_fields"]["quantity"]["basis"]


def test_multi_page_items_with_a_repeated_header_form_one_table(cfg):
    res = run(S.packing_slip_two_pages(), cfg)
    assert len(res["items"]) == 1 and res["items"][0]["table_ids"] == ["p1_t1", "p2_t1"]
    assert [r["page_number"] for r in rows(res)] == [1, 1, 1, 1, 1, 2, 2]
    assert all(cell(r, "col_item_code")["raw_value"] != "Item" for r in rows(res))


def test_two_item_tables_stay_separate(cfg):
    res = run(S.two_tables_page(), cfg)
    assert [c["row_count"] for c in res["items"]] == [2, 1]


def test_multi_line_description_is_kept_whole(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(45, 200, 550, 209, "Item", "Description", "Qty", "Amount")
    p.add(45, 221, 550, 241, "Z-100", "Laughing Lumberjack", "Lager", "17", "$20.00")
    r = rows(run(S.reading(p), cfg))[0]
    assert cell(r, "col_description")["raw_value"] == "Laughing Lumberjack\nLager"
    assert r["alignment_basis"] == "wrapped_description_allowed"


def test_item_code_broken_at_a_hyphen_is_one_cell_with_its_raw_line_break(cfg):
    r = rows(run(S.po_sidebar_fr(), cfg))[0]
    assert cell(r, "col_item_code")["raw_value"] == "PR-\nT200"


def test_ambiguous_quantity_keeps_its_candidates(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(45, 200, 550, 209, "Item", "Description", "Qty", "Unit price", "Amount")
    p.add(45, 221, 550, 231, "Q-1", "Widget", "5", "12")
    r = rows(run(S.reading(p), cfg))[0]
    assert r["alignment"] == "ambiguous"
    assert cell(r, "col_quantity")["state"] == "ambiguous" and "5" in cell(r, "col_quantity")["alternatives"]


def test_malformed_row_is_unaligned_and_keeps_every_raw_cell(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(45, 200, 550, 209, "Item", "Description", "Qty")
    p.add(45, 221, 550, 231, "M-1", "Widget", "5", "7")                 # two numbers, one numeric column
    r = rows(run(S.reading(p), cfg))[0]
    assert r["alignment"] == "unaligned" and [c["raw"] for c in r["unassigned_cells"]] == ["M-1", "Widget", "5", "7"]
    assert r["cells"] == []                                              # no column is claimed for any cell
    assert r["covered_fields"]["quantity"]["state"] == "ambiguous"


# --- failure handling ---------------------------------------------------------------------------------------------
def test_unresolved_type_assigns_no_field_but_lists_candidates(cfg):
    doc = S.invoice_modern()
    doc["pages"][0]["blocks"] = [b for b in doc["pages"][0]["blocks"] if b["text"] != "INVOICE\n"]
    res = run(doc, cfg)
    assert res["status"] == "type_unresolved" and res["header_fields"] == {}
    assert any(c["label_id"] == "lbl_number" and c["value_raw"] == "NW-INV-0042" for c in res["candidates"])


def test_unsupported_type_claims_nothing(cfg):
    res = run(simple_invoice((345, 400, 550, 410, "Total", "$5.00"), title="QUOTATION"), cfg)
    assert res["status"] == "unsupported_type" and res["header_fields"] == {}


def test_empty_or_failed_reading_is_not_processed(cfg):
    res = run({"status": "failed", "document_id": "x", "pages": [], "failure": {"code": "cannot_open_pdf"}}, cfg)
    assert res["status"] == "not_processed" and res["header_fields"] == {}


def test_a_page_that_was_not_processed_makes_absence_unclaimable(cfg):
    doc = S.packing_slip_two_pages()
    doc["pages"][1]["status"], doc["pages"][1]["needs_ocr"] = "image_only", "yes"
    res = run(doc, cfg)
    assert res["status"] == "partial"
    assert field(res, "tracking_number")["state"] == "not_processed_failed"
    assert field(res, "package_count")["state"] == "not_processed_failed"         # it was on the page that needs OCR


def test_declared_type_conflict_is_recorded(cfg):
    res = run(S.invoice_modern(), cfg, declared="Purchase Order")
    assert res["document_identity"]["type_conflict"] and any("conflicts" in n for n in res["notes"])


# --- evidence preparation -----------------------------------------------------------------------------------------
def test_every_extracted_header_value_points_to_a_block_that_contains_it(cfg):
    doc = S.invoice_modern()
    res = run(doc, cfg)
    blocks = {b["order"]: b for b in doc["pages"][0]["blocks"]}
    for f in res["header_fields"].values():
        if f["state"] != "extracted" or f.get("instances"):
            continue
        ev = f["evidence"][0]
        block = blocks[ev["block_orders"][0]]
        assert f["raw_value"] in block["text"] and ev["bbox"] == block["bbox"] and ev["page_number"] == 1
        assert ev["location_precision"] == "block" and ev["document_id"] == "doc_inv_modern"


def test_item_cells_point_to_their_block_and_the_reading_is_unchanged(cfg):
    doc = S.shipping_order_with_details()
    before = copy.deepcopy(doc)
    res = run(doc, cfg)
    assert doc == before
    blocks = {b["order"]: b for b in doc["pages"][0]["blocks"]}
    for r in rows(res):
        for c in r["cells"]:
            if c.get("raw_value"):
                assert c["raw_value"] in blocks[c["evidence"]["block_orders"][0]]["text"]


def test_shapes_never_decide_meaning_alone():
    assert "code" in candidate_matcher.shape_of("AB-1001") and "text" not in candidate_matcher.shape_of("AB-1001")
    assert "money" in candidate_matcher.shape_of("31 872,50 €") and "money" in candidate_matcher.shape_of("$2,319.99")
    assert candidate_matcher.shape_of("–") >= {"dash"} and "percent" in candidate_matcher.shape_of("8%")

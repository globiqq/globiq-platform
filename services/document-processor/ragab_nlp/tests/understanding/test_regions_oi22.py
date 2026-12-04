"""OI-22 regression tests: item-table regions and party-label regions (Understanding).

Reproduces the two defects recorded in the Phase 1.1 manual review (evaluation/results/manual_review_zones_labels.md):
  finding 1  the detected "table" was only PyMuPDF's header band; item rows, totals and notes all came out `below_table`
  finding 6  party labels such as CONSIGNEE, CARRIER, FOURNISSEUR, DESTINATAIRE, TRANSPORTEUR were not party labels
and checks the corrected behaviour. Inputs are SYNTHETIC (tests/fixtures/synthetic_docs.py): block geometry imitates
layouts seen in train documents, every value is invented.

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/understanding -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import pipeline  # noqa: E402
import synthetic_docs as S  # noqa: E402


@pytest.fixture(scope="module")
def cfg():
    return pipeline.load_config(type_method="rules_baseline")


def zones_by_text(result, page_number=1):
    page = next(p for p in result["pages"] if p["page_number"] == page_number)
    return page["zones"]


def block_entry(result, reading, first_line, page_number=1):
    rpage = next(p for p in reading["pages"] if p["page_number"] == page_number)
    block = next(b for b in rpage["blocks"] if b["text"].splitlines()[0] == first_line)
    upage = next(p for p in result["pages"] if p["page_number"] == page_number)
    return next(e for e in upage["zones"] if e["block_order"] == block["order"])


# --- finding 1: item rows belong to the table ---------------------------------------------------------------------
def test_item_rows_are_in_the_table_zone_not_below_it(cfg):
    doc = S.invoice_modern()
    res = pipeline.understand(doc, cfg)
    for code in ("AB-1001", "AB-1002", "AB-1003"):
        entry = block_entry(res, doc, code)
        assert entry["zone"] == "table", (code, entry)
        assert entry["region"]["type"] == "item_table" and entry["region"]["part"] == "row"
    header = block_entry(res, doc, "Item")
    assert header["zone"] == "table" and header["region"]["part"] == "header"


def test_totals_notes_and_signature_stay_outside_the_table(cfg):
    doc = S.invoice_modern()
    res = pipeline.understand(doc, cfg)
    for first in ("Subtotal", "Total", "Freight", "Tax 8%", "PAYMENT TERMS", "Authorized signature"):
        entry = block_entry(res, doc, first)
        assert entry["zone"] == "below_table", (first, entry)
    assert block_entry(res, doc, "Subtotal")["region"]["type"] == "summary"
    table = res["item_tables"][0]
    assert table["end"]["reason"] == "section_label" and table["end"]["page_number"] == 1
    assert [c["column"] for c in table["columns"]] == ["col_item_code", "col_description", "col_quantity",
                                                        "col_unit_price", "col_discount", "col_amount"]


def test_table_region_box_covers_header_and_every_row(cfg):
    doc = S.invoice_modern()
    table = pipeline.understand(doc, cfg)["item_tables"][0]
    x0, y0, x1, y1 = table["bbox"]
    assert y0 <= 365 and y1 >= 441 and x0 <= 45 and x1 >= 550
    assert table["row_count"] == 3


def test_header_only_table_has_no_rows_and_claims_nothing_below(cfg):
    doc = S.invoice_modern(with_rows=False)
    res = pipeline.understand(doc, cfg)
    table = res["item_tables"][0]
    assert table["row_count"] == 0 and table["rows"] == []
    assert block_entry(res, doc, "Subtotal")["zone"] == "below_table"


def test_borderless_table_is_found_from_column_headers(cfg):
    doc = S.two_tables_page()                       # no find_tables box at all on this page
    assert doc["pages"][0]["tables"] == []
    res = pipeline.understand(doc, cfg)
    assert len(res["item_tables"]) == 2
    assert block_entry(res, doc, "A-1")["zone"] == "table"


def test_two_tables_on_one_page_are_kept_apart(cfg):
    doc = S.two_tables_page()
    res = pipeline.understand(doc, cfg)
    first, second = res["item_tables"]
    assert first["row_count"] == 2 and second["row_count"] == 1
    assert block_entry(res, doc, "A-2")["region"]["table_id"] == first["table_id"]
    assert block_entry(res, doc, "B-1")["region"]["table_id"] == second["table_id"]
    subtotal = block_entry(res, doc, "Subtotal")
    assert subtotal["zone"] != "table" and subtotal["region"]["type"] == "summary"


def test_split_rows_and_indented_detail_lines_stay_with_their_row(cfg):
    doc = S.shipping_order_with_details()
    res = pipeline.understand(doc, cfg)
    table = res["item_tables"][0]
    assert table["row_count"] == 2
    first = table["rows"][0]
    texts = {b["first_line"] for b in first["blocks"]}
    assert texts == {"TR-0001", "1"} and [d["first_line"] for d in first["detail_blocks"]] == ["Steel touring frame with rack mounts"]
    assert block_entry(res, doc, "Steel touring frame with rack mounts")["region"]["part"] == "detail"


def test_header_split_over_two_blocks_and_wrapped_header_words(cfg):
    doc = S.po_sidebar_fr()
    res = pipeline.understand(doc, cfg)
    table = res["item_tables"][0]
    assert [c["column"] for c in table["columns"]] == ["col_item_code", "col_description", "col_quantity",
                                                        "col_unit_price", "col_discount", "col_amount"]
    assert [c["label_raw"] for c in table["columns"]][3] == "Prix\nunitaire"
    assert table["row_count"] == 2
    assert block_entry(res, doc, "PR-")["region"]["part"] == "row"


def test_multi_page_table_with_repeated_header(cfg):
    doc = S.packing_slip_two_pages()
    res = pipeline.understand(doc, cfg)
    t1, t2 = res["item_tables"]
    assert t1["page_number"] == 1 and t2["page_number"] == 2
    assert t2["continues"] == t1["table_id"]
    assert t1["row_count"] == 5 and t2["row_count"] == 2
    assert block_entry(res, doc, "Item", page_number=2)["region"]["part"] == "header"   # the repeated header is not an item
    assert block_entry(res, doc, "MT-006", page_number=2)["zone"] == "table"
    assert block_entry(res, doc, "Packages", page_number=2)["region"]["type"] == "summary"


def test_a_block_with_no_known_role_stays_unassigned(cfg):
    doc = S.invoice_modern()
    res = pipeline.understand(doc, cfg)
    assert block_entry(res, doc, "Net 30 days")["region"]["type"] in ("section", "unassigned")
    tagline = block_entry(res, doc, "Wheels for every road.")
    assert tagline["region"]["type"] == "unassigned"


def test_page_without_column_headers_gets_no_item_table(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(45, 300, 550, 310, "Thank you for your order", "See you soon")
    res = pipeline.understand(S.reading(p), cfg)
    assert res["item_tables"] == []


def test_two_column_words_alone_do_not_make_a_table(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(45, 300, 550, 310, "Description", "Amount").add(45, 320, 550, 330, "Freight", "$5.00")
    assert pipeline.understand(S.reading(p), cfg)["item_tables"] == []


def test_ocr_pages_are_left_alone(cfg):
    doc = S.invoice_modern()
    doc["pages"][0]["text_source"] = "ocr"
    doc["pages"][0]["coordinates"] = {"unit": "image_pixels"}
    res = pipeline.understand(doc, cfg)
    assert res["item_tables"] == []                                   # thresholds are in PDF points: OCR pixel pages are not processed
    assert not any(e["region"]["type"] == "item_table" for e in res["pages"][0]["zones"])


# --- finding 6: party labels ---------------------------------------------------------------------------------------
@pytest.mark.parametrize("text, label_id", [("CONSIGNEE", "consignee"), ("CARRIER", "carrier"), ("FOURNISSEUR", "supplier"),
                                            ("DESTINATAIRE", "consignee"), ("TRANSPORTEUR", "carrier"), ("VENDOR", "vendor"),
                                            ("DELIVER TO", "deliver_to"), ("ADRESSE DE LIVRAISON", "deliver_to"),
                                            ("LIVRER À", "ship_to")])
def test_party_labels_seen_in_train_documents_are_recognised(cfg, text, label_id):
    p = S.Page(1)
    p.add(49, 268, 120, 275, text).add(49, 280, 160, 320, "Some Company Ltd", "1 Road")
    res = pipeline.understand(S.reading(p), cfg)
    party = [m for m in res["pages"][0]["label_matches"] if m["kind"] == "party_label"]
    assert [m["label_id"] for m in party] == [label_id]


def test_party_label_is_linked_to_the_value_block_below_it(cfg):
    doc = S.po_sidebar_fr()
    res = pipeline.understand(doc, cfg)
    regions = {r["label_id"]: r for r in res["parties"]["regions"]}
    assert regions["supplier"]["value"]["first_line"] == "Atelier Dupont SARL"
    assert regions["deliver_to"]["value"]["first_line"] == "Lumière Bikes SAS"
    assert regions["supplier"]["association"] == "resolved" and regions["supplier"]["method"] == "block_below_label"


def test_label_and_value_in_one_block(cfg):
    doc = S.po_sidebar_fr()
    regions = {r["label_id"]: r for r in pipeline.understand(doc, cfg)["parties"]["regions"]}
    assert regions["carrier"]["method"] == "same_block" and regions["carrier"]["value"]["lines"] == ["Rapide Fret 2"]


def test_adjacent_bill_to_and_ship_to_each_keep_their_own_value(cfg):
    doc = S.packing_slip_two_pages()
    regions = {r["label_id"]: r for r in pipeline.understand(doc, cfg)["parties"]["regions"]}
    assert regions["bill_to"]["value"]["lines"][1] == "Attn: Accounts"
    assert regions["ship_to"]["value"]["lines"][1] == "Dock 4, 2 Port Rd"


def test_classification_is_unchanged_by_the_regions(cfg):
    for doc, expected in ((S.invoice_modern(), "invoice"), (S.po_sidebar_fr(), "purchase_order"),
                          (S.shipping_order_with_details(), "shipping_order"), (S.grn_modern(), "goods_received_note"),
                          (S.packing_slip_two_pages(), "packing_slip"), (S.credit_note_original_invoice(), "credit_note")):
        assert pipeline.understand(doc, cfg)["type_resolution"]["detected_type"] == expected


def test_raw_blocks_are_never_changed(cfg):
    import copy
    doc = S.shipping_order_with_details()
    before = copy.deepcopy(doc)
    pipeline.understand(doc, cfg)
    assert doc == before

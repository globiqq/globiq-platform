"""Understanding Phase 3: party roles and semantic context (SYNTHETIC documents, tests/fixtures/synthetic_docs.py).

The role conventions tested here are a PROPOSAL (config/party_role_rules.json, guide 05 section 6.2 sample table).
These tests pin the behaviour of the rules, not their business correctness.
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


def roles(doc, cfg):
    return pipeline.understand(doc, cfg)["parties"]["roles"]


def names(role):
    return {c["name_line"] for c in role["candidates"]}


def test_invoice_issuer_is_the_supplier_and_bill_to_the_buyer(cfg):
    r = roles(S.invoice_modern(), cfg)
    assert r["supplier_seller"]["outcome"] == "resolved" and names(r["supplier_seller"]) == {"Northwind Cycles Ltd"}
    assert r["buyer"]["outcome"] == "resolved" and names(r["buyer"]) == {"Harbor Retail Group"}
    assert r["buyer"]["candidates"][0]["basis"] == "document_type_convention"      # BILL TO alone is a billing party, not proof
    assert "6.2" in r["buyer"]["candidates"][0]["rule"]


def test_issuer_evidence_and_location_are_kept(cfg):
    res = pipeline.understand(S.invoice_modern(), cfg)
    issuer = res["parties"]["issuer"]
    assert issuer["outcome"] == "resolved" and issuer["candidate"]["name_line"] == "Northwind Cycles Ltd"
    assert {e["kind"] for e in issuer["candidate"]["evidence"]} >= {"legal_form", "contact_block_nearby"}
    assert issuer["candidate"]["page_number"] == 1 and len(issuer["candidate"]["bbox"]) == 4


def test_purchase_order_issuer_is_the_buyer_and_fournisseur_the_supplier(cfg):
    r = roles(S.po_sidebar_fr(), cfg)
    assert names(r["buyer"]) == {"Lumière Bikes SAS"} and r["buyer"]["outcome"] == "resolved"
    assert names(r["supplier_seller"]) == {"Atelier Dupont SARL"}
    assert r["supplier_seller"]["candidates"][0]["basis"] == "explicit_role_label"
    assert names(r["carrier"]) == {"Rapide Fret 2"}


def test_delivery_address_never_becomes_the_buyer(cfg):
    res = pipeline.understand(S.po_sidebar_fr(), cfg)
    deliver = next(r for r in res["parties"]["regions"] if r["label_id"] == "deliver_to")
    assert deliver["semantic"] == "delivery_party"
    assert all(c["source"] != "label:deliver_to" for c in res["parties"]["roles"]["buyer"]["candidates"])


def test_consignee_is_never_the_buyer_and_shipper_never_the_supplier(cfg):
    r = roles(S.shipping_order_with_details(), cfg)
    assert names(r["consignee"]) == {"Ana Lopez"} and r["consignee"]["outcome"] == "resolved"
    assert r["buyer"]["outcome"] == "unresolved" and r["buyer"]["candidates"] == []
    assert names(r["shipper"]) == {"Polar Freight Goods Inc."}
    assert r["supplier_seller"]["outcome"] == "unresolved"
    assert names(r["carrier"]) == {"Blue Line Trucking"}


def test_grn_supplier_comes_from_its_heading_and_the_receiver_gets_no_buyer_role(cfg):
    res = pipeline.understand(S.grn_modern(), cfg)
    r = res["parties"]["roles"]
    assert names(r["supplier_seller"]) == {"Orchard Parts Co."}
    assert r["buyer"]["outcome"] == "unresolved"
    assert res["parties"]["issuer"]["semantic"] == "receiving_party"


def test_manufacturer_stays_separate_from_the_supplier(cfg):
    doc = S.invoice_modern(extra_party=("MANUFACTURER", ["Forge Works GmbH", "1 Werkstrasse"]))
    r = roles(doc, cfg)
    assert names(r["manufacturer"]) == {"Forge Works GmbH"}
    assert names(r["supplier_seller"]) == {"Northwind Cycles Ltd"}


def test_several_companies_ship_to_does_not_change_the_buyer(cfg):
    doc = S.invoice_modern(extra_party=("SHIP TO", ["Dockside Warehouse", "9 Quay"]))
    res = pipeline.understand(doc, cfg)
    assert names(res["parties"]["roles"]["buyer"]) == {"Harbor Retail Group"}
    ship = next(r for r in res["parties"]["regions"] if r["label_id"] == "ship_to")
    assert ship["value"]["first_line"] == "Dockside Warehouse" and ship["semantic"] == "delivery_party"


def test_missing_bill_to_leaves_the_buyer_unresolved(cfg):
    doc = S.invoice_modern()
    page = doc["pages"][0]
    page["blocks"] = [b for b in page["blocks"] if b["text"].splitlines()[0] not in ("BILL TO", "Harbor Retail Group")]
    r = roles(doc, cfg)
    assert r["buyer"]["outcome"] == "unresolved" and r["supplier_seller"]["outcome"] == "resolved"


def test_conflicting_supplier_evidence_is_reported_not_resolved(cfg):
    doc = S.invoice_modern(extra_party=("SUPPLIER", ["Other Trading Co.", "5 Side St"]))
    r = roles(doc, cfg)
    assert r["supplier_seller"]["outcome"] == "conflicting_evidence"
    assert names(r["supplier_seller"]) == {"Northwind Cycles Ltd", "Other Trading Co."}


def test_two_equally_near_value_blocks_make_the_association_ambiguous(cfg):
    p = S.Page(1)
    p.add(81, 73, 208, 101, "INVOICE").add(49, 257, 77, 265, "BILL TO")
    p.add(49, 269, 142, 280, "First Name Ltd").add(50, 269, 143, 280, "Second Name Ltd")
    res = pipeline.understand(S.reading(p), cfg)
    region = next(r for r in res["parties"]["regions"] if r["label_id"] == "bill_to")
    assert region["association"] == "ambiguous" and len(region["alternatives"]) == 1
    assert res["parties"]["roles"]["buyer"]["outcome"] == "ambiguous"


def test_unknown_document_type_gives_no_convention_roles_only_explicit_ones(cfg):
    doc = S.shipping_order_with_details()
    page = doc["pages"][0]
    page["blocks"] = [b for b in page["blocks"] if b["text"] != "Shipping\nOrder\n"]     # no title -> type unresolved
    res = pipeline.understand(doc, cfg)
    assert res["type_resolution"]["status"] == "unresolved"
    r = res["parties"]["roles"]
    assert r["shipper"]["outcome"] == "unresolved" and "document type unresolved" in r["shipper"]["reason"]
    assert names(r["consignee"]) == {"Ana Lopez"}                                        # an explicit heading still names its role
    assert res["parties"]["issuer"]["semantic"] == "issuer_role_unknown"


def test_document_references_are_recorded_without_reading_values(cfg):
    res = pipeline.understand(S.credit_note_original_invoice(), cfg)
    refs = res["parties"]["context"]["document_references"]
    assert {(r["label_id"], r["refers_to"]) for r in refs} == {("lbl_original_invoice", "invoice")}
    assert all(set(r) == {"label_id", "refers_to", "page_number", "block_order", "quote"} for r in refs)
    refs = pipeline.understand(S.invoice_modern(), cfg)["parties"]["context"]["document_references"]
    assert {r["refers_to"] for r in refs} == {"purchase_order", "sales_order"}


def test_a_name_wrapped_before_its_legal_form_keeps_the_legal_form_but_not_the_address(cfg):
    import party_roles
    assert party_roles.name_lines(["Meridian Components & Co.", "Ltd", "1 High St"]) == "Meridian Components & Co.\nLtd"
    assert party_roles.name_lines(["Harbor Retail Group", "77 Pier Road"]) == "Harbor Retail Group"
    assert party_roles.name_lines(["Acme Trading", "Built to last"]) == "Acme Trading"          # a tagline is not a legal form
    p = S.Page(1)
    p.add(17, 85, 150, 110, "Meridian Components & Co.", "Ltd").add(17, 113, 150, 160, "1 High St", "M1 2AB Manchester", "sales@mc.example")
    p.add(193, 47, 400, 76, "INVOICE")
    issuer = pipeline.understand(S.reading(p), cfg)["parties"]["issuer"]
    assert issuer["outcome"] == "resolved" and issuer["candidate"]["name_line"] == "Meridian Components & Co.\nLtd"


def test_every_role_candidate_points_back_to_its_block(cfg):
    doc = S.po_sidebar_fr()
    res = pipeline.understand(doc, cfg)
    blocks = {b["order"]: b for b in doc["pages"][0]["blocks"]}
    for role in res["parties"]["roles"].values():
        for c in role["candidates"]:
            block = blocks[c["block_order"]]
            assert c["name_line"] in block["text"] and c["bbox"] == block["bbox"] and c["page_number"] == 1


# ---------------------------------------------------------------- F-2: the Belgian legal form SPRL (config 0.4.1)
def renamed(doc, old, new):
    import copy
    d = copy.deepcopy(doc)
    for p in d["pages"]:
        for b in p["blocks"]:
            b["text"] = b["text"].replace(old, new)
        p["text"] = "".join(b["text"] for b in p["blocks"])
    return d


def test_sprl_issuer_is_recognised_as_a_company_and_resolved(cfg):
    r = roles(renamed(S.invoice_modern(), "Northwind Cycles Ltd", "Delta Components SPRL"), cfg)
    assert r["supplier_seller"]["outcome"] == "resolved" and names(r["supplier_seller"]) == {"Delta Components SPRL"}


def test_an_issuer_without_a_known_legal_form_still_needs_two_kinds_of_evidence(cfg):
    r = roles(renamed(S.invoice_modern(), "Northwind Cycles Ltd", "Delta Components Quux"), cfg)
    assert r["supplier_seller"]["outcome"] != "resolved"                  # one kind of evidence (the contact block) is not enough: the safeguard stays


def test_sprl_does_not_hide_a_conflicting_explicit_supplier(cfg):
    doc = renamed(S.invoice_modern(extra_party=("SUPPLIER", ["Other Trading Co.", "5 Side St"])), "Northwind Cycles Ltd", "Delta Components SPRL")
    assert roles(doc, cfg)["supplier_seller"]["outcome"] == "conflicting_evidence"

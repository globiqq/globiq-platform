"""Unit tests for Understanding Phase 1.

The inputs here are SYNTHETIC block lists built inside the tests; they are not dataset
documents, so passing them proves how the code behaves, not how it performs on real
documents (that is what evaluation/classification_eval.py is for).

Run (from the project root):
    set PYTHONDONTWRITEBYTECODE=1 && python -m pytest ragab_nlp/tests/understanding -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding"))
import label_matcher  # noqa: E402
import matching_view  # noqa: E402
import pipeline  # noqa: E402
import type_names  # noqa: E402  (canonical type names; the rule classifier is in classification/rule_based/)
import zone_detector  # noqa: E402

CONFIG = ROOT / "config"
W, H = 595.0, 842.0


@pytest.fixture(scope="module")
def cfg():
    return pipeline.load_config(type_method="rules_baseline")


def blk(order, text, y, x=50.0):
    return {"order": order, "type": "text", "bbox": [x, y, x + 120.0, y + 12.0], "text": text}


def page(number, blocks, tables=(), status="text_readable"):
    return {"page_number": number, "status": status, "needs_ocr": "no", "width": W, "height": H,
            "blocks": list(blocks), "tables": [{"bbox": list(t)} for t in tables]}


def reading(pages, status="completed"):
    return {"status": status, "document_id": "doc_test", "source": {}, "pages": pages, "page_count": len(pages)}


# --- U1 matching view ------------------------------------------------------------
def test_fold_ignores_case_accents_punctuation():
    assert matching_view.fold("FACTURER À:") == "facturer a"
    assert matching_view.fold("N° de commande") == "n de commande"
    assert matching_view.fold("Credit\nNote") == "credit note"


def test_view_never_replaces_raw():
    raw = "Reçu\n"
    view = matching_view.block_view(raw)
    assert view["raw"] == raw and view["view"] == "recu"


# --- U2 zones --------------------------------------------------------------------
def test_zones_table_above_below_and_title_region():
    p = page(1, [blk(0, "INVOICE", 60), blk(1, "Bill to", 380), blk(2, "row cell", 420), blk(3, "Total", 650)],
             tables=[(40, 400, 500, 500)])
    z = {e["block_order"]: e for e in zone_detector.detect_zones([p])[1]}
    assert z[0]["zone"] == "above_table" and z[0]["title_region"]
    assert z[1]["zone"] == "above_table" and not z[1]["title_region"]
    assert z[2]["zone"] == "table" and not z[2]["title_region"]
    assert z[3]["zone"] == "below_table"


def test_zones_page_marker_footer_and_repeated_blocks():
    p1 = page(1, [blk(0, "Acme Ltd", 20), blk(1, "data", 300), blk(2, "Page 1 / 2", 600), blk(3, "small print", 820)])
    p2 = page(2, [blk(0, "Acme Ltd", 20), blk(1, "other", 300), blk(2, "Page 2 / 2", 600)])
    z1 = {e["block_order"]: e["zone"] for e in zone_detector.detect_zones([p1, p2])[1]}
    assert z1 == {0: "repeated", 1: "body", 2: "page_marker", 3: "footer"}


# --- U3 labels -------------------------------------------------------------------
def test_label_matcher_block_and_line_matches(cfg):
    p = page(1, [blk(0, "Credit\nNote\n", 60), blk(1, "BILL TO\nACME Corp\n", 200), blk(2, "Note about credit", 250)])
    found = {(m["label_id"], m["match"]) for m in label_matcher.match_labels(p, cfg["index"])}
    assert ("title_credit_note", "block_exact") in found
    assert ("bill_to", "line_exact") in found
    assert not any(label == "title_credit_note" and how == "line_exact" for label, how in found)


def test_text_written_the_same_in_two_languages_has_no_language(tmp_path):
    vocab = {"labels": [{"id": "total", "kind": "supporting", "texts": {"en": ["total"], "fr": ["total", "total ht"]}}]}
    path = tmp_path / "vocab.json"
    path.write_text(json.dumps(vocab), encoding="utf-8")
    index, _ = label_matcher.load_vocabulary(path)
    langs = {m["quote"]: m["language"] for m in label_matcher.match_labels(page(1, [blk(0, "Total", 60), blk(1, "Total HT", 90)]), index)}
    assert langs == {"Total": "shared", "Total HT": "fr"}


# --- U4 type ---------------------------------------------------------------------
def test_title_in_title_region_is_detected(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "AVOIR", 60), blk(1, "Facture d'origine\nINV-1", 200)])]), cfg)
    tr = res["type_resolution"]
    assert tr["status"] == "detected" and tr["detected_type"] == "credit_note"
    assert res["language"]["hint"] == "fr"
    assert any(e["role"] == "title" and e["quote"] == "AVOIR" for e in tr["candidates"][0]["evidence"])


def test_same_title_low_on_the_page_is_not_a_title(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "Acme", 20), blk(1, "INVOICE", 600)])]), cfg)
    assert res["type_resolution"]["status"] == "unresolved"
    assert res["type_resolution"]["reason"] == "no_candidate"


def test_two_titles_close_in_score_stay_unresolved(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "INVOICE", 60), blk(1, "PACKING SLIP", 90)])]), cfg)
    tr = res["type_resolution"]
    assert tr["status"] == "unresolved" and tr["reason"] == "top_candidates_too_close"
    assert {c["type"] for c in tr["candidates"]} == {"invoice", "packing_slip"}


def test_a_title_word_inside_a_bigger_block_cannot_decide_alone(cfg):
    # e.g. a table column header "Received" in a French document: one line of a larger block, not a title
    res = pipeline.understand(reading([page(1, [blk(0, "Acme", 20), blk(1, "Désignation\nReçu\nRejeté", 120)])]), cfg)
    tr = res["type_resolution"]
    assert tr["status"] == "unresolved" and tr["detected_type"] is None
    assert tr["candidates"][0]["type"] == "receipt" and tr["candidates"][0]["score"] < tr["decision_rule"]["min_score"]


def test_goods_received_note_title_wins_over_a_receipt_word_in_a_table_header(cfg):
    # rule R1: a document titled GRN is GRN, never Receipt (French wording, synthetic layout)
    blocks = [blk(0, "BON DE RÉCEPTION", 50), blk(1, "Désignation\nReçu\nRejeté", 300)]
    tr = pipeline.understand(reading([page(1, blocks)]), cfg)["type_resolution"]
    assert tr["status"] == "detected" and tr["detected_type"] == "goods_received_note"


def test_supporting_labels_alone_never_decide(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "Original invoice\nINV-1", 100), blk(1, "Reason\nwrong item", 130)])]), cfg)
    assert res["type_resolution"]["status"] == "unresolved"


def test_commercial_invoice_title_and_alias_declared_type(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "Commercial Invoice", 60)])]), cfg, declared_type="Commercial Invoice")
    tr = res["type_resolution"]
    assert tr["detected_type"] == "invoice"
    assert tr["declared_type"] == {"given": "Commercial Invoice", "canonical": "invoice", "check": "agrees"}


def test_declared_type_names_come_from_the_registry_without_remarks(cfg):
    names = cfg["names"]
    assert type_names.canonical_type("PO", names) == "purchase_order"
    assert type_names.canonical_type("GRN", names) == "goods_received_note"
    assert type_names.canonical_type("Receipt", names) == "receipt"
    assert type_names.canonical_type("Invoice", names) == type_names.canonical_type("commercial invoice", names) == "invoice"
    assert type_names.canonical_type("dataset label", names) is None
    assert type_names.canonical_type("document family", names) is None


def test_declared_type_conflict_is_recorded_not_overwritten(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "PACKING SLIP", 60)])]), cfg, declared_type="invoice")
    tr = res["type_resolution"]
    assert tr["detected_type"] == "packing_slip" and tr["declared_type"]["check"] == "conflict"
    assert tr["conflict"] == {"declared": "invoice", "detected": "packing_slip",
                              "note": "declared and detected types differ; neither is overwritten"}


def test_unknown_declared_type_and_unverified(cfg):
    a = pipeline.understand(reading([page(1, [blk(0, "INVOICE", 60)])]), cfg, declared_type="banana")
    assert a["type_resolution"]["declared_type"]["check"] == "declared_type_not_recognized"
    b = pipeline.understand(reading([page(1, [blk(0, "hello", 60)])]), cfg, declared_type="invoice")
    assert b["type_resolution"]["declared_type"]["check"] == "not_verified"


# --- U0 gate ---------------------------------------------------------------------
def test_gate_reading_not_available(cfg):
    res = pipeline.understand({"status": "not_read", "document_id": "x", "pages": [],
                               "failure": {"code": "intake_not_accepted"}}, cfg)
    assert res["status"] == "not_understood" and res["reason"] == "reading_not_available"


def test_gate_scanned_document_needs_ocr_not_empty(cfg):
    scanned = {"page_number": 1, "status": "image_only", "needs_ocr": "yes", "blocks": [], "tables": []}
    res = pipeline.understand(reading([scanned]), cfg)
    assert res["status"] == "not_understood" and res["reason"] == "needs_ocr" and res["type_resolution"] is None


def test_gate_skips_non_text_pages_but_keeps_the_rest(cfg):
    scanned = {"page_number": 2, "status": "image_only", "needs_ocr": "yes", "blocks": [], "tables": []}
    res = pipeline.understand(reading([page(1, [blk(0, "INVOICE", 60)]), scanned]), cfg)
    assert res["status"] == "understood" and res["input"]["pages_used"] == [1]
    assert res["input"]["pages_skipped"] == [{"page_number": 2, "status": "image_only", "needs_ocr": "yes"}]


# --- config coherence ------------------------------------------------------------
def test_config_references_are_consistent():
    vocab = json.loads((CONFIG / "label_vocabulary.json").read_text(encoding="utf-8"))
    anchors = json.loads((CONFIG / "type_anchors.json").read_text(encoding="utf-8"))
    types = {t["id"] for t in json.loads((CONFIG / "document_types.json").read_text(encoding="utf-8"))["document_types"]}
    ids = {label["id"]: label["kind"] for label in vocab["labels"]}
    assert len(ids) == len(vocab["labels"]), "duplicate label ids"
    for type_id, spec in anchors["types"].items():
        assert type_id in types, type_id
        assert spec["title_labels"] and all(ids.get(i) == "document_title" for i in spec["title_labels"]), type_id
        assert all(ids.get(i) == "supporting" for i in spec["supporting_labels"]), type_id
        assert sum(spec["supporting_labels"].values()) <= 1.0
    assert anchors["decision"]["supporting_cap"] < anchors["decision"]["min_score"]


# =============================================================================
# Phase 1.1: language hint, GRN vs Receipt regression, robustness (all synthetic)
# =============================================================================
import copy  # noqa: E402


def match(label_id, language, block, page_no=1):
    return {"label_id": label_id, "language": language, "block_order": block, "page_number": page_no}


# --- language hint -----------------------------------------------------------------
def test_language_hint_failure_case_french_receipt_is_french_not_mixed(cfg):
    # the bug: "Transaction" was tagged English-only, so French receipts came out "mixed"
    blocks = [blk(0, "REÇU", 40), blk(1, "Transaction\nCommande en ligne 258", 120), blk(2, "Servi par\nSteve Johnson", 140)]
    res = pipeline.understand(reading([page(1, blocks)]), cfg)
    assert res["type_resolution"]["detected_type"] == "receipt"
    assert res["language"]["hint"] == "fr"


def test_a_text_written_the_same_in_both_languages_is_language_neutral(cfg):
    entries = cfg["index"]["transaction"]
    assert entries and all(language == "shared" for _, _, language in entries)


def test_one_stray_label_of_the_other_language_does_not_make_a_document_mixed():
    fr = [match("a", "fr", 1), match("b", "fr", 2), match("c", "fr", 3), match("d", "fr", 4), match("e", "en", 5)]
    assert pipeline.language_hint(fr)["hint"] == "fr"
    swapped = [m | {"language": "en" if m["language"] == "fr" else "fr"} for m in fr]
    assert pipeline.language_hint(swapped)["hint"] == "en"


def test_a_genuinely_mixed_document_is_still_reported_mixed():
    ms = [match("a", "en", 1), match("b", "en", 2), match("c", "en", 3), match("d", "fr", 4), match("e", "fr", 5), match("f", "fr", 6)]
    assert pipeline.language_hint(ms)["hint"] == "mixed"


def test_language_hint_unknown_when_there_is_no_evidence_or_a_tie_of_one_each():
    assert pipeline.language_hint([])["hint"] == "unknown"
    assert pipeline.language_hint([match("a", "en", 1), match("b", "fr", 2)])["hint"] == "unknown"
    assert pipeline.language_hint([match("a", "shared", 1)])["hint"] == "unknown"


def test_vocabulary_texts_are_either_language_neutral_or_tagged_to_exactly_one_language(cfg):
    for text, entries in cfg["index"].items():
        languages = {language for _, _, language in entries}
        assert languages == {"shared"} or (len(languages) == 1 and "shared" not in languages), text


# --- GRN versus Receipt (rule R1) ------------------------------------------------------
@pytest.mark.parametrize("title", ["GOODS RECEIVED NOTE", "Goods Received\nNote", "BON DE RÉCEPTION", "Bon de\nréception"])
def test_grn_titles_with_a_received_column_header_are_never_receipts(cfg, title):
    blocks = [blk(0, title, 50), blk(1, "Désignation\nReçu\nRejeté\nReceived", 330), blk(2, "Total received\n10", 700)]
    tr = pipeline.understand(reading([page(1, blocks)]), cfg)["type_resolution"]
    assert tr["detected_type"] == "goods_received_note"


@pytest.mark.parametrize("title", ["RECEIPT", "Receipt", "REÇU", "Reçu"])
def test_receipts_are_not_grns_even_with_received_wording(cfg, title):
    blocks = [blk(0, title, 50), blk(1, "Served by\nMargaret", 150), blk(2, "Total received\n10", 400)]
    tr = pipeline.understand(reading([page(1, blocks)]), cfg)["type_resolution"]
    assert tr["detected_type"] == "receipt"


def test_a_grn_with_no_title_never_becomes_a_receipt(cfg):
    blocks = [blk(0, "Acme Ltd", 30), blk(1, "Désignation\nReçu\nRejeté", 300), blk(2, "Total received\n10", 600), blk(3, "PO reference\nPO-1", 160)]
    tr = pipeline.understand(reading([page(1, blocks)]), cfg)["type_resolution"]
    assert tr["status"] == "unresolved" and tr["detected_type"] is None


def test_both_a_grn_title_and_a_receipt_title_stay_unresolved(cfg):
    tr = pipeline.understand(reading([page(1, [blk(0, "GOODS RECEIVED NOTE", 50), blk(1, "RECEIPT", 100)])]), cfg)["type_resolution"]
    assert tr["status"] == "unresolved" and tr["reason"] == "top_candidates_too_close"


# --- robustness: missing / masked titles, missing anchors, wrong declared types, later pages ---
def invoice_blocks(title="INVOICE"):
    return [blk(0, title, 60), blk(1, "Bill to\nACME Corp", 200), blk(2, "Payment terms\nNet 30", 260)]


def test_missing_title_gives_unresolved_not_a_guess(cfg):
    tr = pipeline.understand(reading([page(1, invoice_blocks()[1:])]), cfg)["type_resolution"]
    assert tr["status"] == "unresolved" and tr["detected_type"] is None


def test_every_configured_type_is_found_by_its_title_and_unresolved_without_it(cfg):
    for type_id, spec in cfg["anchors"]["types"].items():
        label = next(l for l in cfg["vocabulary"]["labels"] if l["id"] == spec["title_labels"][0])
        text = (label["texts"]["en"] or label["texts"]["fr"])[0]
        with_title = pipeline.understand(reading([page(1, [blk(0, text.upper(), 60)])]), cfg)["type_resolution"]
        without = pipeline.understand(reading([page(1, [blk(0, "Acme Ltd", 60)])]), cfg)["type_resolution"]
        assert with_title["detected_type"] == type_id, type_id
        assert without["status"] == "unresolved", type_id


def test_missing_anchors_for_a_type_are_not_replaced_by_a_neighbouring_type(cfg):
    for removed, text in (("invoice", "INVOICE"), ("credit_note", "CREDIT NOTE"), ("goods_received_note", "GOODS RECEIVED NOTE")):
        altered = copy.deepcopy(cfg)
        del altered["anchors"]["types"][removed]
        blocks = [blk(0, text, 60), blk(1, "Original invoice\nINV-1", 150), blk(2, "Payment terms\nNet 30", 200), blk(3, "Total received\n5", 250)]
        tr = pipeline.understand(reading([page(1, blocks)]), altered)["type_resolution"]
        assert tr["detected_type"] != removed
        assert tr["status"] == "unresolved", (removed, tr["candidates"][:2])


@pytest.mark.parametrize("declared, check", [("packing slip", "conflict"), ("Commercial Invoice", "agrees"), ("PO", "conflict"),
                                              ("banana", "declared_type_not_recognized"), ("", "declared_type_not_recognized")])
def test_wrong_or_odd_declared_types_never_change_the_detected_type(cfg, declared, check):
    res = pipeline.understand(reading([page(1, invoice_blocks())]), cfg, declared_type=declared)["type_resolution"]
    assert res["detected_type"] == "invoice" and res["declared_type"]["check"] == check
    assert (res["conflict"] is not None) == (check == "conflict")


def test_declared_type_on_an_unresolved_document_is_not_verified_and_not_adopted(cfg):
    res = pipeline.understand(reading([page(1, [blk(0, "Acme", 60)])]), cfg, declared_type="invoice")["type_resolution"]
    assert res["status"] == "unresolved" and res["detected_type"] is None and res["declared_type"]["check"] == "not_verified"


def test_title_found_only_on_a_later_page_is_used(cfg):
    pages = [page(1, [blk(0, "Acme Ltd", 40), blk(1, "some text", 300)]), page(2, [blk(0, "AVOIR", 60)])]
    res = pipeline.understand(reading(pages), cfg)
    assert res["type_resolution"]["detected_type"] == "credit_note"
    assert res["type_resolution"]["candidates"][0]["evidence"][0]["page_number"] == 2


def test_a_title_word_low_on_a_later_page_is_not_a_title(cfg):
    pages = [page(1, [blk(0, "Acme Ltd", 40)]), page(2, [blk(0, "Acme Ltd", 40), blk(1, "INVOICE", 700)])]
    assert pipeline.understand(reading(pages), cfg)["type_resolution"]["status"] == "unresolved"


def test_a_title_inside_a_table_on_page_2_is_not_a_title(cfg):
    pages = [page(1, [blk(0, "Acme Ltd", 40)]), page(2, [blk(0, "INVOICE", 120)], tables=[(40, 100, 500, 200)])]
    assert pipeline.understand(reading(pages), cfg)["type_resolution"]["status"] == "unresolved"


def test_image_only_first_page_then_a_text_page_with_title(cfg):
    scanned = {"page_number": 1, "status": "image_only", "needs_ocr": "yes", "blocks": [], "tables": []}
    res = pipeline.understand(reading([scanned, page(2, invoice_blocks())]), cfg)
    assert res["status"] == "understood" and res["type_resolution"]["detected_type"] == "invoice"
    assert res["input"]["pages_used"] == [2] and res["input"]["pages_skipped"][0]["page_number"] == 1
    assert res["type_resolution"]["candidates"][0]["evidence"][0]["page_number"] == 2  # block refs keep the real page number


def test_repeated_letterhead_on_several_pages_does_not_hide_the_title(cfg):
    pages = [page(1, [blk(0, "Acme Ltd", 20), blk(1, "INVOICE", 60)]), page(2, [blk(0, "Acme Ltd", 20), blk(1, "INVOICE", 60)])]
    assert pipeline.understand(reading(pages), cfg)["type_resolution"]["detected_type"] == "invoice"


def test_raw_text_and_block_references_are_preserved(cfg):
    blocks = invoice_blocks()
    res = pipeline.understand(reading([page(1, blocks)]), cfg)
    quotes = {(m["block_order"], m["quote"]) for p in res["pages"] for m in p["label_matches"]}
    assert (0, "INVOICE") in quotes and (1, "Bill to") in quotes
    assert blocks[0]["text"] == "INVOICE" and blocks[0]["bbox"][1] == 60  # input untouched

from globiq_ocr.config import Thresholds
from globiq_ocr.dictionary import FIELDS
from globiq_ocr.extract import Candidate
from globiq_ocr.states import PageCoverage, decide_state
from globiq_ocr.types import Box, Word

TH = Thresholds(accept_word_conf=80, lookalike_conf=90)
CLEAN = [PageCoverage(page=0, processed=True, full_quality=True)]


def cand(field, text, conf=96.0, pass_id="A", link="same_line", box=Box(500, 100, 800, 140), page=0):
    words, x = [], box.x0
    for t in text.split():
        words.append(Word(t, Box(x, box.y0, x + 20 * len(t), box.y1), conf))
        x += 20 * len(t) + 15
    return Candidate(field, text, "Label:", words, page, link, pass_id, None)


def d(field, cands, doctype="commercial_invoice", cov=CLEAN):
    return decide_state(FIELDS[field], doctype, cands, cov, TH)


def test_extracted():
    r = d("invoice_number", [cand("invoice_number", "INV-00427"), cand("invoice_number", "INV-00427", pass_id="B")])
    assert r.state == "extracted" and r.chosen.raw_text == "INV-00427"


def test_not_applicable():
    assert d("vessel", []).state == "not_applicable"


def test_found_even_if_not_applicable_is_extracted():
    assert d("vessel", [cand("vessel", "MSC AURORA")]).state == "extracted"


def test_not_present_on_clean_pages():
    assert d("po_number", []).state == "not_present"


def test_not_processed_when_coverage_incomplete():
    cov = [PageCoverage(0, True, True), PageCoverage(1, True, False)]
    r = d("po_number", [], cov=cov)
    assert r.state == "not_processed" and "coverage_incomplete" in r.reasons


def test_label_found_value_area_has_unread_ink():
    cov = [PageCoverage(0, True, True, label_hits={"po_number": Box(100, 100, 300, 140)},
                        label_value_ink={"po_number": True})]
    assert d("po_number", [], cov=cov).state == "unreadable"


def test_label_found_value_blank_is_not_present():
    cov = [PageCoverage(0, True, True, label_hits={"po_number": Box(100, 100, 300, 140)},
                        label_value_ink={"po_number": False})]
    assert d("po_number", [], cov=cov).state == "not_present"


def test_label_under_stamp_unreadable():
    cov = [PageCoverage(0, True, False, occlusions=[Box(50, 50, 900, 300)],
                        label_hits={"gross_weight": Box(100, 100, 300, 140)})]
    r = d("gross_weight", [], doctype="packing_list", cov=cov)
    assert r.state == "unreadable" and "occluded_by_stamp" in r.reasons


def test_value_under_stamp():
    cov = [PageCoverage(0, True, False, occlusions=[Box(450, 50, 900, 300)])]
    r = d("gross_weight", [cand("gross_weight", "2,500 kg", conf=40)], doctype="packing_list", cov=cov)
    assert r.state == "unreadable" and "occluded_by_stamp" in r.reasons
    r2 = d("gross_weight", [cand("gross_weight", "2,500 kg", conf=95)], doctype="packing_list", cov=cov)
    assert r2.state == "ambiguous" and "partly_occluded" in r2.reasons


def test_passes_disagree_1000_vs_100():
    r = d("quantity", [cand("quantity", "1000"), cand("quantity", "100", pass_id="B")])
    assert r.state == "ambiguous" and "passes_disagree" in r.reasons
    assert {c.raw_text for c in [r.chosen] + r.alternatives} == {"1000", "100"}


def test_between_labels():
    r = d("net_weight", [cand("net_weight", "2,500", link="between")], doctype="packing_list")
    assert r.state == "ambiguous" and "between_labels" in r.reasons


def test_low_confidence():
    assert d("invoice_number", [cand("invoice_number", "INV-1", conf=50)]).state == "unreadable"
    r = d("supplier_name", [cand("supplier_name", "ACME Trading", conf=50)])
    r.state  # mixed
    mixed = cand("supplier_name", "ACME Trading")
    mixed.words[1].conf = 40
    assert d("supplier_name", [mixed]).state == "ambiguous"


def test_lookalike_in_number():
    r = d("quantity", [cand("quantity", "1O0", conf=85)])
    assert r.state == "ambiguous" and "lookalike_characters" in r.reasons
    assert any(a.raw_text == "100" for a in r.alternatives)


def test_lookalike_in_code_mixed_run():
    r = d("invoice_number", [cand("invoice_number", "INV-20O7", conf=85)])
    assert r.state == "ambiguous" and any(a.raw_text == "INV-2007" for a in r.alternatives)


def test_format_check_failed_container():
    r = d("container_number", [cand("container_number", "CSQU3054384")], doctype="bill_of_lading")
    assert r.state == "ambiguous" and "format_check_failed" in r.reasons
    assert r.chosen.raw_text == "CSQU3054384"  # never repaired


def test_ambiguous_separator():
    r = d("gross_weight", [cand("gross_weight", "2.500 kg")], doctype="packing_list")
    assert r.state == "ambiguous" and "ambiguous_separator" in r.reasons


def test_multiple_distinct_values():
    a = cand("total_value", "USD 12,450.00")
    b = cand("total_value", "USD 11,450.00", box=Box(500, 900, 800, 940))
    r = d("total_value", [a, b])
    assert r.state == "ambiguous" and "multiple_candidates" in r.reasons


def test_text_layer_candidate_without_conf():
    c = cand("invoice_number", "INV-9", pass_id="T")
    for w in c.words:
        w.conf = None
    assert d("invoice_number", [c]).state == "extracted"


def test_primary_pass_preference_per_page():
    a = cand("invoice_number", "lNV-1", pass_id="A")
    b = cand("invoice_number", "INV-1", pass_id="B")
    cov = [PageCoverage(0, True, True, primary_pass="B")]
    r = decide_state(FIELDS["invoice_number"], "commercial_invoice", [a, b], cov, TH)
    assert r.chosen.pass_id == "B"


def test_value_cut_by_neighbouring_stamp():
    cov = [PageCoverage(0, True, False, occlusions=[Box(640, 60, 1000, 300)])]  # starts just right of the value (ends at x=600)
    r = d("package_type", [cand("package_type", "Palle", box=Box(500, 100, 800, 140))], doctype="packing_list", cov=cov)
    assert r.state == "ambiguous" and "next_to_stamp" in r.reasons


def test_value_touching_page_edge():
    cov = [PageCoverage(0, True, False, page_box=Box(0, 0, 2125, 3508))]  # value ends at x=2115
    r = d("port_of_discharge", [cand("port_of_discharge", "Rotterdam, Netherland", box=Box(1700, 100, 2179, 140))],
          doctype="bill_of_lading", cov=cov)
    assert r.state == "ambiguous" and "touches_page_edge" in r.reasons


def test_number_that_does_not_parse():
    r = d("cbm", [cand("cbm", "15:79")], doctype="packing_list")
    assert r.state == "ambiguous" and "format_check_failed" in r.reasons


def test_code_with_unexpected_symbol():
    r = d("seal_number", [cand("seal_number", "$L235143")], doctype="bill_of_lading")
    assert r.state == "ambiguous" and "unexpected_character" in r.reasons
    assert any(a.raw_text == "SL235143" for a in r.alternatives)


def test_hs_code_format_checked():
    assert d("hs_code", [cand("hs_code", "8911.46.92")], doctype="purchase_order").state == "extracted"
    r = d("hs_code", [cand("hs_code", "8911 46")], doctype="purchase_order")
    assert r.state == "ambiguous" and "format_check_failed" in r.reasons


def test_numeric_field_with_two_numbers_is_ambiguous():
    r = d("unit_price", [cand("unit_price", "77 71")], doctype="purchase_order")
    assert r.state == "ambiguous" and "format_check_failed" in r.reasons
    assert d("total_value", [cand("total_value", "USD 12,450.00")]).state == "extracted"
    assert d("gross_weight", [cand("gross_weight", "2,500.00 kg")], doctype="packing_list").state == "extracted"

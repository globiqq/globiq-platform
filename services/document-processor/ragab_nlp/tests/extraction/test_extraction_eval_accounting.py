"""Tests of the ML -> Extraction baseline accounting in evaluation/extraction_eval.py. SYNTHETIC inputs only.

They check that classification outcomes are separated from extraction outcomes (an unresolved or mistyped document is never scored as an extraction error)
and that the core-field scoreboard reports what it is given. They say nothing about extraction accuracy.

Run (from the project root):
    python -m pytest ragab_nlp/tests/extraction/test_extraction_eval_accounting.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

from collections import defaultdict
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
for sub in ("evaluation", "understanding", "extraction", "understanding/classification/ml"):
    sys.path.insert(0, str(ROOT / sub))
import extraction_eval as EE  # noqa: E402


def ext(status, doc_type):
    return {"status": status, "document_identity": {"document_type": doc_type}}


@pytest.mark.parametrize("status, detected, expected", [
    ("extracted", "invoice", "correct_type"), ("partial", "invoice", "correct_type"),
    ("type_unresolved", None, "unresolved"), ("not_processed", None, "not_understood"),
    ("extracted", "purchase_order", "wrong_supported_type"), ("unsupported_type", "receipt", "wrong_unsupported_type")])
def test_classification_outcomes_are_separated_from_extraction_outcomes(status, detected, expected):
    assert EE.classification_category(ext(status, detected), "invoice")[0] == expected


def test_a_correctly_typed_document_that_failed_to_extract_is_not_a_classification_failure():
    # unsupported_type for the RIGHT (but unsupported) type would be an extraction-coverage matter, never counted as correct_type here
    assert EE.classification_category(ext("unsupported_type", "invoice"), "invoice")[0] == "correct_type"


def test_core_scoreboard_reports_the_given_counts_and_marks_uncovered_fields():
    H = defaultdict(lambda: defaultdict(int))
    H[("invoice", "supplier_name")].update({"correct": 60, "ambiguous_with_right_value": 2, "wrong": 0})
    H[("invoice", "incoterms")].update({"absent_correct": 64})
    I = defaultdict(lambda: defaultdict(int))
    I[("invoice", "col_description")].update({"correct": 371})
    board = EE.core_scoreboard(H, I, {})
    assert board["supplier_name"]["invoice"]["correct"] == 60 and board["supplier_name"]["invoice"]["ambiguous"] == 2
    assert board["incoterms"]["invoice"]["absent_correctly"] == 64
    assert board["item_description"]["invoice"]["cells_correct"] == 371
    assert board["net_weight"]["invoice"] == "not applicable / not covered"
    assert set(board) == {"supplier_name", "buyer_name", "invoice_number", "po_number", "total_value", "currency", "incoterms", "net_weight", "gross_weight",
                          "item_description", "quantity", "uom"}                  # the 12 core fields, unchanged


def test_the_evaluation_defaults_to_the_active_ml_classifier():
    import inspect
    assert inspect.signature(EE.evaluate).parameters["type_method"].default == "ml"

"""Tests of understanding/classification/ml/features.py (the preprocessing shared by training and inference). SYNTHETIC inputs.

Run (from the project root):
    python -m pytest ragab_nlp/tests/understanding/test_ml_features.py -q -p no:cacheprovider
"""
import sys

sys.dont_write_bytecode = True

import copy
import io
from pathlib import Path

import joblib
import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import features as FT  # noqa: E402
import ml_classifier as M  # noqa: E402
import synthetic_docs as S  # noqa: E402


def test_full_text_is_identical_to_the_text_the_first_experiment_used():
    for make in (S.invoice_modern, S.po_sidebar_fr, S.packing_slip_two_pages, S.grn_modern):
        r = make()
        assert FT.document_fields(r)["full"] == M.reading_text(r)


def test_fields_do_not_depend_on_identifiers_declared_type_or_source_fields():
    r = S.invoice_modern()
    a = FT.document_fields(r)
    r2 = copy.deepcopy(r)
    r2["document_id"] = "something_else"
    r2["source"] = {"config": "purchase_order", "file_name": "purchase_order/xx.pdf"}
    r2["declared_type"] = "Purchase Order"
    assert FT.document_fields(r2) == a


def test_geometry_bands_follow_vertical_position_on_page_one_and_later_pages_go_to_later():
    r = S.packing_slip_two_pages()
    f = FT.band_texts(r)
    title_block = next(b for b in r["pages"][0]["blocks"] if b["bbox"][1] / r["pages"][0]["height"] < 0.18)
    assert title_block["text"].strip().split("\n")[0] in f["top"]
    assert f["later"].strip() != ""                       # the second page is kept, separately
    assert set(FT.band_texts(S.invoice_modern())) == {"top", "upper", "body", "bottom", "later"}


def test_unreadable_documents_give_empty_fields_not_errors():
    scanned = S.reading(S.Page(1, status="image_only"))
    f = FT.document_fields(scanned)
    assert f["full"] == "" and f["top"] == "" and f["layout"] == [0.0] * 8
    assert FT.full_text(scanned) is None


def test_layout_features_are_eight_finite_numbers():
    v = FT.layout_features(S.invoice_modern())
    assert len(v) == 8 and np.isfinite(v).all() and v[0] > 5      # block count


def test_transformers_survive_pickling_so_a_saved_pipeline_loads_without_research_code():
    docs = [FT.document_fields(m()) for m in (S.invoice_modern, S.po_sidebar_fr, S.grn_modern, S.credit_note_original_invoice)] * 2
    fv = FT.FieldVec(field="full", vec=FT.word_vec()).fit(docs)
    lv = FT.LayoutVec().fit(docs)
    buf = io.BytesIO()
    joblib.dump((fv, lv), buf)
    buf.seek(0)
    fv2, lv2 = joblib.load(buf)
    assert (fv.transform(docs) != fv2.transform(docs)).nnz == 0
    assert np.allclose(lv.transform(docs).toarray(), lv2.transform(docs).toarray())
    assert FT.FieldVec.__module__ == "features"             # lives in production code, not in evaluation/

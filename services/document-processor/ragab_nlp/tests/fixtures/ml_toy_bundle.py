"""A TINY ML bundle for tests, trained on the SYNTHETIC documents of synthetic_docs.py (invented values).

It exists to exercise the integration (loading, threshold, pipeline wiring, Extraction hand-over). It is not a model of
any real document type and says nothing about accuracy. Every training document is used twice so that the vectorizer's
min_df=2 keeps its terms.
"""
import sys

sys.dont_write_bytecode = True

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "understanding" / "classification" / "ml"))
sys.path.insert(0, str(ROOT / "tests" / "fixtures"))
import ml_classifier as M  # noqa: E402
import primary_model as P  # noqa: E402
import synthetic_docs as S  # noqa: E402

LABELS = {"invoice": S.invoice_modern, "purchase_order": S.po_sidebar_fr, "shipping_order": S.shipping_order_with_details,
          "goods_received_note": S.grn_modern, "packing_slip": S.packing_slip_two_pages, "credit_note": S.credit_note_original_invoice}
RECEIPT_TEXT = "RECEIPT transaction served by cashier payment method card amount paid change thank you"


def doc_text(reading):
    return M.reading_text(reading)


def build_toy_bundle(directory, min_probability=0.0, with_receipt=False, extra_class=None, features="word", c=10.0):
    """Train on the synthetic documents and save a bundle in `directory`. Returns the directory."""
    texts, labels = [], []
    for label, make in LABELS.items():
        for _ in range(2):
            texts.append(doc_text(make()))
            labels.append(label)
    if with_receipt:
        texts += [RECEIPT_TEXT, RECEIPT_TEXT + " visa"]
        labels += ["receipt", "receipt"]
    if extra_class:
        texts += [f"{extra_class} unique words appear here only", f"{extra_class} unique words appear here only again"]
        labels += [extra_class, extra_class]
    vectorizer, model = P.fit_primary(texts, labels, features, c)
    policy = {"format": P.BUNDLE_FORMAT, "min_probability": min_probability, "policy_name": "test_fixed", "features": features, "C": c,
              "probabilities_calibrated": False}
    report = {"created": "test", "training_data": {"split": "train", "documents_used": len(texts)},
              "training_manifest": [], "validation_manifest": []}
    P.save_bundle(directory, vectorizer, model, policy, report)
    return directory

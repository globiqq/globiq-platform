"""TF-IDF + Logistic Regression document-type classifier (a genuine supervised ML model).

This is a SECOND classification approach, kept completely separate from the rule-based
classifier in ragab_nlp/understanding/ (which is not imported, changed or used here).

Input  : the text produced by Stage 02 Reading (the page "text" of every text_readable
         page, joined). Nothing else: no file name, no folder name, no dataset config name,
         no document id, no label. The label (document type) is used only as the training
         target `y` and, later, to score predictions.
Model  : TfidfVectorizer features (see FEATURE_KINDS) -> LogisticRegression (multinomial).
Output : one of the classes seen in training. There is NO "unresolved" answer: the model
         always picks its most probable known class. It cannot name a type it never saw.

The vectorizer and the model are fitted on TRAINING documents only and saved as two
separate joblib files (see train.py).
"""
import sys

sys.dont_write_bytecode = True

import json
from pathlib import Path

import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion

SEED = 0
VECTORIZER_FILE = "tfidf_vectorizer.joblib"
MODEL_FILE = "logreg_model.joblib"
REPORT_FILE = "training_report.json"

# Candidate feature sets. All lower-case the text, strip accents (French and English), and use
# sublinear term frequency; min_df=2 drops features that occur in a single training document.
#   word      : alphabetic words and word pairs (1-2 grams). Digits are ignored, so ids and amounts
#               do not become features. Captures labels and phrases such as "bon de commande".
#   char      : character 2-5 grams inside word boundaries (char_wb). Robust to inflection, accents
#               and small spelling variation between languages; also sees digits inside words.
#   word+char : both blocks side by side.
FEATURE_KINDS = ("word", "char", "word+char")


def reading_text(reading):
    """Text of all text_readable pages of a Reading result, joined; None if there is none."""
    pages = [p for p in reading.get("pages", []) if p.get("status") == "text_readable"]
    text = "\n".join((p.get("text") or "") for p in pages).strip()
    return text or None


def make_vectorizer(kind):
    common = {"lowercase": True, "strip_accents": "unicode", "sublinear_tf": True, "min_df": 2}
    word = TfidfVectorizer(analyzer="word", ngram_range=(1, 2), token_pattern=r"(?u)\b[^\W\d_]{2,}\b", **common)
    char = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 5), **common)
    if kind == "word":
        return word
    if kind == "char":
        return char
    if kind == "word+char":
        return FeatureUnion([("word", word), ("char", char)])
    raise ValueError(f"unknown feature kind: {kind}")


def make_model(c):
    # lbfgs solves the multinomial (softmax) problem for more than two classes.
    # class_weight='balanced' compensates for classes with fewer training documents.
    return LogisticRegression(C=c, solver="lbfgs", max_iter=3000, class_weight="balanced", random_state=SEED)


def save_artifacts(vectorizer, model, directory):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    joblib.dump(vectorizer, directory / VECTORIZER_FILE)
    joblib.dump(model, directory / MODEL_FILE)


def load_artifacts(directory):
    directory = Path(directory)
    return joblib.load(directory / VECTORIZER_FILE), joblib.load(directory / MODEL_FILE)


def predict_texts(vectorizer, model, texts):
    """[(predicted class, its probability, top-3 [(class, probability)])] for each text."""
    probs = model.predict_proba(vectorizer.transform(texts))
    out = []
    for row in probs:
        order = row.argsort()[::-1][:3]
        top = [(str(model.classes_[i]), round(float(row[i]), 4)) for i in order]
        out.append((top[0][0], top[0][1], top))
    return out


def predict_reading(reading, vectorizer, model):
    """Prediction for one Reading result. status 'no_text' when no page has a readable text layer."""
    text = reading_text(reading)
    if text is None:
        return {"status": "no_text", "predicted_type": None, "probability": None, "top": []}
    label, prob, top = predict_texts(vectorizer, model, [text])[0]
    return {"status": "predicted", "predicted_type": label, "probability": prob, "top": top}


def load_report(directory):
    return json.loads((Path(directory) / REPORT_FILE).read_text(encoding="utf-8"))

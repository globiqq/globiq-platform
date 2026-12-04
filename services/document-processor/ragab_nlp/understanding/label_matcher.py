"""U3 - Label matching.

Recognizes known label texts (config/label_vocabulary.json, English and French)
in the blocks Reading produced and records WHERE they were found. It does not
read the value next to a label and does not decide what a field means; a label
match is only "this block says 'Bill to'".

Match kinds:
  block_exact  the whole block (all lines joined) equals a label
  line_exact   one line of a multi-line block equals a label (e.g. "Number\\nINV-1")
  line_prefix  a line STARTS with a label listed under `prefix_texts` and the rest starts with a digit ("Tax 8%",
               "TVA 20 %"); only labels that declare prefix_texts can match this way (field labels, never titles)

Matching uses the derived matching view (case/accent/punctuation-insensitive);
every match keeps the raw line so evidence can quote the original characters.
"""
import json
import re
from pathlib import Path

from matching_view import block_view, fold


def load_vocabulary(path):
    """Returns (index, raw_config): index maps folded label text -> list of (label_id, kind, language)."""
    config = json.loads(Path(path).read_text(encoding="utf-8"))
    index = {}
    for label in config["labels"]:
        for language, texts in label["texts"].items():
            for text in texts:
                index.setdefault(fold(text), []).append((label["id"], label["kind"], language))
    for key, entries in index.items():  # a text written the same way in two languages says nothing about the language
        if len({language for _, _, language in entries}) > 1:
            index[key] = [(label_id, kind, "shared") for label_id, kind, _ in entries]
    return index, config


def load_prefixes(config):
    """(folded prefix, label_id, kind, language) for the labels that declare prefix_texts."""
    return [(fold(text), label["id"], label["kind"], language)
            for label in config["labels"] for language, texts in label.get("prefix_texts", {}).items() for text in texts]


_DIGIT_START = re.compile(r"^\d")


def match_labels(page, index, prefixes=()):
    """Label matches for one Reading page dict. `prefixes` comes from load_prefixes (optional, additive)."""
    matches = []
    # Provenance: a page without a text_source is a plain Reading page, i.e. native PDF text. OCR blocks say "ocr".
    page_source = page.get("text_source") or "text_layer"
    for b in page["blocks"]:
        if b.get("type") != "text" or not (b.get("text") or "").strip():
            continue
        source = b.get("source") or page_source
        view = block_view(b["text"])
        found = []
        for label_id, kind, language in index.get(view["view"], []):
            found.append((label_id, kind, language, "block_exact", b["text"].strip()))
        if len(view["lines"]) > 1:
            for line in view["lines"]:
                for label_id, kind, language in index.get(line["view"], []):
                    found.append((label_id, kind, language, "line_exact", line["raw"]))
        for line in view["lines"]:
            for prefix, label_id, kind, language in prefixes:
                rest = line["view"][len(prefix):].strip()
                if line["view"].startswith(prefix + " ") and _DIGIT_START.match(rest):
                    found.append((label_id, kind, language, "line_prefix", line["raw"]))
        for label_id, kind, language, how, quote in found:
            matches.append({"label_id": label_id, "kind": kind, "language": language, "match": how,
                            "page_number": page["page_number"], "block_order": b["order"], "quote": quote,
                            "text_source": source})
    return matches

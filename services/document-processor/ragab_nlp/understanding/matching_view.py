"""U1 - Matching view.

Builds a *derived* copy of a block's text that is only used to compare it with
label vocabularies: case-folded, accent-stripped, punctuation turned into
spaces, whitespace collapsed. The raw text is never changed and is never
replaced by this view; every match keeps pointing at the raw block (block order)
so evidence can quote the original characters.

This is not cleaning or normalization of values (amounts, dates, units belong
to Interpretation); the view is for finding labels such as "BILL TO",
"Bon de livraison" or "Credit Note" regardless of case and accents.
"""
import re
import unicodedata

_PUNCT = re.compile(r"[^\w\s]|_", re.UNICODE)
_WS = re.compile(r"\s+")


def fold(text):
    """Case/accent/punctuation-insensitive form used for label matching only."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    stripped = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    return _WS.sub(" ", _PUNCT.sub(" ", stripped.casefold())).strip()


def block_view(raw):
    """The raw text next to its matching views: whole block and each non-empty line."""
    lines = [ln for ln in (raw or "").splitlines() if ln.strip()]
    return {"raw": raw, "view": fold(raw),
            "lines": [{"raw": ln.strip(), "view": fold(ln)} for ln in lines]}

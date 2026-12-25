"""Controlled, individually switchable text normalization.

Design rules (from the research plan):
* Product codes are strings and are never altered, so 6-digit tokens keep their leading zeros.
* Units and specification tokens (``kg``, ``m2``, ``m3``, ``%``-less numbers) are not destroyed.
* Every transformation is a named option so notebooks can run controlled ablations.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

# ----------------------------------------------------------------------------- boilerplate
# Order matters: specific templates first, then exactly ONE generic leading "Synthetic " marker. The generator
# sometimes emits "Synthetic Synthetic staple-fibre ..." where the second word is genuine material vocabulary.
BOILERPLATE_PATTERNS = [
    (re.compile(r"\bSynthetic demo listing\.?\s*", re.I), ""),
    (re.compile(r"\bSynthetic demo (?:supplier|importer) in [^.]+\.\s*", re.I), ""),
    (re.compile(r"\bFictional (?:supplier|importer) profile for [^.]+\.\s*", re.I), ""),
    (re.compile(r"\b(?:Demo )?[Pp]ortfolio focus:[^.]*\.?\s*", re.I), ""),
    (re.compile(r"^\s*Synthetic trade sample for\s+", re.I), ""),
    (re.compile(r"^\s*Synthetic\s+", re.I), ""),
]


def strip_boilerplate(text: str | None) -> str:
    """Remove generator templates ("Synthetic demo listing.", "Synthetic trade sample for ...")."""
    if not text:
        return ""
    for pattern, repl in BOILERPLATE_PATTERNS:
        text = pattern.sub(repl, text)
    return re.sub(r"\s+", " ", text).strip()


# ----------------------------------------------------------------------------- Arabic
_ARABIC_DIACRITICS = re.compile("[ً-ٰٟۖ-ۭ]")
_ARABIC_MAP = str.maketrans({
    "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",   # alef variants -> bare alef
    "ى": "ي",                                                                 # alef maqsura -> ya
    "ؤ": "و", "ئ": "ي",                                             # hamza on waw / ya
    "ی": "ي", "ک": "ك",                                             # Persian ya / kaf
    "ـ": None,                                                                     # tatweel
    "،": " ", "؛": " ", "؟": " ",                                        # Arabic punctuation
})
_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")


def normalize_arabic(text: str, *, ta_marbuta: bool = False) -> str:
    """Fold common Arabic orthographic variants. Latin text and digits are untouched except digit script."""
    text = _ARABIC_DIACRITICS.sub("", text).translate(_ARABIC_MAP).translate(_DIGITS)
    if ta_marbuta:
        text = text.replace("ة", "ه")
    return text


def has_arabic(text: str) -> bool:
    return any("؀" <= ch <= "ۿ" for ch in text)


# ----------------------------------------------------------------------------- tokenization
_TOKEN = re.compile(r"[0-9a-z؀-ۿ]+", re.I)
STOPWORDS = frozenset("""a an and are as at be by for from in into is it its of on or that the their this to with
without whether not than other such per""".split())
_STEM_SUFFIXES = (("ies", "y"), ("sses", "ss"), ("ches", "ch"), ("shes", "sh"), ("xes", "x"), ("ses", "s"),
                  ("s", ""))


def light_stem(token: str) -> str:
    """Tiny deterministic plural stripper. Digits, short tokens and -ss/-us/-is words are left alone."""
    if len(token) <= 3 or token.isdigit() or any(ch.isdigit() for ch in token):
        return token
    if token.endswith(("ss", "us", "is")):
        return token
    for suffix, repl in _STEM_SUFFIXES:
        if token.endswith(suffix) and len(token) - len(suffix) >= 3:
            return token[: -len(suffix)] + repl
    return token


@dataclass(frozen=True)
class NormConfig:
    """Switchable normalization steps. ``name`` labels the variant in result tables."""
    name: str = "N1"
    lowercase: bool = True
    strip_punct: bool = True          # tokenization on alphanumerics; keeps digits (codes) intact
    nes_token: bool = True            # "n.e.s." -> "nes" instead of three one-letter tokens
    arabic: bool = True               # fold Arabic orthographic variants
    stem: bool = False
    stopwords: bool = False
    min_token_len: int = 1

    def with_(self, **changes) -> "NormConfig":
        data = {**self.__dict__, **changes}
        return NormConfig(**data)


N0 = NormConfig("N0_raw", strip_punct=True, nes_token=False, arabic=False)           # lowercase + alnum split only
N1 = NormConfig("N1_basic")                                                          # + n.e.s. token + Arabic folding
N2 = N1.with_(name="N2_stem", stem=True)
N3 = N1.with_(name="N3_stem_stop", stem=True, stopwords=True)
NORMALIZATIONS = {c.name: c for c in (N0, N1, N2, N3)}


def tokenize(text: str | None, cfg: NormConfig = N1) -> list[str]:
    if not text:
        return []
    text = unicodedata.normalize("NFKC", str(text))
    if cfg.lowercase:
        text = text.lower()
    if cfg.nes_token:
        text = re.sub(r"\bn\.e\.s\.?", " nes ", text)
    if cfg.arabic:
        text = normalize_arabic(text)
    text = text.replace("_", " ")
    tokens = _TOKEN.findall(text) if cfg.strip_punct else text.split()
    out = []
    for token in tokens:
        if cfg.stopwords and token in STOPWORDS:
            continue
        if cfg.stem:
            token = light_stem(token)
        if len(token) >= cfg.min_token_len:
            out.append(token)
    return out


def normalize_text(text: str | None, cfg: NormConfig = N1) -> str:
    return " ".join(tokenize(text, cfg))


# ----------------------------------------------------------------------------- product codes
_CODE_TOKEN = re.compile(r"(?<![0-9])(\d{4}(?:[.\s]?\d{2})?)(?![0-9])")


def extract_code_candidates(text: str | None) -> list[str]:
    """Find 4-digit (heading) or 6-digit (subheading) product-code candidates as *strings*.

    "0203.29" -> "020329", "HS 030342" -> "030342", "6403" -> "6403". Leading zeros are preserved because
    the match is textual; a bare ``20230`` (a code with its leading zero dropped) is deliberately NOT repaired.
    """
    if not text:
        return []
    text = normalize_arabic(unicodedata.normalize("NFKC", str(text)))
    found = []
    for match in _CODE_TOKEN.finditer(text):
        code = re.sub(r"[.\s]", "", match.group(1))
        if len(code) in (4, 6) and code not in found:
            found.append(code)
    return found


# ----------------------------------------------------------------------------- edit distance / spelling
def damerau_levenshtein(a: str, b: str, limit: int | None = None) -> int:
    """Optimal-string-alignment distance (adjacent transposition counts as one edit)."""
    if a == b:
        return 0
    la, lb = len(a), len(b)
    if limit is not None and abs(la - lb) > limit:
        return limit + 1
    prev2 = None
    prev = list(range(lb + 1))
    for i in range(1, la + 1):
        cur = [i] + [0] * lb
        for j in range(1, lb + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        prev2, prev = prev, cur
    return prev[lb]


@dataclass
class VocabSpeller:
    """Query-side spelling correction against the *indexed* vocabulary (deterministic, no external data).

    Tokens already in the vocabulary, numeric/code-like tokens, Arabic tokens and tokens shorter than
    ``min_len`` are never altered. Ties on distance are broken by higher document frequency, then alphabetically.
    """
    doc_freq: dict[str, int]
    min_len: int = 4
    max_dist_short: int = 1       # tokens of length 4-6
    max_dist_long: int = 2        # tokens of length >= 7
    _by_len: dict[int, list[str]] = field(default_factory=dict, repr=False)

    def __post_init__(self):
        for token in sorted(self.doc_freq):
            self._by_len.setdefault(len(token), []).append(token)

    def correct(self, token: str) -> str:
        if token in self.doc_freq or len(token) < self.min_len or any(ch.isdigit() for ch in token) or has_arabic(token):
            return token
        limit = self.max_dist_long if len(token) >= 7 else self.max_dist_short
        best = None
        for length in range(len(token) - limit, len(token) + limit + 1):
            for cand in self._by_len.get(length, ()):
                dist = damerau_levenshtein(token, cand, limit)
                if dist > limit:
                    continue
                key = (dist, -self.doc_freq[cand], cand)
                if best is None or key < best[0]:
                    best = (key, cand)
        return best[1] if best else token

    def correct_tokens(self, tokens: list[str]) -> list[str]:
        return [self.correct(t) for t in tokens]

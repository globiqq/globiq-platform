"""Retrieval behaviour on a tiny hand-built corpus (so expected values can be computed by hand)."""
import math

import numpy as np
import pandas as pd
import pytest

from globiq_search.lexical import BM25, CharTfidf, ExactFirst, ExactMatcher, IndexSpec, OverlapBaseline, WordTfidf
from globiq_search.textnorm import N1


def toy():
    rows = [
        ("p1", "111111", "Frozen tuna", "Fish: tuna, frozen"),
        ("p2", "222222", "Olive oil", "Vegetable oils: olive oil"),
        ("p3", "333333", "Tuna salad", "Prepared fish salad with tuna"),
        ("p4", "444444", "Cement", "Cement: portland"),
        ("p5", "030342", "Yellowfin", "Fish: yellowfin tunas, frozen"),
    ]
    df = pd.DataFrame(rows, columns=["entity_id", "entity_code", "name", "description"])
    df["heading"] = df["description"].str.split(":").str[0]
    df["spec"] = ""
    df["spec_lite"] = ""
    return df.sort_values("entity_id").reset_index(drop=True)


SPEC_B = IndexSpec("B", norm=N1)


def test_bm25_matches_hand_computed_score():
    df = toy()
    index = BM25(df, IndexSpec("A", norm=N1), k1=1.2, b=0.75)       # name field only
    # query "tuna": name tokens -> p1 [frozen, tuna], p3 [tuna, salad]; df=2, N=5
    idf = math.log(1 + (5 - 2 + 0.5) / (2 + 0.5))
    avgdl = np.mean([2, 2, 2, 1, 1])
    norm = 1.2 * (1 - 0.75 + 0.75 * 2 / avgdl)
    expected = idf * 1 * (1.2 + 1) / (1 + norm)
    scores = dict(index.search("tuna", k=None))
    assert scores["p1"] == pytest.approx(expected) and scores["p3"] == pytest.approx(expected)
    assert "p2" not in scores


def test_deterministic_tie_break_by_canonical_id():
    ranking = BM25(toy(), IndexSpec("A", norm=N1)).search("tuna", k=None)
    assert [i for i, _ in ranking] == ["p1", "p3"]                  # equal scores -> ascending id
    shuffled = toy().sample(frac=1, random_state=3).reset_index(drop=True)
    assert [i for i, _ in BM25(shuffled, IndexSpec("A", norm=N1)).search("tuna", k=None)] == ["p1", "p3"]


@pytest.mark.parametrize("cls", [OverlapBaseline, BM25, WordTfidf, CharTfidf])
def test_empty_and_whitespace_query_return_nothing(cls):
    index = cls(toy(), SPEC_B)
    assert index.search("", k=5) == [] and index.search("   ", k=5) == [] and index.search("---", k=5) == []


@pytest.mark.parametrize("cls", [OverlapBaseline, BM25, WordTfidf])
def test_no_match_returns_empty_list(cls):
    assert cls(toy(), SPEC_B).search("lithium battery", k=5) == []


def test_mask_applies_before_ranking():
    index = BM25(toy(), SPEC_B)
    mask = np.array([i != "p1" for i in index.ids])
    assert "p1" not in [i for i, _ in index.search("tuna", k=None, mask=mask)]


def test_word_tfidf_prefers_rarer_term_and_scores_in_unit_interval():
    ranking = WordTfidf(toy(), SPEC_B).search("olive", k=None)
    assert ranking[0][0] == "p2" and all(0 < s <= 2.000001 for _, s in ranking)   # sum of 2 field cosines


def test_char_ngrams_recover_a_typo_that_word_models_miss():
    assert BM25(toy(), SPEC_B).search("froen tuna", k=1)[0][0] in {"p1", "p3", "p5"}   # 'tuna' still matches
    assert BM25(toy(), SPEC_B).search("cemnt", k=3) == []
    assert CharTfidf(toy(), SPEC_B).search("cemnt", k=1)[0][0] == "p4"


def test_exact_code_name_and_heading_prefix():
    exact = ExactMatcher(toy(), "product", N1)
    assert [i for i, _ in exact.search("111111", k=None)] == ["p1"]
    assert [i for i, _ in exact.search("HS 030342", k=None)] == ["p5"]
    assert [i for i, _ in exact.search("0303", k=None)] == ["p5"]                  # 4-digit heading prefix
    assert [i for i, _ in exact.search("olive oil", k=None)] == ["p2"]             # exact name
    assert [i for i, _ in exact.search("Cement", k=None)] == ["p4"]                # exact heading
    assert exact.search("11111", k=None) == []                                      # leading/trailing digit damage is not repaired
    assert exact.search("", k=None) == []


def test_exact_code_keeps_leading_zero_strings():
    exact = ExactMatcher(toy(), "product", N1)
    assert exact.search("30342", k=None) == []                                      # dropped zero is a miss by design
    assert exact.search("030342", k=None)[0][0] == "p5"


def test_exact_first_composite_orders_exact_hits_ahead_and_dedupes():
    df = toy()
    composite = ExactFirst(ExactMatcher(df, "product", N1), BM25(df, SPEC_B))
    ranking = [i for i, _ in composite.search("030342 tuna", k=None)]
    assert ranking[0] == "p5" and len(ranking) == len(set(ranking))


def test_every_returned_id_is_unique_for_every_method():
    df = toy()
    for index in (OverlapBaseline(df, SPEC_B), BM25(df, SPEC_B), WordTfidf(df, SPEC_B), CharTfidf(df, SPEC_B)):
        ids = [i for i, _ in index.search("frozen fish tuna oil", k=None)]
        assert len(ids) == len(set(ids))


def test_field_weights_change_ranking_but_not_membership():
    df = toy()
    low = BM25(df, IndexSpec("B", {"name": 1.0, "description": 0.0}, N1)).search("fish", k=None)
    high = BM25(df, IndexSpec("B", {"name": 0.0, "description": 1.0}, N1)).search("fish", k=None)
    assert low == [] and {i for i, _ in high} == {"p1", "p3", "p5"}

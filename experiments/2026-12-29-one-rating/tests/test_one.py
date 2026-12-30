import os
import sys
import types

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import one_fit as F  # noqa: E402
import one_read as R  # noqa: E402
import one_report as P  # noqa: E402

pair_fit = F.pair_fit


def card(name, overall, n=9000, **rates):
    return {"name": name, "colors": ["G"], "mana_cost": "{1}{G}", "cmc": 2, "types": ["Creature"], "tags": [],
            "deck_colors": {"All Decks": {"gihwr": overall, "samples": n}, **{k: {"gihwr": v, "samples": m} for k, (v, m) in rates.items()}}}


def test_trio_fit_pools_every_deck_with_both_colors():
    assert F.around("BG") == ["BG", "WBG", "UBG", "BRG"]
    c = card("X", 55, BG=(60, 100), WBG=(56, 300), UBG=(50, 100), WUB=(70, 900))
    assert F.pooled(c, "BG") == {"gihwr": pytest.approx(55.6), "samples": 500}
    assert F.pooled(c, "UR") == {}


def test_without_three_color_decks_trio_fit_is_pair_fit():
    cards = [card("X", 55, BG=(60, 900)), card("Y", 57, BG=(56, 2000), UG=(58, 700))]
    pair, trio = pair_fit.fit(cards), F.trio_fit(cards)
    assert {n: {p: pytest.approx(x) for p, x in by.items()} for n, by in pair.items()} == trio


def test_values_with_one_table_is_pair_fits():
    rng = np.random.default_rng(3)
    n, cards = 24000, 20
    points = np.column_stack([rng.normal(size=(cards, len(pair_fit.PAIRS))), np.zeros(cards)])
    deck, hand, draw = np.full((n, cards), 1, np.uint8), np.zeros((n, cards), np.uint8), np.zeros((n, cards), np.uint8)
    order = rng.permuted(np.tile(np.arange(cards), (n, 1)), axis=1)
    np.put_along_axis(hand, order[:, :5], 1, 1)
    np.put_along_axis(draw, order[:, 5:9], 1, 1)
    pair = rng.integers(0, len(pair_fit.PAIRS), n)
    d = {"deck": deck, "opening_hand": hand, "drawn": draw, "won": rng.random(n) < 0.5 + 0.04 * (hand * points.T[pair]).sum(1),
         "draft": np.repeat(np.arange(n // 4), 4).astype(str), "skill": np.full(n, 55.0), "play": rng.random(n) < 0.5, "names": [f"c{i}" for i in range(cards)]}
    at = np.ones(n, bool)
    one, old = F.values(d, at, [points], pair), pair_fit.values(d, at, points, pair)
    assert one[0] == old[0] and np.allclose(one[1], old[1]) and np.allclose(one[2], old[2])
    other = np.column_stack([rng.normal(size=(cards, len(pair_fit.PAIRS))), np.zeros(cards)])
    _, v, C = F.values(d, at, [points, other], pair)
    assert abs(v[-2] - old[1][-1]) < 3 * C[-2, -2] ** 0.5 and abs(v[-1]) < 4 * C[-1, -1] ** 0.5


FITS = {"Fits": {"BG": 4.0}, "Doesn't": {"BG": -4.0}}
METRICS = types.SimpleNamespace(get_metrics=lambda *_: (55.0, 4.0))


def test_one_rating_reaches_every_step_and_goes_away():
    from src.advisor import deck_builder, deck_scorer
    from src.advisor.engine import DraftAdvisor

    fits, bad = card("Fits", 55, BG=(50, 5000)), card("Doesn't", 57, BG=(63, 5000))
    before = deck_builder.get_card_rating, deck_scorer.get_card_rating, DraftAdvisor._calculate_base_score
    advisor = DraftAdvisor(METRICS, [])
    advisor.main_colors, advisor.main_archetype = ["G", "B"], "BG"
    assert advisor._calculate_base_score(bad) > advisor._calculate_base_score(fits)
    with A.one_rating(FITS):
        for rating in (deck_builder.get_card_rating, deck_scorer.get_card_rating):
            assert rating(fits, ["G", "B"], METRICS) == 59.0 and rating(bad, ["B", "G"], METRICS) == 53.0
            assert rating(fits, ["All Decks"], METRICS) == rating(fits, ["U", "G"], METRICS) == 55.0
        assert advisor._calculate_base_score(fits) == advisor._score_from_wr(59.0)
        advisor.main_colors = []
        assert advisor._calculate_base_score(fits) == advisor._score_from_wr(55.0)
        spells = [{**fits, "name": f"P{i}"} for i in range(22)] + [fits, bad]
        assert "Fits" in {c["name"] for c in deck_builder.build_variant_consistency(spells, ["B", "G"], METRICS)}
        assert "Doesn't" not in {c["name"] for c in deck_builder.build_variant_consistency(spells, ["B", "G"], METRICS)}
    assert (deck_builder.get_card_rating, deck_scorer.get_card_rating, DraftAdvisor._calculate_base_score) == before


def test_an_unrated_card_is_as_shipped():
    from src.advisor import deck_scorer

    c = card("Fits", 0.0, BG=(60, 5000))
    shipped = deck_scorer.get_card_rating(c, ["B", "G"], METRICS)
    with A.one_rating(FITS):
        assert deck_scorer.get_card_rating(c, ["B", "G"], METRICS) == shipped


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert R.lean_read.PAIRS is R.PAIRS and R.set_read.PAIRS is R.PAIRS


UP, FLAT, DOWN, WIDE = [[0.2, 0.05]] * 2, [[0.0, 0.03]] * 2, [[-0.2, 0.05]] * 2, [[0.0, 0.2]] * 2
OK, NO = "REAL BUT SMALL", "NOT SETTLED"


@pytest.mark.parametrize("deck,one,trios,one_deck,trio_one,wedge,want", [
    (OK, OK, OK, FLAT, FLAT, FLAT, "one-rating"), (OK, OK, OK, DOWN, FLAT, FLAT, "deck-score"), (OK, NO, OK, UP, UP, UP, "deck-score"),
    (OK, OK, OK, FLAT, FLAT, UP, "one-rating-trios"), (OK, OK, OK, FLAT, UP, FLAT, "one-rating-trios"), (OK, OK, OK, FLAT, WIDE, UP, "one-rating"),
    (OK, OK, NO, FLAT, UP, UP, "one-rating"), (NO, NO, OK, FLAT, UP, UP, None)])
def test_choice(deck, one, trios, one_deck, trio_one, wedge, want):
    assert P.choice({"deck-score": deck, "one-rating": one, "one-rating-trios": trios}, one_deck, trio_one, wedge) == want

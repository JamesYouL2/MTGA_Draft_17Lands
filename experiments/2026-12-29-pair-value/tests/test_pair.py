import copy
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import pair_fit as F  # noqa: E402
import pair_read as R  # noqa: E402
import pair_report as P  # noqa: E402


def card(name, overall, colors="G", **pairs):
    return {"name": name, "colors": list(colors), "mana_cost": "{1}" + "".join(f"{{{c}}}" for c in colors), "cmc": 2,
            "types": ["Creature"], "tags": [], "rarity": "common", "count": 1,
            "deck_colors": {"All Decks": {"gihwr": overall, "samples": 9000},
                            **{k: {"gihwr": v, "samples": 3000} for k, v in pairs.items()}}}


CARDS = [card("Good in BG", 56, BG=62, UG=58), card("Bad in BG", 58, BG=58, UG=62), card("Even", 55, BG=59, UG=59)]


def test_a_strong_pair_lifts_no_card():
    fits = F.fit(CARDS)
    assert fits["Good in BG"]["BG"] == pytest.approx(0.75 * (6 - 10 / 3))  # 3,000 games of 3,000 + 1,000
    assert sum(fits[c["name"]]["BG"] for c in CARDS) == pytest.approx(0)
    lifted = copy.deepcopy(CARDS)
    for c in lifted:
        c["deck_colors"]["BG"]["gihwr"] += 5
    assert F.fit(lifted)["Even"]["BG"] == pytest.approx(fits["Even"]["BG"])


def test_deck_pair_is_the_two_most_played_colors():
    colors = np.array([[0, 0, 0, 0, 1], [0, 1, 0, 0, 0], [0, 0, 1, 0, 0], [0, 0, 1, 0, 1]], bool)
    decks = np.array([[5, 4, 1, 0], [3, 1, 0, 6], [6, 0, 0, 0]])
    assert [(F.PAIRS + [""])[i] for i in F.deck_pairs(decks, colors)] == ["UG", "BG", ""]
    assert F.in_order("GB") == "BG" and F.in_order("G") == ""


class Metrics:
    def get_metrics(self, *_):
        return 55.0, 4.0


def features(fits=None, colors=("G", "B")):
    from src.advisor import deck_scorer

    f = A.with_fit(fits) if fits is not None else deck_scorer.deck_features
    return f(CARDS, list(colors), 40, Metrics())


def test_no_fit_is_the_shipped_deck_score():
    assert features({}) == features()


def test_a_deck_gains_its_cards_fit_to_its_own_pair():
    fits = {"Good in BG": {"BG": 3.0, "UG": -9.0}}
    assert features(fits)["card_quality"] - features()["card_quality"] == pytest.approx(1.0 / 4.0)
    assert features(fits, ("U", "G"))["card_quality"] - features()["card_quality"] == pytest.approx(-3.0 / 4.0)


def test_value_to_the_deck_moves_and_nothing_stays_changed():
    from src.advisor import deck_scorer, engine

    before = deck_scorer.deck_features, engine.marginal_values
    pool = [card(f"P{i}", 57, "BG"[i % 2]) for i in range(16)]
    pack = CARDS[:2]
    plain = engine.marginal_values(pack, pool, Metrics())
    with A.valuing({}):
        assert engine.marginal_values(pack, pool, Metrics()) == plain
    with A.valuing(F.fit(CARDS)):
        assert deck_scorer.deck_features is before[0]  # only while value to the deck runs
        moved = engine.marginal_values(pack, pool, Metrics())
    assert plain["Bad in BG"] > plain["Good in BG"] and moved["Good in BG"] > moved["Bad in BG"]
    assert (deck_scorer.deck_features, engine.marginal_values) == before


def test_a_failure_stops_the_run():
    from src.advisor import engine

    with A.valuing({}), pytest.raises(SystemExit):
        engine.marginal_values(CARDS, [], None)


def test_predicted_is_the_earlier_one():
    rng = np.random.default_rng(1)
    X = np.column_stack([np.ones(30), rng.normal(size=30)])
    v, C, at = X[:20, 1] * 0.3 + rng.normal(size=20) * 0.2, np.diag(rng.uniform(0.001, 0.02, 20)), np.arange(20)
    old, new = R.lean_read.predicted(None, v, C, X, at), R.predicted(v, C, X, at)
    for a, b in zip(old, new):
        assert np.allclose(a, b)
    assert np.allclose(new[3] @ v, new[0])


def test_the_draw_finds_what_fit_is_worth(monkeypatch):
    """Games where a card seen wins 4% more for each point of fit to the deck's pair, and nothing else counts."""
    import luck

    monkeypatch.setattr(luck, "CHUNK", 7001)
    rng = np.random.default_rng(2)
    n, cards = 40000, 30
    points = np.column_stack([rng.normal(size=(cards, len(F.PAIRS))), np.zeros(cards)])
    deck = np.full((n, cards), 1, np.uint8)
    order = rng.permuted(np.tile(np.arange(cards), (n, 1)), axis=1)
    hand, draw = np.zeros_like(deck), np.zeros_like(deck)
    np.put_along_axis(hand, order[:, :5], 1, 1)
    np.put_along_axis(draw, order[:, 5:9], 1, 1)
    pair = rng.integers(0, len(F.PAIRS), n)
    p = 0.5 + 0.04 * ((hand + draw) * points.T[pair]).sum(1)
    d = {"deck": deck, "opening_hand": hand, "drawn": draw, "won": rng.random(n) < p, "draft": np.repeat(np.arange(n // 4), 4).astype(str),
         "skill": np.full(n, 55.0), "play": rng.random(n) < 0.5, "names": [f"c{i}" for i in range(cards)]}
    names, v, C = F.values(d, np.ones(n, bool), points, pair)
    assert len(v) == len(names) + 1
    want = 4 * (5 / 30 + 4 / 25 * 25 / 30)  # 4 points, for the share of a card's copies seen
    assert abs(v[-1] - want) < 4 * C[-1, -1] ** 0.5 and C[-1, -1] ** 0.5 < want / 5
    # and with no fit at all, the cards' own worths are luck.values'
    old, new = luck.values(d, np.ones(n, bool)), F.values(d, np.ones(n, bool), 0 * points, pair)
    assert np.allclose(old[1], new[1][:-1], atol=1e-6) and np.allclose(old[2], new[2][:-1, :-1], atol=1e-6)


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert R.lean_read.PAIRS is R.PAIRS and R.set_read.PAIRS is R.PAIRS


@pytest.mark.parametrize("m,want", [((0.4, 0.31), "WORKS"), ((0.4, 0.15), "REAL BUT SMALL"), ((0.05, 0.4), "NOT SETTLED"),
                                    ((0.05, 0.1), "DROP IT"), ((-0.3, 0.4), "DROP IT")])
def test_verdict(m, want):
    assert P.verdict([[m[0], 0.05], [m[1], 0.05]] if want != "NOT SETTLED" else [[m[0], 0.2], [m[1], 0.05]]) == want

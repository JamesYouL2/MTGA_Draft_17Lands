import os
import sys
import types

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import strength_read as R  # noqa: E402
import strength_report as P  # noqa: E402

FITS = {"X": {"BG": 2.0, "UG": -1.0}}


def test_scaled():
    assert A.scaled(FITS, 0.5) == {"X": {"BG": 1.0, "UG": -0.5}} and FITS["X"]["BG"] == 2.0


@pytest.mark.parametrize("name,strength", A.STRENGTHS.items())
def test_each_arm_uses_its_own_strength_in_drafting_and_in_the_deck(name, strength, monkeypatch):
    from src.advisor import deck_scorer, engine

    card = {"name": "X", "colors": ["G"], "cmc": 2, "types": ["Creature"], "tags": [], "deck_colors": {"All Decks": {"gihwr": 55.0}}}
    metrics = types.SimpleNamespace(get_metrics=lambda *_: (55.0, 4.0))
    score = lambda *_: deck_scorer.deck_features([card], ["B", "G"], 40, metrics)["card_quality"]  # noqa: E731
    monkeypatch.setattr(A.full, "fits_of", lambda app: FITS)
    monkeypatch.setattr(engine, "marginal_values", score)
    app = types.SimpleNamespace(advise=lambda *_: engine.marginal_values(), build=score)
    arm = next(a for a in A.EXPERIMENT.arms if a.name == name)
    want = pytest.approx(strength * 2.0 / 4.0)
    assert arm.draft.call(app, [], [], 1, 1) == want and arm.deck.call(app, []) == want
    assert score() == 0.0


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert R.pair_read.PAIRS is R.PAIRS and R.pair_read.lean_read.PAIRS is R.PAIRS and R.pair_read.set_read.PAIRS is R.PAIRS


def test_the_others_need_more():
    r = [[0.21, 0.1], [0.35, 0.05]]
    assert P.verdict(r, P.Z) == "REAL BUT SMALL" and P.verdict(r, P.Z_OTHERS) == "NOT SETTLED"


UP, FLAT, DOWN = [[0.2, 0.05]] * 2, [[0.05, 0.05]] * 2, [[-0.05, 0.05]] * 2


@pytest.mark.parametrize("main,low,high,less_low,less_high,want", [
    ("WORKS", "WORKS", "WORKS", FLAT, FLAT, "fit-55"), ("REAL BUT SMALL", "WORKS", "DROP IT", UP, DOWN, "fit-35"),
    ("REAL BUT SMALL", "NOT SETTLED", "DROP IT", UP, DOWN, "fit-55"), ("NOT SETTLED", "REAL BUT SMALL", "DROP IT", FLAT, DOWN, "fit-35"),
    ("DROP IT", "NOT SETTLED", "DROP IT", FLAT, FLAT, None)])
def test_choice(main, low, high, less_low, less_high, want):
    assert P.choice({"fit-55": main, "fit-35": low, "fit-75": high}, {"fit-35": less_low, "fit-75": less_high}) == want

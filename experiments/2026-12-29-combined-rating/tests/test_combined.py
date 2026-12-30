import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import combined_read as R  # noqa: E402
import combined_report as P  # noqa: E402
import rates  # noqa: E402

PLAIN = {"rate": 1.0, "kinds": [0.0] * 8, "drawn": 0.0, "opening": 0.0}


def card(name, gihwr=55.0, n=9000, iwd=0.0, ohwr=None, colors="G", rarity="common", types=("Creature",), **pairs):
    return {"name": name, "colors": list(colors), "rarity": rarity, "types": list(types),
            "deck_colors": {"All Decks": {"gihwr": gihwr, "samples": n, "iwd": iwd, "ohwr": gihwr if ohwr is None else ohwr},
                            **{k: {"gihwr": v, "samples": 500} for k, v in pairs.items()}}}


def test_gaps_start_at_the_average_spell_and_shrink_with_few_games():
    cards = [card("A", iwd=6, n=500), card("B", iwd=0, n=500), card("C", iwd=3, n=9000, ohwr=57), card("Land", iwd=40, types=("Land",))]
    g = rates.gaps(cards)
    assert set(g) == {"A", "B", "C"}
    assert g["A"][0] == pytest.approx(1.5) and g["B"][0] == pytest.approx(-1.5) and g["C"][0] == pytest.approx(0)
    assert g["C"][1] == pytest.approx(9000 / 10500 * (2 - 1.8))


def test_a_missing_gap_counts_as_none():
    c = card("A")
    del c["deck_colors"]["All Decks"]["iwd"], c["deck_colors"]["All Decks"]["ohwr"]
    assert rates.gaps([c, card("B", iwd=2), card("C", iwd=4)])["A"] == (0.0, 0.0)
    unknown = card("A", iwd=0.0)
    unknown["deck_colors"]["All Decks"]["gnswr"] = 0.0
    assert rates.gaps([unknown, card("B", iwd=2), card("C", iwd=4)])["A"] == (0.0, 0.0)


def test_kinds_arm_is_the_correction_already_measured():
    lean = A.load("lean_arms", "2026-12-29-lean-and-rarity")
    make = lambda: [card("W", 57, 4000, colors="W", rarity="rare", WG=60.0), card("U", 55, 9000, colors="U"), card("UR", 56, 700, colors="UR", rarity="uncommon"),  # noqa: E731
                    card("L", 58, 9000, colors="", types=("Land",))]
    ours, theirs = make(), make()
    how = rates.amounts("kinds", "NEO")
    rates.correct(ours, how)
    lean.correct(theirs, how["kinds"])
    assert ours == theirs


def test_moves_keep_the_average_and_leave_lands_and_estimates():
    cards = [card("A", 60, 3000, iwd=5, WG=62.0), card("B", 52, 9000, iwd=-2), card("L", 58, types=("Land",)), card("New", 0.0)]
    cards[3]["deck_colors"]["All Decks"]["gihwr_estimate"] = 57.0
    before = sum(c["deck_colors"]["All Decks"]["gihwr"] * c["deck_colors"]["All Decks"]["samples"] for c in cards[:2])
    rates.correct(cards, {**PLAIN, "rate": 0.6, "drawn": 0.5})
    assert sum(c["deck_colors"]["All Decks"]["gihwr"] * c["deck_colors"]["All Decks"]["samples"] for c in cards[:2]) == pytest.approx(before, abs=100)
    assert cards[2]["deck_colors"]["All Decks"]["gihwr"] == 58 and cards[3]["deck_colors"]["All Decks"] == {**cards[3]["deck_colors"]["All Decks"], "gihwr": 0.0, "gihwr_estimate": 57.0}
    a = cards[0]["deck_colors"]
    assert a["WG"]["gihwr"] - 62 == pytest.approx(a["All Decks"]["gihwr"] - 60)  # fit to the pair doesn't move


def test_every_set_has_amounts():
    for kind in ("kinds", "gaps"):
        for s in A.SETS:
            x = rates.amounts(kind, s)
            assert len(x["kinds"]) == 8 and (kind == "kinds" or (0.4 < x["rate"] < 0.8 and x["drawn"] > 0 and x["opening"] > 0))


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert R.one_read.PAIRS is R.PAIRS and R.set_read.PAIRS is R.PAIRS and R.lean_read.PAIRS is R.PAIRS


def test_the_graders_see_a_decks_mean_gaps():
    cards = [card("Good", 57, 9000, iwd=8), card("Bad // Side", 55, 9000, iwd=0), card("Forest", types=("Land",))]
    R.one_read.RATINGS.update({1: cards, 2: cards})
    try:
        R.ready(["Good", "Bad", "Forest"])
        got = R.one_read.mean_fits(np.array([[2, 0, 9], [1, 1, 9]], np.float32), ["BG", "UR"], 1)
        up = 9000 / 9500 * 4
        assert got.shape == (2, 4) and got[:, 2] == pytest.approx([up, 0]) and R.one_read.KINDS == R.FITS + R.GAPS
    finally:
        R.one_read.RATINGS.clear()


UP, SMALL, FLAT, DOWN = [[0.3, 0.05]] * 2, [[0.08, 0.02]] * 2, [[0.0, 0.03]] * 2, [[-0.2, 0.05]] * 2


def test_the_rule():
    assert P.step(UP) and P.step(SMALL) and not P.step(FLAT) and not P.step([UP[0], FLAT[0]])
    assert P.step(UP, 0.1) and not P.step(SMALL, 0.1)
    assert P.trios(UP, FLAT) and P.trios(FLAT, UP) and not P.trios(FLAT, FLAT) and not P.trios(DOWN, UP)

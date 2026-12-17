"""Deck facts (judge3.py) and the feature step (meas_features.py)."""

import os
import subprocess
import sys
from types import SimpleNamespace

import judge3
import meas_features

from conftest import EXP


class FakeApp:
    """Cards carry their own symbols, quality and mana value."""

    metrics = SimpleNamespace(get_metrics=lambda deck, field: (55.0, 5.0))

    @staticmethod
    def color_requirements(card):
        return tuple(frozenset(s) for s in card["sym"])

    @staticmethod
    def gihwr(card):
        return card.get("g", 0.0)

    @staticmethod
    def get_functional_cmc(card):
        return card["cmc"]


def spell(sym, cmc=2, g=55.0, count=1, types=("Creature",)):
    return {"sym": sym, "cmc": cmc, "g": g, "count": count, "types": list(types), "tags": []}


def test_top_two_breaks_ties_in_wubrg_order():
    # U and B both have two copies; W has three.
    spells = [spell(["W"], count=3), spell(["B"], count=2), spell(["U"], count=2)]
    assert judge3.top_two(FakeApp, spells) == ["W", "U", "B"]


SEED_SCRIPT = """
import sys
from types import SimpleNamespace
sys.path.insert(0, sys.argv[1])
import judge3

class App:
    metrics = SimpleNamespace(get_metrics=lambda deck, field: (55.0, 5.0))
    color_requirements = staticmethod(lambda c: tuple(frozenset(x) for x in c["sym"]))
    gihwr = staticmethod(lambda c: 55.0)
    get_functional_cmc = staticmethod(lambda c: 2)

# Gold cards: a set of one card's colors iterates in hash order.
s = [{"sym": sym, "count": n, "types": ["Creature"], "tags": []}
     for sym, n in (([["W"], ["U"]], 2), ([["B"], ["R"], ["G"]], 2), ([["U"]], 1), ([["R"]], 1))]
print(judge3.top_two(App, s), judge3.spell_facts(App, s)["off2_spells"])
"""


def test_facts_dont_depend_on_the_hash_seed():
    outs = set()
    for seed in map(str, range(12)):
        env = dict(os.environ, PYTHONHASHSEED=seed)
        outs.add(subprocess.run([sys.executable, "-c", SEED_SCRIPT, EXP], env=env, capture_output=True,
                                text=True, check=True).stdout)
    assert len(outs) == 1, outs


def test_spell_facts_count_copies():
    f = judge3.spell_facts(FakeApp, [spell(["W"], cmc=2, g=60.0, count=3), spell(["U"], cmc=5, g=50.0)])
    assert f["cmc2"] == 3 and f["cmc5"] == 1
    assert abs(f["q_mean"] - (3 * 1.0 + (-1.0)) / 4) < 1e-12
    assert f["q_bombs"] == 0 and f["q_weak"] == 1
    assert f["n_colors"] == 2 and f["off2_spells"] == 0


def test_off_two_colors_and_hybrid_symbols():
    spells = [spell(["W"], count=8), spell(["U"], count=6), spell(["B"], count=1), spell(["WB"], count=2)]
    f = judge3.spell_facts(FakeApp, spells)
    # The hybrid W/B is payable by the top two colors; the B spell isn't.
    assert f["off2_spells"] == 1 and f["off2_pips"] == 1 and f["pips_top2"] == 16


def test_land_facts_count_sources_and_shortfall():
    spells = [spell(["W"], count=8), spell(["U"], count=6), spell(["B"], count=1)]
    lands = [{"types": ["Land", "Basic"], "colors": ["W"], "count": 9},
             {"types": ["Land", "Basic"], "colors": ["U"], "count": 7},
             {"types": ["Land"], "colors": ["U", "B"], "count": 1}]
    f = judge3.land_facts(FakeApp, spells, lands)
    assert (f["lands"], f["basics"], f["nonbasics"], f["duals"]) == (17, 16, 1, 1)
    assert (f["src_large"], f["src_small"], f["src_off2"]) == (9, 8, 1)
    assert f["src_short"] == 0 + 0 + 2  # B: 1 source, 3 wanted


def test_clean_ratings_are_the_other_half():
    for key in ("abc:0", "def:1", "0123456789abcdef:0"):
        own, clean = meas_features.halves(key)
        assert {own, clean} == {1, 2}
        # Every build of one draft is in the same half.
        assert meas_features.halves(key.split(":")[0] + ":3") == (own, clean)


def test_garbled_names_match_their_one_card():
    app = SimpleNamespace(full_names={"Bespoke Bo": "Bespoke Bo", "Murder": "Murder",
                                      "Cat A": "Cat A", "Cat B": "Cat B"})
    meas_features.wildcard_names(app)
    assert app.full_names.get("Bespoke B?") == "Bespoke Bo"
    assert app.full_names.get("Murder") == "Murder"
    assert app.full_names.get("Cat ?", "Cat ?") == "Cat ?"  # two candidates: left alone
    assert app.full_names.get("Nothing", "Nothing") == "Nothing"


def test_splash_is_priced_apart_from_a_third_main_color(app):
    names = {"Mentor of the Meek": 4, "Auspicious Arrival": 4, "Leonin Relic-Warder": 3,
             "Hard Evidence": 4, "Bubble Smuggler": 4, "Cold Case Cracker": 3, "Murder": 1,
             "Plains": 9, "Island": 7, "Swamp": 1}
    deck = app.deck(names)
    splash = meas_features.score(app, deck, ["W", "U", "B"], ["B"])
    three = meas_features.score(app, deck, ["W", "U", "B"], [])
    w = app.scorer.WEIGHTS
    assert abs((splash - three) - (w["splash"] + w["splash_spells"] * 1 - w["three_colors"])) < 1e-9

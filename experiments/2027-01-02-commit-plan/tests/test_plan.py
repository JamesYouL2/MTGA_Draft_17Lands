import os
import sys
from math import isclose

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import plan as L  # noqa: E402
import plan_read as R  # noqa: E402
import plan_report as P  # noqa: E402

WEIGHTS = {"card_quality": 12.0, "splash": -1.1, "splash_spells": -0.3, "three_colors": -3.3, "missing_fixing": -0.36}
SETS = sorted(f[:-4] for f in os.listdir(os.path.join(os.path.dirname(HERE), "packs")))


def card(name, cost, *colors, rate=56.0, types=("Creature",), count=1, tags=()):
    return {"name": name, "mana_cost": cost, "colors": list(colors), "types": list(types), "cmc": 2, "count": count, "tags": list(tags),
            "deck_colors": {"All Decks": {"gihwr": rate}}}


CARDS = [card("w", "{W}", "W"), card("u", "{U}", "U"), card("r", "{R}", "R", rate=59), card("b", "{B}", "B", rate=50), card("land", "", "W", "U", types=("Land",))]


class App:
    metrics = type("M", (), {"get_metrics": lambda *_: (56.0, 3.0)})()

    def cards(self, names):
        return [c for c in CARDS if c["name"] in names]


def the(packs):
    """A plan from drafts given as {(slot): [card names]}."""
    names = ["", *(c["name"] for c in CARDS)]
    a = np.zeros((len(packs), 3, 15, 4), np.uint16)
    for i, d in enumerate(packs):
        for slot, cards in d.items():
            for j, n in enumerate(cards):
                a[i, slot // 15, slot % 15, j] = names.index(n)
    return L.Plan(App(), names, a, WEIGHTS)


def test_what_a_card_is_worth_when_nothing_else_is_to_come():
    p = the([{}])
    pool = [card("w", "{W}", "W", count=12), card("u", "{U}", "U", count=11)]                         # a full deck of average cards
    better, worse, red = card("w2", "{W}", "W", rate=59), card("u2", "{U}", "U", rate=53), card("r", "{R}", "R", rate=59)
    got, value, _ = p.worth([better, worse, red, CARDS[-1]], pool, 44)
    assert isclose(value, 0.0, abs_tol=1e-5) and isclose(got["w2"], 1.0, abs_tol=1e-5) and got["u2"] == got["land"] == 0.0
    assert got["r"] == 0.0                                                                           # one SD better doesn't pay for a splash
    bomb = card("r3", "{R}", "R", rate=86)                                                           # 10 SDs
    asks = 23 / 12 * (1.1 + 0.3 + 2 * 0.36)
    assert isclose(p.worth([bomb], pool, 44)[0]["r3"], 10 - asks, abs_tol=1e-4)
    duals = [card("d1", "", "R", "W", types=("Land",)), card("d2", "", "R", "U", types=("Land",))]
    assert isclose(p.worth([bomb], pool + duals, 44)[0]["r3"], 10 - 23 / 12 * 1.4, abs_tol=1e-4)     # its fixers are held


def test_cards_to_come_lower_what_one_is_worth_and_a_card_that_wheels_counts_once():
    pool, now = [card("w", "{W}", "W", count=12), card("u", "{U}", "U", count=10)], card("w2", "{W}", "W")
    none, one = the([{}]), the([{40: ["u"]}])
    assert isclose(none.worth([now], pool, 30)[0]["w2"], 1.5, abs_tol=1e-5) and isclose(one.worth([now], pool, 30)[0]["w2"], 0.0, abs_tol=1e-5)
    assert isclose(one.worth([now], pool, 40)[0]["w2"], 1.5, abs_tol=1e-5)                           # that pack is this pick's: no longer to come
    p = the([{30: ["w", "u"], 38: ["u"]}])
    wu = L.PAIRS.index(frozenset("WU"))
    assert p.seen[0, 30, wu] == 0.0 and p.seen[0, 38, wu] == 0.0
    assert the([{30: ["u"], 38: ["u"]}]).seen[0, 30, wu] == L.NONE


def test_settled_keeps_to_the_deck_that_is_best_on_average():
    """Two futures, one all blue and one all red, with white held: open counts both."""
    p = the([{s: ["u"] for s in range(31, 44)}, {s: ["r"] for s in range(31, 44)}])
    pool, red = [card("w", "{W}", "W", count=10)], card("r2", "{R}", "R", rate=59)
    value = {s: p.worth([red], pool, 30, s)[1] for s in (False, True)}
    assert value[False] > value[True]


def test_a_card_outside_the_two_colors_scores_by_the_plan(monkeypatch):
    monkeypatch.setattr(A.before, "scores_of", lambda *_: {"w": 60.0, "w3": 70.0, "r": 20.0, "land": 50.0})
    worth = {"w": 1.0, "w3": 0.5, "r": 0.9}
    monkeypatch.setattr(A, "the_plan", lambda app: type("T", (), {"worth": lambda self, pack, pool, slot, settled: (worth, 0, 0) if (slot, settled) == (17, True) else 1 / 0})())
    adv = type("Adv", (), {"main_colors": ["W", "U"]})
    app = type("X", (App,), {"DraftAdvisor": lambda self, *_: adv()})()
    pack = [CARDS[0], card("w3", "{W}", "W"), CARDS[2], CARDS[-1]]
    got = A.commit(True, app, pack, [], 2, 3)
    assert isclose(got["r"], 70 + 15 * 0.4 - 0.1) and got["w"] == 60.0 and got["land"] == 50.0
    assert A.commit(True, app, pack, [], 1, 3)["r"] == 20.0 and A.commit(True, app, pack[2:], [], 2, 3)["r"] == 20.0


def test_every_set_has_its_packs():
    assert len(SETS) == 19 and set(SETS) == set(A.EXPERIMENT.units)
    for s in SETS:
        names, packs = L.load(os.path.join(os.path.dirname(HERE), "packs", f"{s}.npz"))
        assert len(packs) == 150 and packs.max() < len(names) and (packs[:, 1:, :13] > 0).any(-1).all()


def test_the_rules():
    good, bad, none, wide = (0.10, 0.02), (-0.10, 0.02), (0.01, 0.02), (0.0, 0.2)
    v = lambda *a: P.verdict(1.96, *a)  # noqa: E731
    assert v([good, good], none, [[good, none], [good, good]]) == "PASSES"
    assert v([good, good], bad, [[good, good], [good, good]]) == "NO HARM, NO GAIN SHOWN"
    assert v([good, good], good, [[wide, good], [good, good]]) == "GAINS, BUT MAY HARM A GROUP OF SETS"
    assert v([good, none], good, [[good, bad], [good, good]]) == "HURTS" and v([none, none], none, [[wide, none], [none, none]]) == "NOT SETTLED"


def test_the_pairs_read_are_arms_and_the_judged_ones_are_read():
    names = {a.name for a in A.EXPERIMENT.arms}
    assert {x for p in R.PAIRS for x in p} <= names and {tuple(p.split(" - ")) for p in P.JUDGED} <= set(R.PAIRS)


@pytest.mark.parametrize("x", [0.4, 0.5])
def test_the_multiplier_is_what_the_advisor_uses(x):
    from src.advisor.engine import DraftAdvisor

    with A.applied({A.MULTIPLIER: x}):
        adv = DraftAdvisor.__new__(DraftAdvisor)
        adv.main_colors, adv.pool_metrics = ["W", "U"], {"fixing_count": 0}
        assert adv._calculate_castability_v5(CARDS[2], 2)[0] == x
    assert DraftAdvisor.OFF_COLOR_MULTIPLIER == 0.3

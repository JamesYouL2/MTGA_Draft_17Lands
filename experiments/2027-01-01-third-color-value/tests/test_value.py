import json
import os
import sys
from math import isclose

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import faster  # noqa: E402
import fit_value as F  # noqa: E402
import value as V  # noqa: E402
import value_read as R  # noqa: E402
import value_report as P  # noqa: E402

BY = dict(zip(V.NAMES, (-1.2, 0.2, 0.1, 0.4, 0.2, -0.05, -0.3, -0.1)))
RATES = {"WU": 57.0, "WB": 56.0, "WUR": 56.5, "WUB": 53.0, "UBR": 0.0}


def card(name, cost, *colors, rate=56.0, types=("Creature",), count=1, tags=()):
    return {"name": name, "mana_cost": cost, "colors": list(colors), "types": list(types), "cmc": 2, "count": count, "tags": list(tags),
            "deck_colors": {"All Decks": {"gihwr": rate}}}


class App:
    metrics = type("M", (), {"get_metrics": lambda *_: (56.0, 3.0)})()
    dataset = type("D", (), {"get_color_ratings": lambda *_: RATES})()


def test_the_price_falls_with_cards_and_fixers_and_rises_with_playables():
    at = lambda **k: V.price(V.basis(**{**dict(gap=3.0, edge=0.0, cards=0, fixers=0, playables=10, third_pack=False, pips=1), **k}), BY)  # noqa: E731
    assert isclose(at(), 6.0) and isclose(at(gap=9.0), 6.0)                            # the price doesn't depend on the card's own gap
    assert at(cards=2) < at(cards=1) < at() and at(fixers=2) < at() < at(playables=14) and at(edge=-4) > at() and at(third_pack=True) > at()
    assert at(cards=4, fixers=3) == 0.0 and V.price(V.basis(0, -8, 0, 0, 16, True, 2), {**BY, "gap": 0.01}) == V.MOST


def test_the_cards_that_one_more_color_casts():
    duals = [card("gate", "", "W", "R", types=("Land",)), card("gate2", "", "U", "B", types=("Land",))]
    pool = [card("a", "{W}", "W", count=5), card("b", "{U}", "U", count=5), card("r", "{R}", "R", rate=57), card("bad", "{R}", "R", rate=50), *duals]
    pack = [card("mine", "{W}", "W", rate=56), card("worse", "{U}", "U", rate=55), card("red", "{1}{R}", "R", rate=60), card("blue-red", "{U}{R}{R}", "U", "R", rate=59),
            card("two more", "{B}{R}", "B", "R", rate=65), card("land", "", "R", "G", types=("Land",), rate=70)]
    best, got = V.prices(App(), pack, pool, 2, ["W", "U"], BY)
    assert best == "mine" and set(got) == {"red", "blue-red"} and got["red"][0] == 4.0
    assert isclose(got["red"][1], V.price(V.basis(4.0, -0.5, 1, 1, 10, False, 1), BY)) and isclose(got["blue-red"][1], got["red"][1] + 0.5)
    assert isclose(V.prices(App(), pack, pool, 3, ["W", "U"], BY, trio=False)[1]["red"][1], V.price(V.basis(4.0, 0.0, 1, 1, 10, True, 1), BY))
    assert V.prices(App(), pack[2:3], pool, 2, ["W", "U"], BY) == (None, {})
    assert V.family_rate(App(), "UBR") == (56.5 + 53.0) / 2                            # too few games: the mean of the families that have a rate


def test_a_card_scores_as_the_pairs_best_moved_by_gap_less_price(monkeypatch, tmp_path):
    f = tmp_path / "KTK.json"
    f.write_text(json.dumps({"by": BY, "without the trio's rate": BY}))
    monkeypatch.setenv("VALUE", str(f))
    monkeypatch.setattr(A, "scores_of", lambda *_: {"mine": 70.0, "red": 20.0, "two more": 10.0})
    adv = type("Adv", (), {"main_colors": ["W", "U"], "global_std": 3.0})
    app = type("X", (App,), {"DraftAdvisor": lambda self, *_: adv()})()
    pack = [card("mine", "{W}", "W"), card("red", "{R}", "R", rate=60), card("two more", "{B}{R}", "B", "R", rate=65)]
    got = A.priced(True)(app, pack, [], 2, 3)
    gap, price = V.prices(app, pack, [], 2, ["W", "U"], BY)[1]["red"]
    assert isclose(got["red"], 70.0 + 5.0 * (gap - price)) and got["mine"] == 70.0 and got["two more"] == 10.0
    assert A.priced(True)(app, pack, [], 1, 3)["red"] == 20.0                          # pack 1 has no penalty to replace


def test_remembered_results_are_the_same():
    from src import mana_cost
    from src.advisor import mana_base
    from src.advisor.mana_base import ManaSourceAnalyzer

    cards = [card("x", "{1}{W}{U}", "W", "U"), card("y", "{R/G}{R/G}", "R", "G", count=2), card("gate", "", "W", "R", types=("Land",)), card("any", "", types=("Land",), tags=("fixing_ramp",))]
    look = lambda: (mana_cost.mana_color_demand(cards, ("W",)), [mana_cost.off_color_requirements(c, "WR") for c in cards],  # noqa: E731
                    [mana_base.is_castable(c, ["R"]) for c in cards], {k: v for k, v in vars(ManaSourceAnalyzer(cards)).items() if k != "pool"})
    plain = look()
    with A.applied(faster.settings((True, None))):
        assert look() == plain == look()
    assert look() == plain


def test_the_fit_finds_what_it_was_dealt():
    rng, p, tables = np.random.default_rng(2), len(V.NAMES), []
    b = np.array(list(BY.values()))
    for s in range(3):
        Z = rng.normal(size=(40000, p))
        r = Z @ b + rng.normal(size=40000) * 5
        G = np.column_stack([Z * r[:, None], (Z[:, :, None] * Z[:, None, :]).reshape(len(Z), -1)])
        tables.append({"A": Z.T @ Z, "B": Z.T @ r, "M": G.T @ G, "set": s})
    got, se = F.solve(tables)
    assert np.all(np.abs(got - b) < 4.5 * se) and np.allclose(se, 5 / 120000 ** 0.5, rtol=0.05)
    s, e, _ = F.slope(tables[0], b)
    assert abs(s - 1) < 4.5 * e
    assert F.solve(tables, ("edge",))[0][V.NAMES.index("edge")] == 0


def test_the_fit_sees_the_advisors_two_colors():
    w, n = np.array([[5.0, 4, 0, 0, 1], [5, 1, 0, 0, 1], [9, 0, 3, 2.6, 0]]), np.array([[3.0, 3, 0, 0, 1], [3, 1, 0, 0, 1], [9, 0, 1, 6, 0]])
    assert F.top_two(w, n, np.array([7, 7, 20])).tolist() == [F.mask("WU"), 0, F.mask("WR")]   # black is ahead on weight, but under 15% of the cards


def test_every_set_has_a_price():
    folder = os.path.join(os.path.dirname(HERE), "values")
    for s in A.picks.more.third.build.SETS:
        with open(os.path.join(folder, f"{s}.json"), encoding="utf-8") as f:
            x = json.load(f)
        assert set(x["by"]) == set(V.NAMES) and x["by"]["gap"] > 0.1 and x["by"]["cards"] > 0 and x["without the trio's rate"]["edge"] == 0


def test_the_readers_and_the_report():
    assert all(m.PAIRS is R.PAIRS for m in R.drafts_read.MODULES) and {x for p in R.PAIRS for x in p} == {a.name for a in A.EXPERIMENT.arms}
    pairs = [" - ".join(p) for p in R.PAIRS]
    assert set(P.JUDGED) < set(pairs) and P.base.POWER == pairs[0]
    cells = {p: [-1.0, 0.1] if p == P.base.POWER else [0.1, 0.02] if p == P.JUDGED[0] else [0.01, 0.02] for p in pairs}
    half, arms = {"mulligans": [0.02, -14.0], "costs": {"seen": -6.0}}, [a.name for a in A.EXPERIMENT.arms]
    r = {"smoke": False, "read": 800, "decks": 5, "readings": {g: cells for g in P.base.ALL}, "without players": {g: cells for g in P.base.GRADERS},
         "judges": {p: {"C": [0.0, 0.1]} for p in cells}, "differ": dict.fromkeys(cells, 0.5), "deals": {g: [1.0, -1.0] * 4 for g in P.base.ALL},
         "luck slope": [0.3, 0.31], "facts": {a: dict.fromkeys(P.base.FACTS, 1.0) for a in arms}, "kinds": {a: {"blue": 1.0} for a in arms},
         "prices": {"1": half, "2": half}, "off": {a: {"decks": 1000, "splash": 20, "more": 10} for a in (*arms, "players")}}
    sets = ["KTK", "SNC", "TDM", "BLB", "FDN"]
    lines, out = P.report({s: r for s in sets}, sets, 800)
    assert out["verdict"] == {"priced - builds": "PASSES", "priced - shipped": "NO HARM, NO GAIN SHOWN"}
    lines, out = P.report({s: {**r, "read": 10} for s in sets}, sets, 800)
    assert not out["r0"] and "PASSES" not in "\n".join(lines)

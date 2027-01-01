import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import drafter as R  # noqa: E402
import mana_fit as M  # noqa: E402
import three_read as T  # noqa: E402
import three_report as P  # noqa: E402


def card(name, cost="", rate=55.0, types=("Creature",), text=""):
    return {"name": name, "mana_cost": cost, "types": list(types), "oracle_text": text, "colors": [c for c in "WUBRG" if c in cost],
            "deck_colors": {"All Decks": {"gihwr": rate, "samples": 1000}}}


def dual(name, a, b):
    return card(name, types=("Land",), text=f"This land enters tapped.\n{{T}}: Add {{{a}}} or {{{b}}}.")


CARDS = ([card(f"{c}{i}", f"{{1}}{{{c}}}", 50 + i) for c in "WUBRG" for i in range(12)]
         + [card("WW", "{W}{W}"), card("hybrid", "{W/U}"), card("gold", "{B}{G}", 64), dual("WB land", "W", "B"), dual("BG land", "B", "G")])
OF = {c["name"]: c for c in CARDS}
ONE = {"costs": {"hand": -2.0, "seen": -7.0, "tapped": 0.0}, "hand": [[0, 0, 0, 1.0], [0, 0, 0, 4]], "seen": [[0] * 7 + [1.0], [0] * 7 + [9]],
       "random": [[0, 0, 0, 1.0], [0, 0, 0, 4]], "mulligans": [0.03, -12.0], "quality": 11.0}


class App:
    """What drafter.py needs of lab.App."""

    class dataset:
        @staticmethod
        def get_card_ratings():
            return dict(enumerate(CARDS))

    class metrics:
        @staticmethod
        def get_metrics(*_):
            return 55.0, 4.0

    def cards(self, names):
        return [OF[n] for n in names]


@pytest.fixture
def app(tmp_path, monkeypatch):
    import json

    path = tmp_path / "mana.json"
    path.write_text(json.dumps({"1": {**ONE, "mark": R.rating_mark(CARDS)}, "2": {**ONE, "mark": 0.0}}))
    monkeypatch.setenv("MANA", str(path))
    return App()


def pool(text):
    return [OF[n] for n in text.split()]


def test_stranded_spells_are_short_of_a_color_not_of_lands():
    names = ["Plains", "Swamp", "WB land", "W0", "B0", "WW", "hybrid"]
    c = M.Cards(names, OF)
    assert c.land.tolist() == [True] * 3 + [False] * 4 and c.tapped.tolist() == [False, False, True] + [False] * 4
    got = np.array([[1, 0, 0, 1, 2, 1, 1],     # a Plains: two black spells are stranded; WW lacks lands, not colors
                    [1, 1, 0, 1, 1, 1, 0],     # WW has two lands but one source
                    [1, 0, 1, 1, 1, 1, 0],     # the dual pays either
                    [0, 0, 0, 1, 1, 1, 1]])    # no lands at all
    assert c.stranded(got).tolist() == [2, 1, 0, 0]


def test_the_table_is_the_average_over_shuffles(monkeypatch):
    names = ["Plains", "Swamp", "W0", "B0"]
    c, deck = M.Cards(names, OF), np.array([9, 8, 12, 11])
    monkeypatch.setattr(M, "SHUFFLES", 20000)
    t = c.table(deck, np.random.default_rng(1))
    assert t[0] == 0 and t[1] == pytest.approx((9 / 17 * 11 + 8 / 17 * 12) / 23, abs=0.01)
    assert t[17] == 0 and (np.diff(t[1:]) <= 1e-9).all()


def test_the_luck_of_the_lands_finds_a_cost_put_in(monkeypatch):
    """Wins that depend on stranded spells in the hand, and decks that differ in strength for other reasons."""
    monkeypatch.setattr(M, "SHUFFLES", 5000)  # two decks: nothing else averages the tables' noise out
    rng, names = np.random.default_rng(3), ["Plains", "Swamp", "Forest", "W0", "B0", "G0"]
    c = M.Cards(names, OF)
    decks = np.array([[9, 8, 0, 12, 11, 0], [7, 6, 4, 9, 9, 5]])
    which = rng.integers(0, 2, 60000)
    hand = np.array([np.bincount(rng.permutation(np.repeat(np.arange(6), decks[w]))[:7], minlength=6) for w in which])
    won = rng.random(60000) < 0.5 + 0.1 * (which == 1) - 0.05 * c.stranded(hand)   # three colors win MORE here, for some other reason
    d = {"opening_hand": hand.astype(np.uint8), "drawn": np.zeros_like(hand, np.uint8), "deck": decks[which].astype(np.uint8)}
    x = M.surprises(d, np.arange(60000), c, M.tables(c, decks, 1), which)[:, 0]
    assert abs(x.mean()) < 0.02 and abs(x[which == 1].mean()) < 0.03
    assert (x @ won) / (x @ x) == pytest.approx(-0.05, abs=0.01)


def test_price_rises_with_pips_and_falls_with_sources():
    p = R.price(ONE)
    assert (np.diff(p, axis=1) >= -1e-12).all() and (np.diff(p[:, 5:14], axis=0) < 0).all()
    assert p[0, 17] == 0 and p[0, 0] == pytest.approx(0.7 * (-2 * 4 - 7 * 9) / 23 - 0.36 * 4 / 23)


def test_basics_go_where_they_are_needed():
    asks = np.zeros((2, 5, 3))
    asks[0, 0, 0], asks[0, 2, 0] = 12, 11            # two colors
    asks[1, 0, 0], asks[1, 2, 0], asks[1, 4, 0] = 10, 9, 4
    got, cost = R.basics(asks, np.zeros((2, 5), int), np.array([17, 17]), R.price(ONE))
    assert got.sum(1).tolist() == [17, 17] and sorted(got[0]) == [0, 0, 0, 8, 9]
    assert got[1, 4] >= 3 and got[1, 0] >= got[1, 4] and cost[1] < cost[0] < 0
    _, less = R.basics(asks, np.array([[0] * 5, [2, 0, 0, 0, 2]]), np.array([17, 15]), R.price(ONE))
    assert less[1] > cost[1]                         # duals help


def test_modes_keep_to_their_colors(app):
    have = pool(" ".join(f"{c}{i}" for c in "WBG" for i in range(12)) + " gold WB_land BG_land".replace("_land", "@")
                .replace("WB@", "").replace("BG@", "")) + [OF["WB land"], OF["BG land"]]
    for mode, least, most in (("two", 0, 0), ("three", 4, 12)):
        deck = R.builder(mode)(app, have)
        n = {c["name"]: c.get("count", 1) for c in deck}
        assert sum(n.values()) == 40
        spells = [c for c in deck if "Land" not in c["types"]]
        by = sorted((sum(c.get("count", 1) for c in spells if x in c["colors"]) for x in "WUBRG"), reverse=True)
        assert least <= by[2] <= most and sum(c.get("count", 1) for c in spells) == 23
        if mode == "three":
            assert n["gold"] == 1 and n["BG land"] == 1 and n["WB land"] == 1


def test_a_third_color_with_a_main_color_missing_is_not_three_colors(app):
    k = R.know(app)
    b = R.Builds(k, [k.row[f"{c}{i}"] for c, n in (("W", 12), ("B", 12), ("G", 5)) for i in range(n)], "three", finished=True)
    i = b.best()
    assert set((*b.what[i][0], b.what[i][1])) == {0, 2, 4} and len(b.what[i][3]) >= 4


def test_a_dual_is_worth_something_and_an_off_color_card_is_marked_down(app):
    have = pool(" ".join(f"{c}{i}" for c in "WB" for i in range(10)))
    got = R.advisor("two")(app, [OF["WB land"], OF["BG land"], OF["G11"], OF["W11"]], have, 2, 1)
    assert got["WB land"] > got["BG land"] and got["W11"] > got["G11"]


def test_ratings_from_another_run_are_refused(app, monkeypatch):
    monkeypatch.setattr(R, "rating_mark", lambda cards: -1.0)
    with pytest.raises(SystemExit):
        R.Know(app, {"1": {**ONE, "mark": 5.0}, "2": {**ONE, "mark": 6.0}})


def test_two_printings_of_a_card_count_once():
    again = {**OF["W1"], "deck_colors": {"All Decks": {"gihwr": 70.0}}}
    assert R.rating_mark([*CARDS, again]) == R.rating_mark({c["name"]: c for c in [*CARDS, again]}.values())


def test_every_arm_is_read_and_every_reader_has_the_pairs():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in T.PAIRS for x in p}
    assert all(m.PAIRS is T.PAIRS for m in (T.one_read, T.lean_read, T.set_read)) and T.lean_read.luck_reading is T.luck_reading


def test_three_colors_are_charged_more():
    two = {"Plains": 9, "Swamp": 8, **{f"{c}{i}": 1 for c in "WB" for i in range(11)}, "W11": 1}
    three = {"Plains": 7, "Swamp": 6, "Forest": 4, **{f"{c}{i}": 1 for c in "WB" for i in range(9)}, **{f"G{i}": 1 for i in range(5)}}
    a, b = T.deck_costs([two, three], OF, ONE)
    assert b[0] > a[0] and b[1] > a[1] > 0 and b[3] > a[3] and a[2] == b[2] == 0


def result(luck, names, facts=(0.1, 0.3), miss=0.0, app=(0.5, 0.3)):
    players = {"two colors": [0.0, 0.2, 1], "three colors": [miss, 0.1, 1]}
    by = {"luck": luck, "names": names, "facts": facts}
    return {"facts": {"three": {"off2_spells": 4.5}}, "readings": {g: {"three - two": list(x), "free - two": list(x), "three - shipped": list(app)} for g, x in by.items()},
            "misses": {"names": players, "facts": players}}


@pytest.mark.parametrize("r, says", [
    (result((2.0, 0.4), (1.0, 0.4)), "THREE COLORS WIN MORE"),
    (result((2.0, 0.4), (0.9, 0.4)), "NOT SETTLED"),                      # one grader falls short
    (result((2.0, 0.4), (1.0, 0.4), facts=(-1.0, 0.3)), "NOT SETTLED"),   # facts say worse
    (result((-2.0, 0.4), (-1.0, 0.4)), "TWO COLORS WIN MORE"),
    (result((2.0, 0.4), (1.0, 0.4), app=(-0.1, 0.3)), "NOT SETTLED (three beats the two-color drafter, but not the app)"),
    (result((2.0, 0.4), (1.0, 0.4), miss=-1.5), "NOT SETTLED (the deck model misjudges three colors here)"),
])
def test_the_rule_in_a_set(r, says):
    assert P.in_a_set(r) == says


def test_the_rule_for_the_free_drafter():
    good, flat, bad = result((0.5, 0.1), (0.4, 0.1)), result((0.0, 0.1), (0.0, 0.1)), result((-0.5, 0.1), (0.4, 0.1))
    assert [P.free({s: r for s in "abc"}) for r in (good, flat, bad)] == ["PASSES", "NO GAIN SHOWN", "HURTS"]


def test_a_set_short_of_three_colors_gets_no_verdict():
    r = result((2.0, 0.4), (2.0, 0.4))
    assert P.in_a_set(r) == "THREE COLORS WIN MORE"
    r["facts"]["three"]["off2_spells"] = 3.8
    assert P.in_a_set(r).startswith("NOT SETTLED (its three-color decks")

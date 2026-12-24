import os

import pytest

import heads
import lane_report

rep = lane_report.rep


def test_both_is_the_two_singles():
    app = {heads.ENGINE: heads.LANE[1], heads.SCORER: heads.BLEND[1], heads.VALUE: ""}
    one = heads.edit(app, "count-lane")
    assert one != app and heads.edit(app, "pair-only") != app
    assert heads.edit(one, "pair-only") == heads.edit(app, "both")
    with pytest.raises(SystemExit):
        heads.edit(one, "count-lane")


def lane(pool):
    """The lane that the edited line gives, run on its own."""
    counts = dict.fromkeys("WUBRG", 0)
    for c in pool:
        if "Land" not in c.get("types", []):
            for color in c["colors"]:
                counts[color] += 1
    body = "def f(self, color_counts):\n" + heads.LANE[2]
    space = {}
    exec(body, space)
    return space["f"](type("A", (), {"pool": pool}), counts)[0]


def card(colors, types=("Creature",)):
    return {"colors": list(colors), "types": list(types)}


def test_the_lane_is_the_two_commonest_colors_of_the_spells():
    assert lane([]) == [] and lane([card("G")]) == ["G"]
    assert lane([card("R"), card("W"), card("U"), card("U")]) == ["U", "R"]  # R was picked before W
    assert lane([card("RG"), card("G"), card("", ()), card("B", ("Land",)), card("B", ("Land",))]) == ["G", "R"]


def test_what_is_ported():
    def f(*ok, wins=()):
        return lane_report.choose({h: h in ok for h in rep.CANDIDATES}, lambda a, b: (a, b) in wins)

    assert f() == f("both", "deck-lane-both") == "keep both rules"
    assert f("count-lane", "pair-only", "both") == "port count-lane and pair-only"
    assert f("count-lane", "pair-only") == f("count-lane", "both") == "port count-lane"
    assert f("pair-only") == "port pair-only"
    # The best deck's colors go before the count, unless the count is better.
    assert f("count-lane", "deck-lane", "pair-only", "both") == "port deck-lane"
    assert f("deck-lane", "pair-only", "deck-lane-both") == "port deck-lane and pair-only"
    better = [("count-lane", "deck-lane")]
    assert f("count-lane", "deck-lane", "pair-only", "both", wins=better) == "port count-lane and pair-only"
    # Keeping deck value to the lane adds a rule, so it has to win.
    won = [("deck-in-lane", "base")]
    assert f("deck-in-lane") == "keep both rules" == f(wins=won)
    assert f("deck-in-lane", wins=won) == "keep both rules; port deck-in-lane"
    assert "needs a test on top" in f("deck-lane", "deck-in-lane", wins=won)


def test_the_four_rule_checks_read_these_heads():
    path = os.path.join(os.path.dirname(rep.__file__), "tests", "test_four.py")
    text = open(path, encoding="utf-8").read()
    assert "def draft(" in text and rep.HEADS == rep.CANDIDATES + ("gihwr-only",)
    row = {"keys": [(1, 1)], "sim": True, "graded": {"win": {"C + fit": 1.0}}, "tops": []}
    lab = {k: {0: dict(row)} for k in ("base",) + rep.HEADS + ("check-base", "check-both", "check-deck-in-lane")}
    assert rep.check({"A": lab}, ["A"], 1) == []
    lab["check-both"][0] = dict(row, graded=None)
    assert rep.check({"A": lab}, ["A"], 1)


class App:
    class dataset:
        @staticmethod
        def get_card_ratings():
            def c(name, overall, **pairs):
                groups = {k: {"gihwr": x, "samples": n} for k, (x, n) in pairs.items()}
                return {"name": name, "deck_colors": {"All Decks": {"gihwr": overall, "samples": 9000}, **groups}}
            # In WU, A is 4 above its overall rate and B even: the pair's level is 1.
            return {"1": c("A", 50.0, WU=(54.0, 1000)), "2": c("B", 60.0, WU=(60.0, 3000), WUB=(70.0, 900)),
                    "3": c("New", 0.0, WU=(55.0, 600)), "4": c("A", 50.0, WU=(54.0, 1000))}


def test_fit_leaves_out_the_pairs_level_and_unrated_cards():
    table = lane_report.fits(App)
    assert table == {"WU": {"A": 3.0, "B": -1.0}}
    spells = [{"name": "A", "count": 2}, {"name": "B", "count": 1}, {"name": "New", "count": 1}]
    assert lane_report.deck_fit(table, spells, ["U", "W", "B"]) == 1.25
    assert lane_report.deck_fit(table, spells, ["B", "R"]) == lane_report.deck_fit(table, spells, ["W"]) == 0.0


def test_the_deciding_judges_add_fit():
    facts = [{"fit": 1.0, "deck_score_win": 50.0}, {"fit": -0.5, "deck_score_win": 60.0}]
    j = rep.grade.Judge("fit:")
    assert j.name == rep.RULE_JUDGES[0] and j.win(facts) == pytest.approx([52.9, 58.55])
    path = os.path.join(os.path.dirname(rep.__file__), "..", "2026-12-17-measurement", "frozen", "C.json")
    c = rep.grade.Judge("fit:" + path)
    full = [dict.fromkeys(c.judge.columns, 1.0) | f for f in facts]
    assert c.name == rep.RULE_JUDGES[1] and c.win(full) == pytest.approx(list(c.judge.win(full) + [2.9, -1.45]))


def test_beats_reads_the_paired_difference():
    def lab(x):
        return {i: {"graded": {"win": dict.fromkeys(rep.RULE_JUDGES, x + i % 3)}} for i in range(30)}

    sets = {c: {"a": lab(1.0), "b": lab(0.5)} for c in "XYZ"}
    assert lane_report.beats(sets, "a", "b") and not lane_report.beats(sets, "b", "a")
    assert not lane_report.beats(sets, "a", "a")

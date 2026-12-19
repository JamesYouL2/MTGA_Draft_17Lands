import copy
import os

import pytest

import heads
import offcolor_report as rep

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "advisor", "engine.py")


def engine(head):
    """The head's DraftAdvisor, from this branch's engine (4.36's)."""
    with open(SRC, encoding="utf-8") as f:
        text = f.read()
    space = {"__name__": "engine_" + head}
    exec(compile(text if head == "base" else heads.edit(text, head), head, "exec"), space)
    return space["DraftAdvisor"]


def castability(head, cost, colors, fixing=0, pack=2, z=0.0):
    cls = engine(head)
    a = cls.__new__(cls)
    a.main_colors, a.pool_metrics, a.fixing_map = ["W", "U"], {"fixing_count": fixing}, {}
    return a._calculate_castability_v5({"name": "x", "mana_cost": cost, "colors": colors, "cmc": 3}, pack, 5, z)


@pytest.mark.parametrize("head", ["base", "flat", "flat-guard", "noguard"])
def test_pack_one_and_on_lane_cards_are_untouched(head):
    assert castability(head, "{2}{R}", ["R"], pack=1) == (1.0, "")
    assert castability(head, "{2}{W}", ["W"], pack=3) == (1.0, "")


def test_each_head_prices_off_color_cards_as_registered():
    one, two = ("{2}{R}", ["R"]), ("{1}{R}{R}", ["R"])
    assert castability("base", *one) == (0.05, "Off-Color")
    assert castability("base", *two)[0] == 0.01
    assert castability("flat", *one) == castability("flat", *two) == (0.3, "Off-Color")
    assert castability("flat-guard", *one) == (0.3, "Off-Color")
    assert castability("flat-guard", *two) == (0.01, "Uncastable (Double Pip)")
    assert castability("flat-guard", *two, fixing=2) == (0.3, "Off-Color")
    assert castability("flat", *one, pack=3, z=3.0) == (0.3, "Off-Color")
    assert castability("noguard", *two) == castability("base", *two)


def test_gihwr_only_turns_deck_value_off():
    assert engine("gihwr-only").DECK_VALUE_WEIGHT == 0.0


def draft(i, win=50.0, rank=1.0):
    return {"id": i, "skill": 0.5, "games": 50, "wins": i % 8, "losses": 3, "keys": [(1, 1)], "tops": ["A"],
            "picks": [[0, 0, rank, rank]], "off": {}, "sim": True, "short": False,
            "graded": {"win": {"deck score": win, "C": win}, "facts": {}}}


def a_set():
    lab = {k: {i: draft(i) for i in range(4)} for k in ("base",) + rep.HEADS}
    return {**lab, **{f"check-{h}": {0: draft(0)} for h in rep.HEADS}}


def test_checks_pass_and_catch_each_fault():
    assert rep.check({"MKM": a_set()}, ["MKM"], 4) == []
    assert rep.check({"MKM": a_set()}, ["MKM", "DSK"], 4) == ["DSK: no results"]
    for fault in (lambda s: s["flat"].pop(1), lambda s: s["flat"][1].update(keys=[(1, 2)]),
                  lambda s: s["check-flat"][0]["graded"]["win"].update(C=51.0), lambda s: s.pop("check-flat"),
                  lambda s: s["flat"][1].update(graded=None), lambda s: s["base"].pop(0)):
        bad = copy.deepcopy(a_set())
        fault(bad)
        assert rep.check({"MKM": bad}, ["MKM"], 4)


def read(m, se=0.006):
    return {"deck score": (m, se), "C": (m, se)}


def test_a_head_passes_only_if_the_bounds_the_regret_and_every_set_hold():
    sets = {j: {"DSK": (0.0, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict(read(-0.01), sets, (0.0, 0.004))[1]
    assert not rep.verdict(read(-0.04), sets, (0.0, 0.004))[1]
    assert not rep.verdict({**read(0.0), "C": (-0.06, 0.006)}, sets, (0.0, 0.004))[1]
    assert not rep.verdict(read(0.0), sets, (0.009, 0.004))[1]
    assert rep.verdict(read(0.0), sets, (0.0, 0.0))[1]
    one = {"deck score": {"DSK": (-0.2, 0.03)}, "C": {"DSK": (0.0, 0.03)}}
    assert rep.verdict(read(0.0), one, (0.0, 0.004))[1]
    both = {j: {"DSK": (-0.2, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict(read(0.0), both, (0.0, 0.004))[2] == ["DSK"]


def test_the_simplest_passing_head_is_chosen():
    same, worse = read(0.0), read(-0.02, 0.005)
    assert rep.choose({"flat": True, "flat-guard": True}, same) == "flat"
    assert rep.choose({"flat": True, "flat-guard": True}, worse) == "flat-guard"
    assert rep.choose({"flat": True, "flat-guard": False}, worse) == "flat"
    assert rep.choose({"flat": False, "flat-guard": True}, same) == "flat-guard"
    assert rep.choose({"flat": False, "flat-guard": False}, same) is None

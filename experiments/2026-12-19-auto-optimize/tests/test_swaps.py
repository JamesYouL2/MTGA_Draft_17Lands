
import numpy as np
import pytest

import swaps

OK = {"early": 6, "heavy": 3, "removal": 4, "off2_pips": 1}


def test_swap_moves_one_copy_and_the_swap_reads_it_back():
    before = {"A": 2, "B": 1, "Plains": 17}
    after = swaps.swap(before, "B", "A")
    assert after == {"A": 3, "Plains": 17}
    assert swaps.the_swap(before, after) == ("B", "A")
    assert swaps.the_swap(before, dict(before)) is None
    assert before == {"A": 2, "B": 1, "Plains": 17}


def test_color_need_wants_three_sources_once_and_seven_twice():
    src = {"W": 8, "U": 4, "B": 0}
    one = lambda *cs: [frozenset(c) for c in cs]
    assert swaps.color_need(one("U"), src) == 0
    assert swaps.color_need(one("U", "U"), src) == 3
    assert swaps.color_need(one("B"), src) == 3
    assert swaps.color_need(one("BW", "BW"), src) == 0  # hybrid: paid by the better color
    assert swaps.color_need([], src) == 0


@pytest.mark.parametrize("before, after, good", [
    ({}, {}, True),
    ({}, {"early": 5}, False), ({"early": 8}, {"early": 7}, True), ({"early": 7}, {"early": 6}, False),
    ({}, {"heavy": 4}, True), ({"heavy": 4}, {"heavy": 5}, False), ({"heavy": 6}, {"heavy": 6}, True),
    ({}, {"removal": 3}, False), ({"removal": 7}, {"removal": 6}, True), ({"removal": 6}, {"removal": 5}, False),
    ({}, {"off2_pips": 2}, False), ({}, {"off2_pips": 0}, True),
])
def test_protections(before, after, good):
    got = swaps.protected({**OK, **before}, {**OK, **after}, "out", "in", lambda c: [], {})
    assert got is good


def test_protected_refuses_a_card_the_lands_support_less():
    symbols = {"out": [frozenset("W")], "in": [frozenset("U"), frozenset("U")]}.get
    assert not swaps.protected(OK, OK, "out", "in", symbols, {"W": 10, "U": 6})
    assert swaps.protected(OK, OK, "out", "in", symbols, {"W": 10, "U": 7})


def reads(keep=(0.01, 0.001), app=(-0.02, 0.001)):
    return ({v: {j: keep for j in swaps.JUDGES} for v in swaps.NEW},
            {v: {b: {j: app for j in swaps.JUDGES} for b in ("first", "top")} for v in swaps.NEW})


def test_rule_uses_the_lower_bound_on_every_judge_and_both_app_decks():
    keep, app = reads()
    assert all(all(p.values()) for p in swaps.verdict(keep, app).values())
    keep["P1"] = {**keep["P1"], "D": (0.001, 0.001)}
    app["P2"] = {**app["P2"], "top": {**app["P2"]["top"], "C+": (-0.049, 0.001)}}
    app["P3"] = {**app["P3"], "top": {**app["P3"]["top"], "deck score": (-1.0, 0.001)}}  # not in the rule
    got = {v: all(p.values()) for v, p in swaps.verdict(keep, app).items()}
    assert got == {"P1": False, "P2": False, "P3": True, "P4": True}


def test_choice_prefers_the_simplest_unless_another_gains_more():
    parts = {v: {"x": True} for v in swaps.NEW}
    assert swaps.choose(parts, {"P1": 0.45, "P2": 0.46, "P4": 0.465, "P3": 0.46}) == "P1"
    assert swaps.choose(parts, {"P1": 0.45, "P2": 0.48, "P4": 0.49, "P3": 0.51}) == "P3"
    parts["P1"]["x"] = False
    assert swaps.choose(parts, {"P1": 0.9, "P2": 0.4, "P4": 0.3, "P3": 0.3}) == "P2"
    assert swaps.choose({v: {"x": False} for v in swaps.NEW}, dict.fromkeys(swaps.NEW, 1)) is None


def test_over_sets_weights_sets_equally():
    m, se = swaps.over_sets({"A": [0, 2], "B": [10] * 50})
    assert m == 5.5
    assert se == pytest.approx((np.var([0, 2], ddof=1) / 2) ** 0.5 / 2)

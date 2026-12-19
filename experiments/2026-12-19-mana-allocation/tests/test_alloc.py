"""python -m pytest tests (set APP_SRC to an app copy with the tapped-land simulator)."""

import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import alloc  # noqa: E402

sim = alloc.load_simulator(os.environ["APP_SRC"])
BENCH = alloc.Bench(sim)
NAMES = dict(zip("WUBRG", ("Plains", "Island", "Swamp", "Mountain", "Forest")))
BASIC = {c: {"name": n, "types": ["Land", "Basic"], "colors": [c], "count": 1} for c, n in NAMES.items()}


def spell(cost, cmc, tags=()):
    return {"name": cost, "types": ["Creature"], "mana_cost": cost, "cmc": cmc, "tags": list(tags), "count": 1}


def land(name, text):
    return {"name": name, "types": ["Land"], "colors": [], "oracle_text": text, "count": 1}


DUAL = land("Dual", "{T}: Add {U} or {B}.")
TAPPED = land("Tapped", "This land enters tapped.\n{T}: Add {U}.")


def deck(u, b, lands_u):
    return [spell("{1}{U}", 2)] * u + [spell("{1}{B}", 2)] * b + [BASIC["U"]] * lands_u + [BASIC["B"]] * (17 - lands_u)


def test_one_color_deck_pays_for_most_spells_and_lacks_the_other_readings():
    slots = [spell("{1}{U}", 2)] * 23 + [BASIC["U"]] * 17
    share = BENCH.shares(slots, 4000, 3)
    assert 80 < share[0] < 100 and share[1] is None and share[2] is None


def test_bad_split_is_repaired_and_good_one_kept():
    fixed, _ = alloc.improve(BENCH, deck(12, 11, 15), ["U", "B"], BASIC, None)
    got = alloc.lands_of(fixed)
    assert sum(got.values()) == 17 and 7 <= got["Island"] <= 10
    same, _ = alloc.improve(BENCH, fixed, ["U", "B"], BASIC, None)
    assert alloc.lands_of(same) == got


def test_m1_never_touches_nonbasics_and_m2_uses_the_pool():
    slots = deck(12, 11, 9)
    slots[-1] = TAPPED
    m1, _ = alloc.improve(BENCH, slots, ["U", "B"], BASIC, None)
    assert alloc.lands_of(m1)["Tapped"] == 1
    m2, _ = alloc.improve(BENCH, slots, ["U", "B"], BASIC, [DUAL, DUAL])
    assert alloc.lands_of(m2)["Dual"] == 2 and "Tapped" not in alloc.lands_of(m2)
    assert [c for c in m2 if "Land" not in c["types"]] == [c for c in slots if "Land" not in c["types"]]
    assert len(m2) == 40


def test_a_late_splash_keeps_its_source():
    """The app's turn 2-4 numbers can't see a 5-drop; the payable share must."""
    slots = [spell("{1}{U}", 2)] * 19 + [spell("{4}{B}", 5)] * 4 + [BASIC["U"]] * 17
    got = alloc.lands_of(alloc.improve(BENCH, slots, ["U", "B"], BASIC, None)[0])
    assert got.get("Swamp", 0) >= 2


def test_tapped_lands_stay_tapped_after_turn_four():
    a = BENCH.arrays([TAPPED] + [BASIC["U"]] * 39)
    assert a.enters_tapped[0] == 0b1111110 and a.enters_tapped[1] == 0


def reading(**over):
    base = {k: (0.0, 0.05, 1000) for k in alloc.STATS + alloc.OWN}
    return {**base, **{k.replace("__", " "): v for k, v in over.items()}}


@pytest.mark.parametrize("m1, m2, extra, two, pick", [
    (0.4, 0.4, 0.0, 0.0, None),
    (0.6, 0.7, 0.1, 0.0, "M1"),
    (0.6, 1.0, 0.4, 0.0, "M2"),
    (0.4, 0.6, 0.2, 0.0, "M2"),
    (0.6, 1.0, 0.4, -0.2, None),
])
def test_rule(m1, m2, extra, two, pick):
    read = {("multi", "M1", "M0"): reading(cast_t3=(m1, 0.05, 1)), ("multi", "M2", "M0"): reading(cast_t3=(m2, 0.05, 1)),
            ("multi", "M2", "M1"): reading(cast_t3=(extra, 0.05, 1)),
            ("two", "M1", "M0"): reading(cast_t3=(two, 0.05, 1)), ("two", "M2", "M0"): reading(cast_t3=(two, 0.05, 1))}
    assert alloc.verdict(read)[1] == pick


def test_rule_refuses_a_loss_elsewhere():
    read = {(g, h, b): reading(cast_t3=(1.0, 0.05, 1)) for g in ("multi", "two") for h, b in (("M1", "M0"), ("M2", "M0"), ("M2", "M1"))}
    read["multi", "M1", "M0"]["payable 5+"] = (-0.4, 0.05, 1)
    read["multi", "M2", "M0"]["color_screw_t3"] = (0.4, 0.05, 1)
    assert alloc.verdict(read)[1] is None

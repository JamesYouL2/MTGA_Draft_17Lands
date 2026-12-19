"""python -m pytest tests (set APP_SRC to an app copy with the tapped-land simulator)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import guarded  # noqa: E402
from guarded import alloc  # noqa: E402

BENCH = alloc.Bench(alloc.load_simulator(os.environ["APP_SRC"]))
NAMES = dict(zip("WUBRG", ("Plains", "Island", "Swamp", "Mountain", "Forest")))
BASIC = {c: {"name": n, "types": ["Land", "Basic"], "colors": [c], "count": 1} for c, n in NAMES.items()}


def spell(cost, cmc):
    return {"name": cost, "types": ["Creature"], "mana_cost": cost, "cmc": cmc, "tags": [], "count": 1}


def late(slots):
    return BENCH.shares(slots, guarded.GUARD_HANDS, guarded.GUARD_SEED)[guarded.LATE]


def greedy_deck():
    """Cheap blue spells, black five-drops, and more Swamps than the cheap spells want."""
    return ([spell("{U}", 1)] * 10 + [spell("{1}{U}", 2)] * 9 + [spell("{3}{B}{B}", 5)] * 4
            + [BASIC["U"]] * 7 + [BASIC["B"]] * 10)


def test_expensive_spells_never_fall_below_the_start():
    slots = greedy_deck()
    free, _ = alloc.improve(BENCH, slots, ["U", "B"], BASIC, [])
    assert late(free) < late(slots)  # the unguarded search pays for cheap spells with them
    kept, refused = guarded.improve_guarded(BENCH, slots, ["U", "B"], BASIC, [])
    assert refused > 0
    assert late(kept) >= late(slots)
    assert len(kept) == 40 and sum(alloc.lands_of(kept).values()) == 17


def test_same_as_the_unguarded_search_without_expensive_spells():
    slots = [spell("{1}{U}", 2)] * 12 + [spell("{1}{B}", 2)] * 11 + [BASIC["U"]] * 14 + [BASIC["B"]] * 3
    free, _ = alloc.improve(BENCH, slots, ["U", "B"], BASIC, [])
    kept, refused = guarded.improve_guarded(BENCH, slots, ["U", "B"], BASIC, [])
    assert refused == 0 and alloc.lands_of(kept) == alloc.lands_of(free) != alloc.lands_of(slots)


def test_rule_is_e3s():
    good = {k: (0.6, 0.1, 100) for k in guarded.READINGS}
    good["color_screw_t3"] = (-0.5, 0.1, 100)
    two = {"cast_t3": (0.0, 0.1, 100)}
    assert all(guarded.verdict(good, two).values())
    for k, v in (("payable 5+", -0.26), ("color_screw_t3", 0.26), ("cast_t3", 0.49)):
        assert not all(guarded.verdict({**good, k: (v, 0.01, 100)}, two).values())
    assert not all(guarded.verdict(good, {"cast_t3": (-0.11, 0.01, 100)}).values())

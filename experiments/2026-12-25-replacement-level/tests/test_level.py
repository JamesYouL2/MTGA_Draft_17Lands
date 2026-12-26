import json
import os
import subprocess
import sys

import pytest

import heads
import level_report as lr

APP = os.environ.get("APP_COPY")
ALL = lr.FIXED + lr.CURVES


def test_edits_must_match_once():
    with pytest.raises(SystemExit):
        heads.edit({heads.ENGINE: "", heads.VALUE: ""}, "up15")


def test_heads_are_the_reports():
    assert set(heads.HEADS) == set(ALL) | {"gihwr-only"}
    assert lr.rr.built is not heads and lr.rr.built.LAND_CONSTS["seen"] == 0.428


CODE = '''
import json, sys
from types import SimpleNamespace
from src.advisor import deck_value as d
m = SimpleNamespace(get_metrics=lambda *a: (55.0, 4.0))
def card(wr, c, types=("Creature",)):
    return {"name": f"{c}{wr}", "types": list(types), "colors": list(c), "mana_cost": "{1}", "cmc": 2, "tags": [], "deck_colors": {"All Decks": {"gihwr": wr}}}
def level(good, bad):
    pool = [card(57.0, "W")] * good + [card(50.0, "W")] * bad
    seen = []
    real = d.make_fillers
    d.make_fillers = lambda *a: seen.append(real(*a)) or seen[-1]
    d.marginal_values([card(60.0, "W")], pool, m)
    d.make_fillers = real
    assert len(seen) == 1 and len(seen[0]) == 23
    return (seen[0][0]["deck_colors"]["All Decks"]["gihwr"] - 55.0) / 4.0
out = [level(*x) for x in ((0, 0), (0, 14), (5, 9), (14, 0), (10, 18), (10, 27), (13, 28))]
off = [card(60.0, "B"), card(60.0, "R"), card(60.0, "G"), card(60.0, "BR"), card(60.0, "W", ("Land",)), card(None, "B")]
out.append(d.filler_level(off, m) if hasattr(d, "filler_level") else 0.0)
print(json.dumps(out))
'''


@pytest.mark.skipif(not APP, reason="APP_COPY not set")
def test_levels(tmp_path):
    """The stand-in cards' rating in SDs from the mean, with real pools."""
    def run(head):
        folder = APP
        if head != "base":
            folder = str(tmp_path / head)
            os.makedirs(folder)
            subprocess.run([sys.executable, heads.__file__, APP, folder, head], check=True)
        r = subprocess.run([sys.executable, "-c", CODE], cwd=folder, capture_output=True, text=True, check=True)
        return json.loads(r.stdout)

    assert run("base") == pytest.approx([0.0] * 8)
    for h, x in heads.FIXED.items():
        assert run(h) == pytest.approx([x] * 8)
    late = run("picks-left")
    assert late == pytest.approx([0.18] * 4 + [0.16, -0.20, -0.36, 0.18])
    pool = run("pool")
    assert pool[0] == pytest.approx(0.18)
    assert pool[1] == pytest.approx(0.18 - 0.084 * 5.24) and pool[2] == pytest.approx(0.18 - 0.084 * 0.24)
    assert pool[3] == pytest.approx(0.18 + 0.084 * 8.76)
    assert pool[4] == pytest.approx(0.16 - 0.061 * 0.11)
    # Six cards taken: the best pair (BR) holds three above-average spells; a land
    # and a card with no rating don't count.
    assert pool[7] == pytest.approx(0.18 + (0.13 - 0.029 * 6 / 7) * (3 - 3.85 * 6 / 7))


def test_choose():
    def f(ok, value, *wins):
        won = [(h, "base") for h in ok] + list(wins)
        return lr.choose({h: h in ok for h in ALL}, lambda h: value.get(h, 0.0), lambda a, b: (a, b) in won)

    v = {"up15": 0.04, "up30": 0.05, "up45": 0.01, "picks-left": 0.07, "pool": 0.09}
    assert f([], v) == "keep the average"
    assert f(["up15", "up30"], v) == "port up30"
    assert f(["up45"], v).startswith("port up45 (the highest")
    late, pool = ("picks-left", "up30"), ("pool", "up30")
    assert f(["up30", "picks-left"], v, late) == "port up30"  # +0.02: not worth a curve
    assert f(["up30", "pool"], v, pool) == "port pool"
    assert f(["up30", "pool"], v) == "port up30"
    assert f(["picks-left"], v) == "port picks-left"
    assert f(["picks-left", "pool"], v, ("pool", "picks-left")) == "port picks-left"
    assert f(["pool"], {"pool": 0.02}) == "keep the average"

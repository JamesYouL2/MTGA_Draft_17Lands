import os
import shutil

import pytest

import heads
import repl_report as rr

APP = os.environ.get("APP_COPY")


def test_edits_must_match_once():
    with pytest.raises(SystemExit):
        heads.edit({heads.ENGINE: "", heads.VALUE: ""}, "floor")


@pytest.fixture(scope="module")
def copies(tmp_path_factory):
    """The few heads that are run; a copy of the app is 12 MB."""
    if not APP:
        pytest.skip("APP_COPY not set")
    root = tmp_path_factory.mktemp("copies")
    for h in ("r0.3", "r0.6", "r1.8", "r0.6-lands", "r0.6-halflands"):
        heads.build(APP, str(root / h), h)
    yield root
    shutil.rmtree(root)


@pytest.mark.skipif(not APP, reason="APP_COPY not set")
def test_every_head_builds_and_only_engine_heads_share_values():
    base = {n: open(os.path.join(APP, "src", "advisor", n), encoding="utf-8").read() for n in (heads.ENGINE, heads.VALUE)}
    made = {h: heads.edit(base, h) for h in heads.HEADS}
    assert len(made) == 40
    assert made["r0.0-floor"][heads.VALUE] == made["r0.0"][heads.VALUE] and made["r0.0-floor"][heads.ENGINE] == made["floor"][heads.ENGINE]
    for h, new in made.items():
        for name, text in new.items():
            compile(text, f"{h} {name}", "exec")
        assert new != base
        assert (new[heads.VALUE] == base[heads.VALUE]) == (not h.startswith("r"))
        if h.endswith("-points") and h.startswith("r"):
            assert new[heads.VALUE] == made[h.removesuffix("-points")][heads.VALUE]


def test_replacement_values(copies):
    """An empty slot is worth the replacement card: a playable a little below
    average adds its rating over that, and a worse one nothing."""
    import subprocess
    import sys

    code = '''
from types import SimpleNamespace
from src.advisor import deck_value as d
m = SimpleNamespace(get_metrics=lambda *a: (55.0, 4.0))
def card(n, wr, types=("Creature",), c="W", **k):
    s = {"gihwr": wr, "gnswr": 50.0, "iwd": k.get("iwd", 0.0)}
    return {"name": n, "types": list(types), "colors": [c], "mana_cost": "" if "Land" in types else "{1}{%s}" % c, "cmc": 2, "tags": [], "deck_colors": {"All Decks": s}}
pool = [card(f"w{i}", 57.0) for i in range(18)] + [card(f"u{i}", 56.0, c="U") for i in range(2)] + [card(f"r{i}", 45.0, c="R") for i in range(18)]
dual = card("Dual", 55.0, ("Land",)); dual["colors"] = ["W", "U"]
v = d.marginal_values([card("ok", 54.0), card("bad", 50.0), dual], pool, m)
print(len(d.make_fillers(d.filler_count(41), m)), d.make_fillers(1, m)[0]["deck_colors"]["All Decks"]["gihwr"], v["ok"], v["bad"], v["Dual"])
'''
    def run(head):
        folder = APP if head == "base" else str(copies / head)
        out = subprocess.run([sys.executable, "-c", code], cwd=folder, capture_output=True, text=True, check=True)
        return [float(x) for x in out.stdout.split()]

    n, level, ok, bad, dual = run("r0.6")
    assert (n, level) == (23, pytest.approx(52.6))
    assert ok == pytest.approx(12 / 23 * (54 - 52.6) / 4) and bad == dual == 0
    assert run("base")[2] < 0  # today's: the same playable makes the deck worse
    assert run("r1.8")[2] > ok > run("r0.3")[2] >= 0
    full, half = run("r0.6-lands")[4], run("r0.6-halflands")[4]
    assert full == pytest.approx(2 * half) and full == pytest.approx(0.428 * 1.84 / (100 * 0.2486 * 0.05048), rel=0.01)


def test_the_report_reads_this_folders_heads():
    """The lane run's folder has a heads.py too."""
    assert rr.built is heads and rr.built.LAND_CONSTS["seen"] == 0.428


def rules(monkeypatch, cands):
    monkeypatch.setattr(rr.rep, "CANDIDATES", tuple(cands))


def test_tune(monkeypatch):
    rules(monkeypatch, [h for h in heads.HEADS if h != "gihwr-only"])
    f = lambda best, *wins: rr.tune(lambda h: 1.0 if h == best else 0.0, lambda a, b: (a, b) in wins)  # noqa: E731
    assert f("r1.2") == ["r0.6"]
    assert f("r1.2", ("r1.2", "r0.6")) == ["r0.6-points"]
    assert f("r1.2", ("r1.2", "r0.6"), ("r1.2", "r0.6-points")) == ["r1.2"]
    won = ("r0.6-halflands", "r0.6")
    assert f("r0.6-halflands", won) == ["r0.6", "r0.6-halflands"]
    three = f("r0.6-halflands-points", ("r0.0", "r0.6"), ("r0.6-halflands-points", "r0.6-points"), ("floor", "base"))
    assert three == ["r0.6-points", "r0.6-halflands-points", "floor"]


def test_confirm(monkeypatch):
    heads3 = ["floor", "r0.0", "r0.0-floor"]
    rules(monkeypatch, heads3)
    keep = "keep today's deck value"

    def f(ok, *wins, frozen=heads3):
        won = [(h, "base") for h in ok] + list(wins)
        return rr.confirm({h: h in ok for h in heads3}, lambda a, b: (a, b) in won, lambda h: h in frozen)

    both = (("r0.0-floor", "floor"), ("r0.0-floor", "r0.0"))
    assert f([]) == f(heads3, *both, frozen=[]) == keep
    assert f(heads3, *both) == "port r0.0-floor"
    assert f(heads3, both[0]) == f(heads3) == f(["floor"]) == "port floor"
    assert f(heads3, ("r0.0", "floor")) == f(["r0.0"]) == f(heads3, frozen=["r0.0"]) == "port r0.0"
    assert f(["r0.0-floor"]) == "port r0.0-floor"
    assert rr.confirm(dict.fromkeys(heads3, True), lambda a, b: False, lambda h: True) == keep  # passing isn't a gain


def test_lands_are_added_to_the_deciding_judges():
    j = rr.judge("fit:")
    assert j.name == rr.JUDGES[0]
    assert j.win([{"deck_score_win": 50.0, "fit": 1.0, "land_value": 0.5}]) == pytest.approx([53.4])

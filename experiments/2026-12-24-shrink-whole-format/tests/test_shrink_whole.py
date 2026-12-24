import copy

import pytest

import folds
import shrink_report as rep


def template():
    groups = {"All Decks": {"gihwr": 1.0, "samples": 9}, "WU": {"gihwr": 1.0, "samples": 9}}
    return {"card_ratings": {"1": {"name": "A", "types": ["Creature"], "deck_colors": groups}}}


def counts(*won):
    """A fold a win count: 400 copies of A in WU decks, 800 in all."""
    return [{"All Decks": {"A": [800, 400, 0, 0]}, "WU": {"A": [400, w, 0, 0]}} for w in won]


def stats(data, group="WU"):
    s = data["card_ratings"]["1"]["deck_colors"][group]
    return s["gihwr"], s["samples"]


def test_the_judges_and_the_advisor_read_different_games():
    c = counts(400, 200, 240, 280)
    out = folds.rotation(template(), c, 0)
    # Fold 0 won every game: only the judges see it, though it has under 500 copies.
    assert stats(out["judge"]) == (100.0, 1600)
    assert stats(out["most-base"]) == (60.0, 1200)
    assert stats(out["most-gihwr-only"]) == (60.0, 1200)
    # A quarter alone has under 500 copies in the pair, so it isn't rated there.
    assert stats(out["quarter-base"]) == (0.0, 400) and stats(out["quarter-base"], "All Decks") == (50.0, 800)
    # n is the advisor's own 1,200 copies: 50 + 1200 / 2200 x 10.
    assert stats(out["most-shrink"]) == (55.45, 1200)


def test_every_rotation_reads_all_games_once():
    c = counts(1, 2, 3, 4)
    for f in range(4):
        out = folds.rotation(template(), c, f)
        rest = sum(range(1, 5)) - (f + 1)
        assert stats(out["judge"])[0] == round(100 * (f + 1) / 400, 2)
        assert stats(out["most-base"])[0] == round(100 * rest / 1200, 2)


def test_held_drafts_are_in_no_fold():
    assert folds.fold("d", {"d"}) == folds.HELD
    assert {folds.fold(str(i), set()) for i in range(100)} == {0, 1, 2, 3}


def test_fresh_drafts():
    d = lambda *ids: [{"id": i} for i in ids]
    assert folds.fresh(d("a", "b", "c", "e"), d("b"), 2) == d("a", "c")
    for sampled, keep in ((d("a", "b"), 2), (d("a", "a"), 2)):
        with pytest.raises(SystemExit):
            folds.fresh(sampled, d("b"), keep)


def rec(x):
    return {"sim": True, "win": {"deck score": x, "C": x}, "facts": {}, "rotation": 0}


def a_set():
    lab = {c: {i: rec(50.0) for i in range(4)} for c in rep.CELLS}
    return {**lab, "check-" + rep.AGAIN: {0: rec(50.0)}}


def test_checks_catch_each_fault():
    assert rep.check({"A": a_set()}, ["A"], 4) == [] and rep.check({}, ["A"], 4)
    for fault in (lambda s: s["quarter-shrink"].pop(1), lambda s: s["most-base"].pop(0),
                  lambda s: s.pop("most-gihwr-only"), lambda s: s["check-most-shrink"].update({0: rec(1.0)}),
                  lambda s: s.pop("check-most-shrink"), lambda s: s["most-shrink"][2].update(win=None)):
        bad = copy.deepcopy(a_set())
        fault(bad)
        assert rep.check({"A": bad}, ["A"], 4)


def readings(mean=0.0, half=0.015, **other):
    r = lambda m: {"mean": m, "low": m - half, "high": m + half}
    return {j: r(other.get(j.replace("+", "p").replace(" ", "_"), mean)) for j in ("deck score", "C", "C+", "D")}


def test_verdict():
    assert rep.verdict(readings())[1].startswith("passes")
    assert rep.verdict(readings(C=-0.006))[1].startswith("undecided")
    assert rep.verdict(readings(C=-0.02))[1].startswith("fails")
    assert rep.verdict(readings(deck_score=-0.02))[1].startswith("fails")
    assert rep.verdict(readings(D=-0.03))[1].startswith("passes")
    assert rep.verdict(readings(D=-0.04))[1].startswith("undecided")

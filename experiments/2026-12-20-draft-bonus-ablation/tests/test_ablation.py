import copy
import difflib
import os

import pytest

import ablation_report as rep
import heads

# This branch's engine is 4.36's, which 4.37 (71ef332) left unchanged.
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "src", "advisor", "engine.py")


def text():
    with open(SRC, encoding="utf-8") as f:
        return f.read()


def changes(head):
    """(lines a head removes from the engine, lines it adds)."""
    diff = list(difflib.ndiff(text().splitlines(), heads.edit(text(), head).splitlines()))
    return ([d[2:].strip() for d in diff if d.startswith("- ")],
            [d[2:].strip() for d in diff if d.startswith("+ ")])


def added(head):
    removed, new = changes(head)
    return new


def test_each_head_makes_only_its_changes():
    assert changes("no-power") == ([], ["power_bonus = 0"])
    assert changes("no-composition") == ([], ["role_mult = 1.0"])
    assert changes("neither") == ([], ["power_bonus = 0", "role_mult = 1.0"])
    assert changes("gihwr-only") == (["DECK_VALUE_WEIGHT = 1.0"], ["DECK_VALUE_WEIGHT = 0.0", "final_score = raw_gihwr"])


@pytest.mark.parametrize("head", ["no-power", "no-composition", "neither", "gihwr-only"])
def test_each_head_compiles_and_overrides_before_the_score_is_formed(head):
    edited = heads.edit(text(), head)
    compile(edited, head, "exec")
    score = edited.index("(base_score + power_bonus) * cast_mult * role_mult")
    for line in ("power_bonus = 0\n", "role_mult = 1.0\n"):
        if line.strip() in added(head):
            assert edited.index("                " + line) < score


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
    for fault in (lambda s: s["neither"].pop(1), lambda s: s["neither"][1].update(keys=[(1, 2)]),
                  lambda s: s["check-neither"][0]["graded"]["win"].update(C=51.0), lambda s: s.pop("check-no-power"),
                  lambda s: s["no-composition"][1].update(graded=None), lambda s: s["base"].pop(0)):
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
    both = {j: {"DSK": (-0.2, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict(read(0.0), both, (0.0, 0.004))[2] == ["DSK"]


def test_the_head_that_removes_most_and_passes_is_chosen():
    every = {h: True for h in rep.CANDIDATES}
    assert rep.choose(every) == "neither"
    assert rep.choose({**every, "neither": False}) == "no-composition"
    assert rep.choose({"neither": False, "no-composition": False, "no-power": True}) == "no-power"
    assert rep.choose({h: False for h in rep.CANDIDATES}) is None

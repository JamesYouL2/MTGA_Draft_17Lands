import copy
import pickle

import pytest

import four_report as rep
import heads
import shared_replay

ENGINE = (
    "            arch_weight = (\n                self.ARCH_WEIGHT_START\n"
    "                + (ramp_pick / self.ARCH_RAMP_PICKS) * self.ARCH_WEIGHT_RAMP\n            )\n"
    "                power_bonus = max(0, z_score * 10 * iwd_mult) if z_score > 0.5 else 0\n"
    "                    base_score *= 1.1\n"
    "                final_score = (base_score + power_bonus) * cast_mult\n"
    "    DECK_VALUE_WEIGHT = 1.0\n")
VALUE = heads.CURVE[1]


def test_all_four_is_the_four_singles_together():
    app = {heads.ENGINE: ENGINE, heads.VALUE: VALUE}
    texts = app
    for h in rep.SINGLES:
        assert heads.edit(app, h) != app
        texts = heads.edit(texts, h)
    assert texts == heads.edit(app, "all-four")
    with pytest.raises(SystemExit):
        heads.edit(texts, "no-ramp")


def copy_of(root, name, engine, value):
    folder = root / name / "src" / "advisor"
    folder.mkdir(parents=True)
    (folder / "engine.py").write_text(engine)
    (folder / "deck_value.py").write_text(value)
    return str(root / name)


def test_values_are_shared_only_by_the_same_deck_value_code_and_ratings(tmp_path):
    a, b = tmp_path / "a.gz", tmp_path / "b.gz"
    a.write_text("a"), b.write_text("b")
    base, other = copy_of(tmp_path, "base", "1", "v"), copy_of(tmp_path, "engine", "2", "v")
    curve = copy_of(tmp_path, "curve", "1", "w")
    mark = shared_replay.fingerprint
    assert mark(base, str(a)) == mark(other, str(a))
    assert len({mark(base, str(a)), mark(curve, str(a)), mark(base, str(b))}) == 3


def test_shared_values_are_checked_against_the_heads_own():
    calls = []
    v = shared_replay.Values(lambda pack, pool, m: calls.append(1) or {"A": 1.0}, {})
    card = [{"name": "A"}]
    for _ in range(shared_replay.CHECK_EVERY + 1):
        assert v(card, [], None) == {"A": 1.0}
    assert len(calls) == 2 and pickle.loads(pickle.dumps(v.known)) == v.known
    v.compute = lambda pack, pool, m: {"A": 2.0}
    with pytest.raises(SystemExit):
        for _ in range(shared_replay.CHECK_EVERY):
            v(card, [], None)


def test_what_is_ported():
    none = dict.fromkeys(rep.CANDIDATES, False)
    assert rep.choose(none) == "keep all four rules"
    assert rep.choose(dict.fromkeys(rep.CANDIDATES, True)) == "port all four removals"
    assert rep.choose({**none, "no-iwd": True}) == "port no-iwd alone"
    assert rep.choose({**none, "all-four": True}) == "keep all four rules"
    assert rep.choose({**none, "no-iwd": True, "no-curve": True}).startswith("port no-iwd alone; no-curve")


def draft(i, win=50.0, rank=1.0):
    return {"id": i, "skill": 0.5, "games": 50, "wins": i % 8, "losses": 3, "keys": [(1, 1)], "tops": ["A"],
            "picks": [[0, 0, rank, rank]], "off": {}, "sim": True, "short": False,
            "graded": {"win": {"deck score": win, "C": win, "C+": win}, "facts": {}}}


def a_set():
    lab = {k: {i: draft(i) for i in range(4)} for k in ("base",) + rep.HEADS}
    return {**lab, **{f"check-{h}": {0: draft(0)} for h in rep.AGAIN}}


def test_checks_pass_and_catch_each_fault():
    assert rep.check({"MKM": a_set()}, ["MKM"], 4) == []
    assert rep.check({"MKM": a_set()}, ["MKM", "DSK"], 4) == ["DSK: no results"]
    for fault in (lambda s: s["no-ramp"].pop(1), lambda s: s["no-ramp"][1].update(keys=[(1, 2)]),
                  lambda s: s["check-base"][0]["graded"]["win"].update(C=51.0), lambda s: s.pop("check-all-four"),
                  lambda s: s["no-ramp"][1].update(graded=None), lambda s: s["base"].pop(0)):
        bad = copy.deepcopy(a_set())
        fault(bad)
        assert rep.check({"MKM": bad}, ["MKM"], 4)


def read(m, se=0.006):
    return {"deck score": (m, se), "C": (m, se), "C+": (m, se), "D": (m, se)}


def test_a_head_passes_only_if_the_bounds_the_regret_and_every_set_hold():
    sets = {j: {"DSK": (0.0, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict(read(-0.01), sets, (0.0, 0.004))[1]
    assert not rep.verdict(read(-0.04), sets, (0.0, 0.004))[1]
    assert not rep.verdict({**read(0.0), "C": (-0.06, 0.006)}, sets, (0.0, 0.004))[1]
    assert not rep.verdict(read(0.0), sets, (0.009, 0.004))[1]
    both = {j: {"DSK": (-0.2, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict(read(0.0), both, (0.0, 0.004))[2] == ["DSK"]


def test_the_c_plus_guard_is_looser_but_binds():
    sets = {j: {"DSK": (0.0, 0.03)} for j in rep.RULE_JUDGES}
    assert rep.verdict({**read(0.0), "C+": (-0.08, 0.006)}, sets, (0.0, 0.004))[1]
    for judge in ("C+", "D"):
        assert not rep.verdict({**read(0.0), judge: (-0.095, 0.006)}, sets, (0.0, 0.004))[1]

"""The confirmation's rules: E3's cap, the four ranking rules and which V goes forward."""

import confirm_report as cr

G = ("rule", "registered", "builder")


def reading(c=(0.2, 0.01), cp=(0.2, 0.01), d=(0.15, 0.01), ds=(0.1, 0.02)):
    row = {"C": (*c, 100), "C+": (*cp, 100), "D": (*d, 100), "deck score": (*ds, 100)}
    return {g: dict(row) for g in G}


def sets_row(**sets):
    return {s: {"C": v, "C+": v} for s, v in sets.items()}


def test_e3_caps_by_the_deck_score_judge_alone():
    sh = {"15 lands": {"V": 0.63, "C+": 1.0, "deck score": 0.03, "pools": 100},
          "top-heavy": {"V": 0.04, "C+": 0.03, "deck score": 0.02, "pools": 100},
          "x": {"V": 0.30, "C+": 0.0, "deck score": 0.20, "pools": 100}}
    assert cr.e3_pass(sh) == {"15 lands": False, "top-heavy": True, "x": True}


def test_a_confirmed_candidate_passes_every_rule():
    rules = cr.confirmed(reading(), sets_row(A=[0.1, 0.02], B=[-0.03, 0.01]), ["A", "B"])
    assert all(rules.values())


def test_each_ranking_rule_can_fail():
    ok_sets = sets_row(A=[0.1, 0.02])
    assert not cr.confirmed(reading(d=(0.015, 0.01)), ok_sets, ["A"])["1. 3 SEs on C_e and C+_e, 2 on D_e"]
    assert not cr.confirmed(reading(ds=(-0.2, 0.02)), ok_sets, ["A"])[
        "2. deck score judge's upper bound not below -0.05"]
    r = reading()
    r["builder"]["C"] = (-0.01, 0.01, 100)
    assert not cr.confirmed(r, ok_sets, ["A"])["3. C_e and C+_e one sign under all colorings"]
    bad = sets_row(A=[0.1, 0.02], DMU=[-0.068, 0.008])  # upper bound -0.052
    assert not cr.confirmed(reading(), bad, ["A", "DMU"])["4. no headline set below -0.05 on C_e or C+_e"]
    assert all(cr.confirmed(reading(), bad, ["A"]).values())  # a flagged set doesn't count


def test_which_one_goes_forward():
    both = {"V2": True, "V3": True}
    big = {"C": (0.05, 0.01, 9), "C+": (0.04, 0.01, 9)}
    assert cr.choose(both, big)[1] == "V3"
    small = {"C": (0.02, 0.005, 9), "C+": (0.02, 0.005, 9)}  # 4 SEs but under 0.03
    assert cr.choose(both, small)[1] == "V2"
    noisy = {"C": (0.05, 0.02, 9), "C+": (0.05, 0.01, 9)}
    assert cr.choose(both, noisy)[1] == "V2"
    assert cr.choose({"V2": False, "V3": True}, small)[1] == "V3"
    assert cr.choose({"V2": False, "V3": False}, big) == ("neither confirmed", None)

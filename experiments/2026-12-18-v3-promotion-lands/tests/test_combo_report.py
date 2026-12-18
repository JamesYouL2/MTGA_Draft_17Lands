"""P0's pair checks, the interaction, the decision table and Part B's grouping."""

import copy

import numpy as np

import combo_report as cr
import same_pool
from test_same_pool import fake_record

REQUIRED = [r for r in same_pool.ROLES if r not in same_pool.OPTIONAL]
A, B = {"A": 23, "Plains": 17}, {"B": 23, "Plains": 17}


def record(i, first, top, first_win, lands=17):
    """Two builds, A and B; B is top-rated. first is A or B."""
    r = fake_record(i, {role: 50.0 for role in REQUIRED})
    ia, ib = r["roles"]["first"], r["roles"]["top"]
    r["decks"][ia]["cards"], r["decks"][ib]["cards"] = dict(A), dict(B)
    r["decks"][ia]["rating"], r["decks"][ib]["rating"] = 75.0, 76.0
    for d in r["decks"]:
        d.setdefault("rating", 75.0)
    r["roles"]["first"] = ia if first == A else ib
    f = r["decks"][r["roles"]["first"]]
    f["win"] = {g: {j: first_win for j in same_pool.JUDGE_NAMES} for g in same_pool.GRADINGS}
    f["facts"] = {"lands": lands, "q_mean": 0.0, "cmc_mean": 3.0, "n_colors": 2, "duals": 0}
    r["generated"] = [ia, ib]
    r["shown"] = [ia, ib]
    return r


def runs(per_label):
    wrap = lambda recs, label: {"MKM": cr.prepare(
        {"set": "MKM", "records": copy.deepcopy(recs), "sampled": {"main": len(recs)}, "left_out": [],
         "decks_only": False, "label": label, "scorer": "V3.json" if label.startswith("V3") else None},
        cr.slim)}
    return {label: wrap(recs, label) for label, recs in per_label.items()}


def four(v0, v3, v0np, v3np):
    return runs({"V0": v0, "V3": v3, "V0np": v0np, "V3np": v3np})


def test_p0_passes_when_each_no_promotion_head_puts_the_top_deck_first():
    promo = [record(0, A, B, 50.0)]  # the promotion put A first; B is top-rated
    nopromo = [record(0, B, B, 51.0)]
    assert cr.p0(four(promo, promo, nopromo, nopromo), ["MKM"]) == []


def test_p0_catches_a_no_promotion_head_that_shows_another_deck_first():
    promo = [record(0, A, B, 50.0)]
    fails = cr.p0(four(promo, promo, promo, promo), ["MKM"])
    assert any("V0np's first deck is not V0's top-rated deck" in f for f in fails)


def test_interaction_is_the_difference_of_the_two_removals():
    v0 = [record(i, A, B, 50.0) for i in range(3)]
    v0np = [record(i, B, B, 51.0) for i in range(3)]  # removal +1 under V0
    v3 = [record(i, A, B, 52.0) for i in range(3)]
    v3np = [record(i, B, B, 52.5 + i) for i in range(3)]  # removal +0.5, +1.5, +2.5 under V3
    d = cr.interaction(four(v0, v3, v0np, v3np), "C", "rule", ["MKM"])
    np.testing.assert_allclose(d["MKM"], [-0.5, 0.5, 1.5])


def test_the_decision_table():
    assert cr.decide(True, True) == "port V3 on the app without the promotion"
    assert cr.decide(True, False).startswith("port V3 alone")
    assert cr.decide(False, True).startswith("the combined change is not confirmed")


def test_removal_rule_needs_every_lower_bound_above_the_margin():
    row = {"C": (0.05, 0.01, 9), "C+": (0.02, 0.01, 9), "D": (0.03, 0.01, 9), "deck score": (0.0, 0.02, 9)}
    R = {g: dict(row) for g in same_pool.GRADINGS}
    assert all(cr.removal_holds(R, {"S": {"C": [0.0, 0.01], "C+": [0.0, 0.01]}}, ["S"]).values())
    R["rule"]["deck score"] = (-0.04, 0.01, 9)  # lower bound -0.0596
    assert not cr.removal_holds(R, {}, [])["every judge's lower bound above -0.05"]


def test_transitions_are_labeled_by_land_counts():
    assert cr.transition(17, 17) == "same land count"
    assert cr.transition(17.0, 16.0) == "17 → 16"


def test_min_pool_keeps_the_same_pools_in_every_head(tmp_path):
    import gzip
    import json

    for label in cr.LABELS:
        recs = [record(i, A, B, 50.0) for i in range(3)]
        for i, r in enumerate(recs):
            r["pool"] = {"A": 40 + i}  # 40, 41, 42 cards
        out = {"set": "MKM", "records": recs, "sampled": {"main": 3}, "left_out": [], "decks_only": False,
               "label": label, "scorer": "V3.json" if label.startswith("V3") else None}
        with gzip.open(tmp_path / f"sp-{label}-MKM.json.gz", "wt") as f:
            json.dump(out, f)
    runs = cr.load(str(tmp_path), min_pool=41)
    for label in cr.LABELS:
        assert [r["pool_n"] for r in runs[label]["MKM"]["records"]] == [41, 42]


def test_a_reading_with_no_spread_shows_as_exact():
    assert cr.fmt0((1.82, 0.0, 9)) == "+1.82 (exact)"
    assert cr.fmt0((1.82, 0.5, 9)).startswith("+1.82 (0.50)")

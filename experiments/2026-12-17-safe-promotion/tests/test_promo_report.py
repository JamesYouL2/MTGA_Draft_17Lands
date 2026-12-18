"""P0 and the paired reading of the promotion report."""

import copy

import numpy as np

import promo_report as pr
import same_pool
from test_same_pool import fake_record

REQUIRED = [r for r in same_pool.ROLES if r not in same_pool.OPTIONAL]


def record(i, first_cards, top_cards, safe_cards, fires, first_win):
    r = fake_record(i, {r: 50.0 for r in REQUIRED + ["safe"]})
    for role, cards in (("first", first_cards), ("top", top_cards), ("safe", safe_cards)):
        r["decks"][r["roles"][role]]["cards"] = dict(cards)
    r["decks"][r["roles"]["first"]]["win"] = {
        g: {j: first_win for j in same_pool.JUDGE_NAMES} for g in same_pool.GRADINGS}
    r["generated"] = [r["roles"]["top"], r["roles"]["safe"]]
    # A real record keeps each deck once; the first deck is one of the two.
    r["shown"] = [r["roles"]["top"], r["roles"]["safe"]]
    r["fires"] = fires
    return r


def runs(base_recs, head_recs):
    wrap = lambda recs: {"MKM": {"records": recs, "sampled": {"main": len(recs)}, "left_out": [],
                                 "decks_only": False}}
    return {"base": wrap(base_recs), "head": wrap(head_recs), "gap3": wrap(copy.deepcopy(base_recs))}


SOUP, SAFE = {"A": 23, "Plains": 17}, {"B": 23, "Plains": 17}


def test_p0_passes_when_head_shows_the_top_deck_first():
    base = [record(0, SAFE, SOUP, SAFE, True, 50.0)]
    head = [record(0, SOUP, SOUP, SAFE, False, 51.0)]
    assert pr.p0(runs(base, head), ["MKM"]) == []


def test_p0_catches_a_head_that_shows_another_deck_first():
    base = [record(0, SAFE, SOUP, SAFE, True, 50.0)]
    head = [record(0, SAFE, SOUP, SAFE, False, 50.0)]
    fails = pr.p0(runs(base, head), ["MKM"])
    assert any("not base's top-rated deck" in f for f in fails)


def test_p0_catches_different_pools_and_a_fired_promotion_without_safe_core_first():
    base = [record(0, SOUP, SOUP, SAFE, True, 50.0)]
    head = [record(1, SOUP, SOUP, SAFE, False, 50.0)]
    fails = "\n".join(pr.p0(runs(base, head), ["MKM"]))
    assert "different pools" in fails
    base = [record(0, SOUP, SOUP, SAFE, True, 50.0)]
    fails = "\n".join(pr.p0(runs(base, [record(0, SOUP, SOUP, SAFE, False, 50.0)]), ["MKM"]))
    assert "isn't Safe Core" in fails


def test_paired_reading_is_head_first_minus_base_first():
    base = [record(i, SAFE, SOUP, SAFE, True, 50.0) for i in range(3)]
    head = [record(i, SOUP, SOUP, SAFE, False, 50.0 + i) for i in range(3)]
    d = pr.paired(runs(base, head), "head", "base", "C", "rule", ["MKM"])
    assert np.allclose(d["MKM"], [0.0, 1.0, 2.0])

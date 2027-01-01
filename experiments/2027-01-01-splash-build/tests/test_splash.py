import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import break_even as B  # noqa: E402
import make_units as U  # noqa: E402
import splash_read as R  # noqa: E402
import splash_report as P  # noqa: E402


def card(name, cost="", rate=55.0, types=("Creature",), text="", colors=None):
    return {"name": name, "mana_cost": cost, "types": list(types), "oracle_text": text, "cmc": 2, "tags": [], "count": 1,
            "colors": colors or [c for c in "WUBRG" if c in cost], "deck_colors": {"All Decks": {"gihwr": rate, "samples": 1000}}}


class App:
    class metrics:
        @staticmethod
        def get_metrics(*_):
            return 55.0, 4.0


WB = [card(f"{c}{i}", f"{{1}}{{{c}}}", 54 + i / 4) for c in "WB" for i in range(12)]
JUNK = [card(f"junk{i}", "{R}{R}", 45) for i in range(16)]   # the deck score asks fewer spells of a small pool
DUAL = card("WG land", types=("Land",), colors=["W", "G"], text="{T}: Add {G} or {W}.", rate=55.0)


def names(deck):
    return {c["name"]: c["count"] for c in deck}


def test_the_best_cards_go_in_for_the_worst():
    pool = [*WB, *JUNK, DUAL, card("bomb", "{3}{G}", 66), card("good", "{1}{G}", 58), card("two pips", "{G}{G}", 70), card("bad", "{G}", 50),
            card("no source", "{R}", 70)]
    two, one, both = (names(f(App, pool)) for f in (A.two, A.splashed(1), A.splashed(2)))
    spells = lambda d: {n for n in d if n in {c["name"] for c in pool} and n != "WG land"}  # noqa: E731
    assert spells(one) - spells(two) == {"bomb"} and spells(both) - spells(two) == {"bomb", "good"}
    assert len(spells(two)) == len(spells(one)) == len(spells(both)) == 23 and {sum(d.values()) for d in (two, one, both)} == {40}
    worst = sorted(spells(two), key=lambda n: next(c["deck_colors"]["All Decks"]["gihwr"] for c in pool if c["name"] == n))
    assert spells(two) - spells(one) <= set(worst[:2]) and one["WG land"] == 1 and one.get("Forest", 0) >= 1


@pytest.mark.parametrize("pool", [
    [*WB, *JUNK, card("bomb", "{3}{G}", 66)],                       # no source of green
    [*WB, *JUNK, DUAL, card("bad", "{3}{G}", 50)],                  # worse than the card it would replace
    [*WB[:20], *JUNK, DUAL, card("bomb", "{3}{G}", 66)],            # too few spells of two colors
])
def test_without_a_fair_splash_the_deck_stays(pool):
    assert names(A.splashed(1)(App, pool)) == names(A.two(App, pool))


def test_the_penalty_is_cut_and_put_back():
    from src.advisor import deck_scorer

    seen, old = [], dict(deck_scorer.WEIGHTS)
    app = type("X", (), {"build": staticmethod(lambda pool: seen.append(dict(deck_scorer.WEIGHTS)))})
    A.penalty(0.5)(app, [])
    A.penalty(0.0)(app, [])
    assert [s["splash"] for s in seen] == [-0.75, 0] and [s["missing_fixing"] for s in seen] == [-1.25, 0]
    assert seen[0]["three_colors"] == old["three_colors"] and deck_scorer.WEIGHTS == old


def test_units_hold_both_pools():
    draft = {"id": "d", "picks": [[1, 1, "a", ["a", "b"], []], [3, 14, "c", ["c"], ["a", "a", "Swamp"]]]}
    got = U.units([{"units": {"d": {"shipped": {"pool": {"x": 2, "Forest": 1}}}}}], [draft, {"id": "left out", "picks": []}])
    assert got == [[{"id": "d:app", "pool": {"x": 2}}, {"id": "d:player", "pool": {"a": 2, "c": 1}}]]


def test_every_arm_is_read_and_every_reader_has_the_pairs():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}
    assert all(m.PAIRS is R.PAIRS for m in (R.three_read, R.one_read, R.lean_read, R.set_read))


def deck(luck, names=None, stranded=0.0, size=1, best=2.0, fixers=2, sample="app", score=-1.5):
    return {"luck": luck, "names": luck if names is None else names, "facts": 0.0, "stranded": stranded, "size": size, "best": best,
            "fixers": fixers, "sample": sample, "score": score}


def test_a_mean_has_the_sets_spread_for_its_se():
    rows = [("a", deck(1.0)), ("a", deck(1.0)), ("b", deck(0.0)), ("b", deck(0.0))]
    m, se = P.mean(rows, lambda r: r["luck"])
    assert m == 0.5 and se == pytest.approx((2 * 1.0 * 2 / 1) ** 0.5 / 4)


def test_the_words():
    rows = lambda **k: [(s, deck(**{**k, "luck": k["luck"] + e})) for s, e in (("a", 0.01), ("b", -0.01), ("c", 0.0))]  # noqa: E731
    assert P.does(P.group(rows(luck=0.5))) == "PAYS"
    assert P.does(P.group(rows(luck=-0.5))) == "LOSES"
    assert P.does(P.group(rows(luck=-0.2, names=-0.5, stranded=-1.0))) == "NOT SETTLED"  # loses only at the high charge
    good, bad = [0.1, 0.02], [-0.1, 0.02]
    assert P.gains({"luck": good, "names": good, "facts": good}) == "PASSES"
    assert P.gains({"luck": good, "names": good, "facts": bad}) == "NO GAIN SHOWN"
    assert P.gains({"luck": good, "names": bad, "facts": good}) == "HURTS"


def result(s):
    pair = {"pools": 10, "luck": 1.0, "names": 1.0, "facts": 1.0}
    half = {"mulligans": [0.02, -13.0], "costs": {"seen": -6.0}}
    read = {f"{a} - {b}": [-2.0 if a == "weaker" else 0.1, 0.1] for a, b in R.PAIRS}
    rows = [deck(0.5, size=k, best=b, fixers=f, sample=w, score=q) for k in (1, 2, 3) for b in (0.2, 0.7, 1.2, 2.0) for f in (1, 3)
            for w in ("app", "player") for q in (-7, -5, -3.5, -2.5, -1.5, -0.5, 1) for _ in range(10)]
    return {"set": s, "smoke": False, "sampled": 2000, "read": 2000, "readings": {g: dict(read) for g in P.ALL},
            "deals": {g: [1.0, -1.0] * 5 for g in P.ALL}, "prices": {"1": half, "2": half}, "pools": {"app": 1000, "player": 1000},
            "changed": {p: {"app": pair, "player": pair} for p in read}, "splashes": rows}


def test_the_report_says_it_all_or_nothing():
    res = {s: result(s) for s in "abc"}
    lines, out = P.report(res, list("abc"))
    assert out["verdict"]["one bomb splashed, with two fixers or more"] == "PAYS" and "too few" not in "\n".join(lines)
    res["a"]["read"] = 100
    lines, out = P.report(res, list("abc"))
    assert out == {"r0": False} and "no reading" in lines[-1]


def test_break_even_finds_what_was_put_in():
    rng, n = np.random.default_rng(0), 12000
    size, fixers, sets = rng.integers(1, 4, n), rng.integers(0, 5, n), rng.integers(0, 19, n)
    c, gain = np.array([B.cell(s, f) for s, f in zip(size, fixers)]), rng.uniform(0, 20, n)
    y = 0.25 * gain - (1 + 0.5 * size + (fixers < 2)) + rng.normal(0, 1, n)
    b, again = B.fit(gain, y, c, sets, 9)
    assert b[0] == pytest.approx(0.25, abs=0.01) and again.shape == (B.DRAWS, 10)
    assert b[1 + B.cell(1, 2)] / b[0] == pytest.approx(6, abs=0.5) and b[1 + B.cell(2, 1)] / b[0] == pytest.approx(12, abs=0.5)
    assert B.label(B.cell(3, 7)) == (3, "3 or more")


def test_what_the_app_asks_is_what_the_deck_score_charges():
    from src.advisor.deck_scorer import WEIGHTS

    assert B.CHARGE == {k: -WEIGHTS[k] for k in B.CHARGE} and B.PER_SD == WEIGHTS["card_quality"] / A.SPELLS
    assert B.charged(1, 2) == pytest.approx((1.9, 3.64), abs=0.01) and B.charged(3, 0)[0] == pytest.approx(7.7)


def test_a_set_without_mulligans_pays_the_others_price(tmp_path):
    import json

    path = tmp_path / "mana.json"
    for which, want in (("KTK", [0.0, -1.0]), ("DMU", R.MULLIGAN)):
        path.write_text(json.dumps({"set": which, "1": {"mulligans": [0.0, -1.0], "mark": 7}, "2": {"mulligans": [0.0, -1.0]}}))
        R.price_mulligans(path, which)
        got = json.loads(path.read_text())
        assert got["1"] == {"mulligans": want, "mark": 7} and got["2"]["mulligans"] == want

import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import make_units as U  # noqa: E402
import refit_read as R  # noqa: E402
import refit_report as P  # noqa: E402


def score(app_deck, colors, splash):
    from src.advisor import deck_scorer

    class metrics:
        @staticmethod
        def get_metrics(*_):
            return 55.0, 4.0

    return deck_scorer.calculate_holistic_score(app_deck, colors, 42, metrics, splash_colors=splash)[0]


def spell(name, color, n=1):
    return {"name": name, "mana_cost": f"{{1}}{{{color}}}", "types": ["Creature"], "colors": [color], "cmc": 2, "count": n, "tags": [],
            "oracle_text": "", "deck_colors": {"All Decks": {"gihwr": 56.0, "samples": 1000}}}


def deck(off):
    from src import constants

    basics = [{"name": n, "types": ["Land", "Basic"], "colors": [c], "cmc": 0, "count": k, "tags": [], "mana_cost": "", "oracle_text": "",
               "deck_colors": {}} for n, c, k in (("Plains", "W", 8), ("Swamp", "B", 7), ("Forest", "G", 2))]
    assert constants.CARD_COLORS
    return [spell("a", "W", 12), spell("b", "B", 11 - off), spell("c", "G", off), *basics]


def under(charges, off, splash, everywhere=False):
    """The score that Suggest Deck sees with these charges, or as shipped."""
    seen = []
    app = type("X", (), {"build": staticmethod(lambda pool: seen.append(score(deck(off), ["W", "B", "G"], splash)))})
    A.charging(charges, everywhere)(app, [])
    return seen[0]


def test_a_splash_pays_the_new_charges_and_three_colors_the_old():
    from src.advisor import deck_scorer

    weights, features = deck_scorer.WEIGHTS, deck_scorer.deck_features
    now = score(deck(2), ["W", "B", "G"], ["G"])
    assert under(A.SHIPPED, 2, ["G"]) == pytest.approx(now)
    # no fixer in the deck: two short
    assert under(A.REFIT, 2, ["G"]) - now == pytest.approx(0.4 + 2 * 0.1 + 2 * 2.14, abs=0.11)
    assert under(A.FIXERS, 2, ["G"]) - now == pytest.approx(2 * 2.14, abs=0.11)
    assert under(A.REFIT, 6, []) == pytest.approx(score(deck(6), ["W", "B", "G"], []))
    # everywhere: three main colors pay less for missing fixers too, and keep their own charge
    assert under(A.REFIT, 6, [], True) - score(deck(6), ["W", "B", "G"], []) == pytest.approx(2 * 2.14, abs=0.11)
    assert under(A.REFIT, 2, ["G"], True) == pytest.approx(under(A.REFIT, 2, ["G"]))
    assert deck_scorer.WEIGHTS is weights and deck_scorer.deck_features is features


def test_builds_ask_the_patched_scorer():
    """builds.py must reach deck_features through deck_scorer, not its own copy."""
    from src.advisor import builds, deck_scorer

    assert not hasattr(builds, "deck_features") and not hasattr(builds, "WEIGHTS")
    assert builds.calculate_holistic_score.__globals__ is vars(deck_scorer)


def test_new_pools_only_and_none_twice():
    draft = lambda i, c: {"id": i, "picks": [[1, 1, c, [c], []]]}  # noqa: E731
    graded = {"units": {i: {"shipped": {"pool": {"x": 1, "Forest": 2}}} for i in ("old", "n1")}}
    got = U.units({"old"}, [[draft("old", "a"), draft("n1", "b")], [draft("n1", "b"), draft("n2", "c")]], [graded])
    assert got == {"player": [{"id": "n1:player", "pool": {"b": 1}}, {"id": "n2:player", "pool": {"c": 1}}],
                   "app": [{"id": "n1:app", "pool": {"x": 1}}]}


def test_every_reader_has_the_pairs():
    assert all(m.PAIRS is R.PAIRS for m in R.MODULES) and {x for p in R.PAIRS for x in p} == {a.name for a in A.EXPERIMENT.arms}
    assert {f"{a} - {b}" for a, b in R.PAIRS} == {*P.PAIRS, "weaker - two"}


def result(s, who, value=0.3, smoke=False):
    other = {"player": "app", "app": "player"}[who]
    pair = {"pools": 100, "luck": 30.0, "names": 30.0, "facts": 30.0}
    half = {"mulligans": [0.02, -13.0], "costs": {"seen": -6.0}}
    read = {"weaker - two": [-5.0, 0.2], **{p: [value, 0.05] for p in P.PAIRS}}
    return {"set": s, "smoke": smoke, "sampled": 1500, "read": 1500, "readings": {g: dict(read) for g in P.ALL},
            "deals": {g: [1.0, -1.0] * 5 for g in P.ALL}, "prices": {"1": half, "2": half}, "pools": {who: 1500, other: 0},
            "changed": {p: {who: pair, other: dict.fromkeys(pair, 0)} for p in read}, "splashes": [],
            "off": {a: {"decks": 1500, "splash": 150, "more": 30} for a in ("shipped", "refit", "fixers", "everywhere")},
            "fixing": {"pool": 6.0, "cards": 1.0}}


def test_the_rule():
    good, flat, bad = [0.3, 0.1], [0.0, 0.1], [-0.3, 0.1]
    of = lambda player, app=flat, facts=flat: {"player": {"luck": good, "names": player, "facts": facts},  # noqa: E731
                                              "app": {"luck": app, "names": flat, "facts": flat}}
    assert P.verdict(of(good)) == "PASSES" and P.verdict(of(flat)) == "NO GAIN SHOWN" and P.verdict(of(bad)) == "HURTS"
    assert P.verdict(of(good, app=bad)) == "HURTS" and P.verdict(of(good, facts=bad)) == "NO GAIN SHOWN"


def test_the_report_says_it_all_or_nothing():
    sets = ["a", "b", "KTK"]
    res = {w: {s: result(s, w, 0.3 if s != "KTK" else 0.0) for s in sets} for w in P.WHO}
    lines, out = P.report(res, sets)
    assert out["verdict"] == {"refit": "NO GAIN SHOWN", "everywhere": "NO GAIN SHOWN", "everywhere, three-color sets": "NO GAIN SHOWN"}
    res = {w: {s: result(s, w) for s in sets} for w in P.WHO}
    lines, out = P.report(res, sets)
    assert set(out["verdict"].values()) == {"PASSES"} and "10.0%" in "\n".join(lines)
    res["app"]["b"]["read"] = 200
    assert P.report(res, sets)[1] == {"r0": False}
    del res["app"]["b"]
    assert P.report(res, sets)[1] == {"r0": False}

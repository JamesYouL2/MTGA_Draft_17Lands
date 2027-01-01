import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import drafts_read as R  # noqa: E402
import drafts_report as P  # noqa: E402


def test_the_charges_are_in_force_for_picks_and_decks_then_gone():
    from src.advisor import deck_scorer

    seen, old = [], deck_scorer.WEIGHTS
    look = staticmethod(lambda *_: seen.append(dict(deck_scorer.WEIGHTS)))
    app = type("X", (), {"advise": look, "build": look})
    A.advise(app, [], [], 1, 1)
    A.deck(app, [])
    assert seen == [{**old, "splash": -1.1, "splash_spells": -0.3, "missing_fixing": -0.36}] * 2
    assert deck_scorer.WEIGHTS is old and old["missing_fixing"] == -2.5


def test_every_reader_has_the_pairs():
    assert all(m.PAIRS is R.PAIRS for m in R.MODULES) and {x for p in R.PAIRS for x in p} == {a.name for a in A.EXPERIMENT.arms}
    assert P.PAIR in {f"{a} - {b}" for a, b in R.PAIRS} and P.base.POWER in {f"{a} - {b}" for a, b in R.PAIRS}
    assert R.three_read.lean_read.luck_reading is R.three_read.luck_reading


def test_the_rule():
    assert P.verdict([[0.0, 0.03], [0.02, 0.04]]) == "NO HARM" and P.verdict([[-0.05, 0.02], [0.0, 0.02]]) == "NO HARM"
    assert P.verdict([[-0.3, 0.1], [0.3, 0.1]]) == "HURTS" and P.verdict([[0.0, 0.2], [0.0, 0.02]]) == "NOT SETTLED"


def test_the_report_has_its_verdict_and_how_many_decks_splash():
    cells = {"gihwr-only - shipped": [-1.0, 0.1], P.PAIR: [0.01, 0.02]}
    half = {"mulligans": [0.02, -14.0], "costs": {"seen": -6.0}}
    arms = ("shipped", "everywhere", "gihwr-only")
    r = {"smoke": False, "read": 1000, "decks": 5, "readings": {g: cells for g in P.base.ALL}, "without players": {g: cells for g in P.base.GRADERS},
         "judges": {p: {"C": [0.0, 0.1]} for p in cells}, "differ": dict.fromkeys(cells, 0.5), "deals": {g: [1.0, -1.0] * 4 for g in P.base.ALL},
         "luck slope": [0.3, 0.31], "facts": {a: dict.fromkeys(P.base.FACTS, 1.0) for a in arms}, "kinds": {a: {"blue": 1.0} for a in arms},
         "prices": {"1": half, "2": half}, "off": {a: {"decks": 1000, "splash": 20, "more": 10} for a in arms}}
    lines, out = P.report({s: r for s in "ab"}, list("ab"), 1000)
    assert out["verdict"] == {"everywhere": "NO HARM"} and "| everywhere | 97.0% | 2.0% | 1.0% |" in lines
    lines, out = P.report({s: {**r, "read": 10} for s in "ab"}, list("ab"), 1000)
    assert not out["r0"] and "NO HARM" not in "\n".join(lines)

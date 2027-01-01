import os
import sys
from math import isclose

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import fit_lanes as F  # noqa: E402
import lanes as L  # noqa: E402
import picks_read as R  # noqa: E402
import picks_report as P  # noqa: E402

FIT = {"rate": 0.5, "end": 0.4, "start": 0.5, "depth": {"splash": 1.0, "three": 2.0, "more": 3.0}}


def card(cost, *colors, types=("Creature",)):
    return {"name": cost, "mana_cost": cost, "colors": list(colors), "types": list(types), "cmc": 2}


def test_which_decks_cast_a_card():
    assert L.casts(card("{1}{W}", "W"), ("W", "U"), None) and not L.casts(card("{1}{R}", "R"), ("W", "U"), None)
    assert L.casts(card("{1}{R}", "R"), ("W", "U"), "R") and not L.casts(card("{R}{R}", "R"), ("W", "U"), "R")   # a splash pays for one pip
    assert L.casts(card("{R}{R}", "R"), ("W", "U", "R"), None) and L.casts(card("{R/W}{R/W}", "R", "W"), ("W", "U"), None)
    assert L.casts(card("", types=("Land",)), ("W", "U"), None)


def test_a_lead_counts_for_more_later_and_more_colors_for_more_early():
    decks = [(("W", "U"), None, 77.0), (("W", "B"), None, 76.0), (("W", "U", "B"), None, 75.0)]
    early, late = L.chances(decks, 5, FIT), L.chances(decks, 45, FIT)
    assert isclose(sum(early), 1) and isclose(sum(late), 1) and late[0] > early[0] and early[2] > late[2]
    assert L.fillers(0, FIT) == 22 and L.fillers(45, FIT) == 0 and L.fillers(0, {"rate": 1.0}) == 23


def test_the_settings_are_in_force_then_gone():
    from src.advisor import builds, deck_builder, deck_scorer, deck_value
    from src.advisor.engine import DraftAdvisor

    look = lambda: (deck_scorer.WEIGHTS["three_colors"], deck_scorer.WEIGHTS["splash"], deck_value.draft_builds,  # noqa: E731
                    deck_builder.draft_builds, DraftAdvisor._calculate_castability_v5)
    old, seen, app = look(), [], type("X", (), {"advise": lambda *_: seen.append(look()), "build": lambda *_: seen.append(look())})()
    by = {a.name: a for a in A.EXPERIMENT.arms}
    for name in ("builds", "modeled", "cheap"):
        by[name].draft.call(app, [], [], 1, 1)
        by[name].deck.call(app, [])
    assert look() == old and old[0] == -3.3
    assert [s[0] for s in seen] == [-3.3] * 4 + [-A.CHEAP] * 2 and {s[1] for s in seen} == {-1.1}
    assert all(s[2] is s[3] and s[2] is not builds.draft_builds for s in seen)
    assert [s[4] is A.modeled for s in seen] == [False, False, True, False, True, False]


def test_every_reader_has_the_pairs():
    assert all(m.PAIRS is R.PAIRS for m in R.drafts_read.MODULES) and {x for p in R.PAIRS for x in p} == {a.name for a in A.EXPERIMENT.arms}
    assert set(P.STEPS) < set(R.PAIRS) and P.base.POWER == " - ".join(R.PAIRS[0])
    assert R.split([0, 1, 3, 4, 9]) == {"decks": 5, "splash": 2, "more": 2}


def test_the_fit_finds_a_width_it_was_dealt():
    import numpy as np

    rng, true, picks = np.random.default_rng(1), {**FIT, "rate": F.RATES[0]}, []
    for _ in range(1500):
        have = int(rng.integers(1, 46))
        decks = [(("W", "U"), None, float(rng.normal(76, 1))), (("B", "R"), None, float(rng.normal(76, 1))), (("W", "B", "G"), None, float(rng.normal(75, 1)))]
        final = decks[rng.choice(3, p=L.chances(decks, have, true))]
        cards = [card("{W}", "W"), card("{R}", "R"), card("{G}", "G")]
        by = [[s, L.kind(m, c), "".join("01"[L.casts(x, m, c)] for x in cards)] for m, c, s in decks]
        picks.append({"have": have, "did": [int(L.casts(x, final[0], final[1])) for x in cards], "took": [1, 0, 0], "by": {str(r): by for r in F.RATES}})
    got = F.fitted(picks)
    assert abs(got["end"] + got["start"] / 2 - 0.65) < 0.12 and abs(got["depth"]["three"] - 2.0) < 0.6
    told = F.tried(picks, got)
    assert told["loss"] < told["average"] and sum(b[2] for b in told["bins"]) == 4500 and sum(b[2] for b in told["taken"]) == 1500


def test_the_rules():
    up, flat, down, wide = [0.3, 0.05], [0.0, 0.02], [-0.3, 0.05], [0.0, 0.2]
    assert P.verdict([up, up], flat, [flat, flat]) == "PASSES" and P.verdict([up, up], down, [flat, flat]) != "PASSES"
    assert P.verdict([up, up], flat, [flat, wide]) == "GAINS, BUT MAY HARM OTHER SETS" and P.verdict([up, down], flat, [flat, flat]) == "HURTS"
    assert P.verdict([up, flat], flat, [flat, flat]) == "NO HARM, NO GAIN SHOWN" and P.verdict([up, wide], flat, [flat, flat]) == "NOT SETTLED"


def test_the_report():
    pairs = [" - ".join(p) for p in R.PAIRS]
    cells = {p: [-1.0, 0.1] if p == P.base.POWER else [0.01, 0.02] for p in pairs}
    half, arms = {"mulligans": [0.02, -14.0], "costs": {"seen": -6.0}}, [a.name for a in A.EXPERIMENT.arms]
    r = {"smoke": False, "read": 800, "decks": 5, "readings": {g: cells for g in P.base.ALL}, "without players": {g: cells for g in P.base.GRADERS},
         "judges": {p: {"C": [0.0, 0.1]} for p in cells}, "differ": dict.fromkeys(cells, 0.5), "deals": {g: [1.0, -1.0] * 4 for g in P.base.ALL},
         "luck slope": [0.3, 0.31], "facts": {a: dict.fromkeys(P.base.FACTS, 1.0) for a in arms}, "kinds": {a: {"blue": 1.0} for a in arms},
         "prices": {"1": half, "2": half}, "off": {a: {"decks": 1000, "splash": 20, "more": 10} for a in (*arms, "players")},
         "lanes": {"tried": {"bins": [[1.0, 2.0, 10]] * 5}}}
    sets = ["KTK", "SNC", "TDM", "BLB", "FDN"]
    lines, out = P.report({s: r for s in sets}, sets, 800)
    assert out["verdict"] == {"builds": "NO HARM", "modeled": "NO HARM, NO GAIN SHOWN", "cheap": "NO HARM, NO GAIN SHOWN"}
    assert "| players | the other 2 sets | 97.0% | 2.0% | 1.0% |" in lines
    lines, out = P.report({s: {**r, "read": 10} for s in sets}, sets, 800)
    assert not out["r0"] and "NO HARM" not in "\n".join(lines)

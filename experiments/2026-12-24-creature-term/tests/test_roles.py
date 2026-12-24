import json

import pytest

import heads
import results_run
import results_verdict as V
import role_report

rep = role_report.rep


def scorer(head):
    """deck_features' new lines, run on their own: the head's count for some spells."""
    text = heads.edit({heads.ENGINE: "", heads.SCORER: heads.WEIGHT_AT + heads.FEATURE_AT}, head)[heads.SCORER]
    body = text.split(heads.WEIGHT_AT)[1].split("\n", 1)[1].split(heads.FEATURE_AT)[0]
    lines = "\n".join(x[4:] for x in body.splitlines())
    constants = type("K", (), {"CARD_TYPE_CREATURE": "Creature"})

    def count(spells):
        space = {"spells": spells, "features": {}, "constants": constants}
        exec(lines, space)
        return space["features"]
    return count


def test_the_terms_count_copies_and_removal_creatures_twice():
    spells = [{"types": ["Creature"], "count": 3}, {"types": ["Creature"], "tags": ["removal"]},
              {"types": ["Instant"], "tags": ["removal"], "count": 2}, {"types": ["Sorcery"], "tags": ["evasion"]}]
    assert scorer("roles")(spells) == {"creatures_and_removal": 3 + 2 + 2 - 20}
    assert scorer("creatures")(spells) == {"creatures": 4 - 14}


def test_simulated_drafts_only_guard():
    r = lambda d: {"deck score": (-1.0, 0.1), "C": (0.5, 0.1), "C+": (0.5, 0.1), "D": d}
    assert role_report.verdict(r((0.0, 0.02)), {}, (0.01, 0.01))[1]
    assert not role_report.verdict(r((-0.09, 0.02)), {}, (0.0, 0.01))[1]
    assert not role_report.verdict(r((0.0, 0.02)), {}, (0.02, 0.01))[1]
    assert rep.HEADS == results_run.HEADS


def test_decks_reads_every_part_and_no_repeat(tmp_path):
    d = lambda i: {"drafts": [{"id": i, "sim": {"cards": ["2 Plains"], "pool_size": 42, "full": {"entry": {"rating": 1}}}},
                              {"id": i + "x", "sim": None}]}
    for name, i in (("X-roles-0", "a"), ("X-roles-19", "b"), ("X-check-roles-0", "c"), ("X-base-0", "d")):
        (tmp_path / f"{name}.json").write_text(json.dumps(d(i)))
    assert results_run.decks(str(tmp_path), "X", "roles") == {"a": ({"Plains": 2}, 42), "b": ({"Plains": 2}, 42)}


def two(facts, judges):
    return {"facts": facts, "judges": judges}


@pytest.mark.parametrize("full,bare,want", [
    (two((0.3, 0.05), (0.2, 0.05)), two((0.2, 0.05), (0.1, 0.05)), "supported"),
    (two((0.3, 0.05), (0.2, 0.05)), two((0.2, 0.05), (-0.1, 0.05)), "supported, weakly"),
    (two((0.3, 0.05), (0.2, 0.05)), two((0.3, 0.05), (0.5, 0.05)), "supported, weakly"),
    (two((0.3, 0.05), (0.09, 0.01)), two((0.3, 0.05), (0.09, 0.01)), "not settled"),
    (two((0.3, 0.15), (0.2, 0.05)), two((0.3, 0.15), (0.2, 0.05)), "not settled"),
    (two((0.02, 0.02), (-0.2, 0.05)), two((0.02, 0.02), (-0.2, 0.05)), "not worth it"),
])
def test_one_heads_verdict(full, bare, want):
    assert V.judge(full, bare) == want


def test_what_is_ported():
    f = lambda a, b, ga=True, gb=True: V.decide({"roles": a, "creatures": b}, {"roles": ga, "creatures": gb})
    assert f("supported", "supported") == "port roles"
    assert f("supported", "supported", ga=False) == f("supported, weakly", "supported") == "port creatures"
    assert f("supported, weakly", "not settled") == "no port"
    assert f("not worth it", "not worth it").startswith("no port, and no more")


def one(s, roles=0.3, decks=30000, bad=-1.5, c=0.4):
    r = {"roles": [roles, 0.02], "creatures": [0.02, 0.02], "gihwr-only": [bad, 0.1]}
    both = {"facts": r, "judges": r}
    return {"set": s, "decks": decks, "games": 5 * decks, "smoke": False, "says": {h: {"C": c, "D": 0.2} for h in r},
            "readings": both, "without players": both, "deals": {v: [1.0, -1.0] * 10 for v in both}}


SIM = {"failures": [], "power": {"judges": True, "rank regret": True},
       "heads": {h: {"readings": {"C": [0.4, 0.01]}, "passes": True} for h in V.HEADS}}


def test_report_checks_and_counts_the_spread_between_sets():
    every = {s: one(s, x) for s, x in zip("ABCDE", (0.28, 0.30, 0.32, 0.29, 0.31))}
    lines, out = V.report(every, list("ABCDE"), SIM)
    assert out["verdict"] == "port roles" and out["verdicts"]["creatures"] == "not worth it"
    # The same mean from sets that disagree isn't settled.
    apart = {s: one(s, x) for s, x in zip("ABCDE", (1.5, -0.6, 0.9, -0.5, 0.2))}
    assert V.report(apart, list("ABCDE"), SIM)[1]["verdicts"]["roles"] == "not settled"
    assert "A" not in V.report({**every, "A": one("A", decks=10)}, list("ABCDE"), SIM)[1]["sets"]
    for sets, sim in (("ABCDEF", SIM), ("ABCDE", dict(SIM, failures=["x"])), ("ABCDE", dict(SIM, power={"judges": False}))):
        assert V.report(every, list(sets), sim)[1] == {"r0": False}
    assert V.report({s: one(s, c=0.9) for s in "ABCDE"}, list("ABCDE"), SIM)[1] == {"r0": False}
    assert V.report({s: one(s, bad=0.0) for s in "ABCDE"}, list("ABCDE"), SIM)[1] == {"r0": False}


def test_the_judges_read_the_deck_score_without_the_heads_term(monkeypatch):
    class App:
        def deck(self, cards):
            return cards

        def rule_counts(self, deck, main, splash):
            return {"creatures": 10, "removal": 6}

    seen = []
    monkeypatch.setattr(role_report.Grader.__mro__[1], "facts",
                        lambda self, code, r: seen.append(r["sim"] and r["sim"]["full"]["entry"]["rating"]))
    g = role_report.Grader("", None)
    monkeypatch.setattr(g, "app", lambda code, half: App())
    for label in ("base", "roles", "check-roles", "creatures", "gihwr-only"):
        r = {"label": label, "sim": {"cards": ["2 Plains"], "full": {"entry": {"rating": 80.0}}}}
        g.facts("X", r)
        assert r["sim"]["full"]["entry"]["rating"] == 80.0  # the record itself is left alone
    assert seen == pytest.approx([80.0, 80 + 0.26 * 4, 80 + 0.26 * 4, 80 + 0.15 * 4, 80.0])
    g.facts("X", {"label": "roles", "sim": None})  # never simulated: passed on as it is
    assert seen[-1] is None

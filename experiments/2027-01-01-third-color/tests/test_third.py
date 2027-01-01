import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import third_read as R  # noqa: E402
import third_report as P  # noqa: E402
import third_rule as T  # noqa: E402


def row(unit="d:player", arm="family-1", family="WUG", gain=10.0, strength=1.0, fixers=3, third=5, luck=1.0, names=1.0, stranded=-1.0, off=0):
    return {"unit": unit, "sample": "player", "arm": arm, "family": family, "pair": "WU", "gain": gain, "strength": strength, "fixers": fixers,
            "third": third, "shipped off": off, "luck": luck, "names": names, "facts": 0.0, "stranded": stranded}


def made(n, seed=0):
    """Rows whose points follow a known price."""
    rng, out = np.random.default_rng(seed), []
    for i in range(n):
        r = row(f"d{i}:player", gain=rng.uniform(0, 25), strength=rng.uniform(-5, 2), fixers=int(rng.integers(0, 9)), third=int(rng.integers(4, 9)))
        y = 0.3 * r["gain"] + 0.5 * r["strength"] - (4 if r["fixers"] < 3 else 3 if r["fixers"] < 5 else 2) - 0.25 * (r["third"] - 4)
        r["names"], r["stranded"], r["luck"] = y + rng.normal(0, 1), -2.0, y - 0.6 + rng.normal(0, 1)   # luck at 0.7 is y again
        out.append(r)
    return out


def test_the_price_put_in_is_found_for_both_graders():
    got = T.fit({"a": made(6000), "b": made(6000, 1)})
    for g in T.GRADERS:
        assert got[g] == pytest.approx([0.3, 0.5, -4, -3, -2, -0.25], abs=0.12), g


def test_the_rule_takes_the_best_family_and_only_if_both_fits_like_it():
    rule = {"luck at 0.7": [0.3, 0.5, -4, -3, -2, -0.25], "names": [0.3, 0.5, -5, -4, -3, -0.25]}
    rows = [row("x", "family-1", gain=10), row("x", "family-2", gain=20), row("y", gain=12, strength=0.0), row("z", gain=20, strength=None),
            row("w", gain=20, off=5)]
    assert T.says(rule, rows[0]) == pytest.approx(3 + 0.5 - 4 - 0.25) and T.says(rule, rows[3]) is None
    assert T.choose(rule, rows) == {"x": "family-2"}   # y: luck says yes, names no


def test_a_rule_for_a_set_has_not_seen_it(tmp_path, monkeypatch):
    for i, s in enumerate(("SNC", "KTK", "TDM")):
        (tmp_path / f"{s}-player.json").write_text(json.dumps({"set": s, "rows": made(300, i)}))
        (tmp_path / f"{s}-app.json").write_text(json.dumps({"set": s, "rows": [{**r, "sample": "app", "names": 99.0} for r in made(5, i)]}))
    monkeypatch.setattr(sys, "argv", ["x", str(tmp_path), "--design", "SNC", "--json", str(tmp_path / "rules.out")])
    T.main()
    rules = json.loads((tmp_path / "rules.out").read_text())["rules"]
    assert rules["KTK"]["design"] == rules["TDM"]["design"] == T.fit({"SNC": made(300, 0)})
    assert rules["KTK"]["others"] == pytest.approx(T.fit({"SNC": made(300, 0), "TDM": made(300, 2)}))


def test_every_reader_gets_the_pairs_and_every_arm_is_used():
    for pairs in (R.SECOND, R.FIRST):
        R.use(pairs)
        assert all(m.PAIRS is pairs for m in (R.splash_read, R.three_read, R.one_read, R.lean_read, R.set_read))
    assert {x for p in R.FIRST for x in p} == {a.name for a in A.EXPERIMENT.arms}


def result(s, good=0.3):
    half = {"mulligans": [0.02, -13.0], "costs": {"seen": -6.0}}
    read = {"weaker - two": [-5.0, 0.2], **{p: [good, 0.05] for p in ("design - shipped", "others - shipped", "design - others")}}
    return {"set": s, "smoke": False, "sampled": 1500, "read": 1500, "readings": {g: dict(read) for g in P.ALL}, "deals": {g: [1.0, -1.0] * 5 for g in P.ALL},
            "prices": {"1": half, "2": half}, "changed": {p: {"pools": 100, "luck": 30.0, "names": 30.0, "facts": 30.0} for p in read}}


def test_the_verdicts():
    good, flat, bad = [0.3, 0.05], [0.0, 0.05], [-0.3, 0.05]
    of = lambda luck, names, facts=(flat, flat): {"luck": luck, "names": names, "facts": facts}  # noqa: E731
    assert P.confirms(of((good, good), (good, good))) == "CONFIRMED"
    assert P.confirms(of((good, good), ([0.9, 0.05], [-0.01, 0.05]))) == "NOT CONFIRMED"   # one set is down
    assert P.confirms(of((good, good), (good, good), (bad, bad))) == "NOT CONFIRMED"
    assert P.confirms(of((good, good), (bad, bad))) == "HURTS"
    assert P.harmless([[0.0, 0.04]]) and not P.harmless([[0.0, 0.06]])


def test_the_report_says_it_all_or_nothing():
    sets = ["SNC", "KTK", "TDM", "FRA", "BLB"]
    first = {(s, w): {"smoke": False, "rows": made(200), "already": [{"luck": 1.0, "names": -1.0, "facts": 0.0}] * 30} for s in sets for w in P.WHO}
    read = {(s, w): result(s) for s in sets for w in P.WHO}
    rules = {s: {"design": T.fit({"a": made(300)}), "others": T.fit({"a": made(300)})} for s in sets}
    lines, out = P.report(first, read, rules, sets)
    assert out["verdict"] == {"design, in KTK and TDM": "CONFIRMED", "design, no harm in the other 2 sets": "YES",
                              "others, in KTK and TDM": "CONFIRMED", "others, no harm in the other 2 sets": "YES"}
    assert any(x.startswith("| WUG | 200 |") for x in lines) and "| KTK | 30 | 2.0% | +1.00 | -1.00 | +0.00 |" in lines
    read["KTK", "player"]["read"] = 300
    assert P.report(first, read, rules, sets)[1] == {"r0": False}


def test_arms_alone_can_load_what_the_deck_builder_needs():
    """Each reader puts folders on the path; the builds run without them."""
    import subprocess

    code = "import sys; sys.path[:0] = [%r, %r]; import arms; from value import makes" % (os.path.join(HERE, "..", "..", ".."), os.path.dirname(HERE))
    assert subprocess.run([sys.executable, "-c", code], check=False).returncode == 0


def test_a_hybrid_card_adds_one_color_not_two():
    cost = {"w": "{W}", "u": "{1}{U}", "wu": "{W}{U}", "g": "{2}{G}", "rg": "{R/G}", "r": "{R}", "ug": "{U/G}"}
    cards = {n: {"name": n, "mana_cost": c, "types": ["Creature"], "oracle_text": ""} for n, c in cost.items()}
    app = type("X", (), {"cards": staticmethod(lambda names: [cards[n] for n in names if n in cards])})
    of = lambda **deck: R.look(app, {**deck, "Plains": 9})[:3]  # noqa: E731
    assert of(w=9, u=8, g=3, rg=2, ug=1) == ("WU", "WUG", 5)
    assert of(w=9, u=8, rg=4)[1:] in (("WUR", 4), ("WUG", 4)) and of(w=9, u=8, g=3, r=2) == ("WU", "WURG", 5)
    assert of(w=9, u=8, wu=3, ug=3) == ("WU", "WU", 0)

import copy
import json
import random

import pytest

import guard_report as G


def run(ids, noise=1.0, seed=0):
    """Drafts whose drafters win more when they take the advisor's cards; noise
    blurs the ranks a head gives."""
    r, out = random.Random(seed), []
    for i in ids:
        r.seed(f"{i}")
        good = r.gauss(0, 1)
        wins = max(0, min(7, round(3 - good + r.gauss(0, 1))))
        r.seed(f"{i} {seed}")
        out.append({"id": f"d{i}", "skill": 0.55, "games": 100, "wins": wins, "losses": 0 if wins == 7 else 3,
                    "picks": [[1, k, max(0, 5 + good * 2 + r.gauss(0, noise)), 0.1, 0, "X"] for k in range(1, 4)]})
    return out


def write(folder, code, label, drafts):
    folder.mkdir(exist_ok=True)
    (folder / f"{code}-{label}-0.json").write_text(json.dumps({"label": label, "drafts": drafts}))


@pytest.fixture
def files(tmp_path):
    own, lane, more = tmp_path / "own", tmp_path / "lane", tmp_path / "more"
    for h, noise in ((G.BASE, 0.1), ("roles", 0.1), ("creatures", 0.1), (G.POWER, 9)):
        write(own, "AAA", h, run(range(60), noise))
        write(lane if h in (G.BASE, G.POWER) else more, "AAA", h, run(range(100, 160), noise))
    write(more, "AAA", "check-base", run(range(100, 104), 0.1))
    alone = G.load(own, "AAA", (G.BASE,) + G.HEADS)
    sim = {"failures": [], "power": {"judges": True, "rank regret": False}, "verdict": "void",
           "heads": {h: {"rank regret": G.regret({"AAA": alone}, h), "passes": True,
                         "rules": {"2. rank regret": True, "4. C+ and D guard": h != "creatures"}} for h in G.HEADS}}
    (tmp_path / "sim.json").write_text(json.dumps(sim, default=float))
    return tmp_path


def go(p):
    G.main(["--sim", str(p / "sim.json"), "--creature", str(p / "own"), "--lane", str(p / "lane"), "--more", str(p / "more"),
            "--sets", "AAA", "--drafts", "60", "--repeats", "4", "--json", str(p / "out.json")])
    return json.loads((p / "out.json").read_text())


def test_pooling_gives_power_and_keeps_the_failed_d_guard(files):
    out = go(files)
    assert out["power"] == {"judges": True, "rank regret": True}
    assert out["heads"]["roles"]["passes"] and not out["heads"]["creatures"]["passes"]


def test_a_harmful_head_fails_the_pooled_guard():
    sim = {"heads": {h: {"rules": {}, "passes": True} for h in G.HEADS}, "power": {}}
    out = G.pooled_report(sim, {"roles": (0.03, 0.01), "creatures": (0.01, 0.01), G.POWER: (0.015, 0.01)})
    assert not out["heads"]["roles"]["passes"] and out["heads"]["creatures"]["passes"]
    assert not out["power"]["rank regret"]


@pytest.mark.parametrize("breakage", ["in both runs", "repeat", "missing", "own figures"])
def test_a_broken_input_shows_no_reading(files, breakage, capsys):
    if breakage == "in both runs":
        for f, h in (("lane", G.BASE), ("lane", G.POWER), ("more", "roles"), ("more", "creatures")):
            write(files / f, "AAA", h, run(range(59, 119)))
    elif breakage == "repeat":
        write(files / "more", "AAA", "check-base", run(range(100, 104), 0.2, seed=1))
    elif breakage == "missing":
        write(files / "more", "AAA", "roles", run(range(100, 159)))
    else:
        sim = json.loads((files / "sim.json").read_text())
        bad = copy.deepcopy(sim)
        bad["heads"]["roles"]["rank regret"][1] = 0.5
        (files / "sim.json").write_text(json.dumps(bad))
    with pytest.raises(SystemExit):
        go(files)
    text = capsys.readouterr().out
    assert "FAILED" in text and "| roles |" not in text

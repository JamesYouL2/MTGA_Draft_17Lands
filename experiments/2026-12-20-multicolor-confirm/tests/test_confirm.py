import gzip
import json
from types import SimpleNamespace as NS

import pytest

import confirm as K

GOOD_G = {"C": (0.35, 0.01, 9), "C+": (0.45, 0.01, 9), "D": (0.25, 0.01, 9)}
GOOD_C = {"cast_t3": (-0.1, 0.06, 9), "color_screw_t3": (1.77, 0.058, 9)}


def test_rule_passes_the_first_readings_at_the_new_size():
    assert all(K.rule(GOOD_G, GOOD_C).values())


@pytest.mark.parametrize("g, c, part", [
    ({"C": (0.24, 0.001, 9)}, {}, "C and C+"), ({"C+": (0.3, 0.2, 9)}, {}, "C and C+"),
    ({"D": (0.09, 0.001, 9)}, {}, "D"), ({"D": (0.2, 0.1, 9)}, {}, "D"),
    ({}, {"cast_t3": (-1.95, 0.06, 9)}, "castability"),
    ({}, {"color_screw_t3": (1.77, 0.12, 9)}, "color screw"), ({}, {"color_screw_t3": (1.95, 0.058, 9)}, "color screw")])
def test_each_part_fails_alone(g, c, part):
    r = K.rule({**GOOD_G, **g}, {**GOOD_C, **c})
    assert [k for k, v in r.items() if not v] == [part]


def shard(tmp_path, s, i, n, **over):
    checks = {"ids": [f"{s}{i}-{j}" for j in range(n)], "sampled": {"main": n}, "left_out": 0, "k0": [], "first not top": 0}
    checks.update(over)
    sim = [0.0] * len(K.R.STATS)
    pick = {"win": [0.5, 0.6, 0.3, -0.4], "switch": "splash added", "lands": 0, "facts": [0.0] * len(K.R.FACTS), "sim": sim}
    pools = [{"n": 42, "pick": {k: pick for k in K.SELECTORS} if j % 4 else {}} for j in range(n)]
    p = tmp_path / f"{s}-{i}.json"
    p.write_text(json.dumps({"set": s, "shard": i, "in_training": False, "pools": pools, "checks": checks}))
    return str(p)


@pytest.fixture
def small(monkeypatch):
    monkeypatch.setattr(K, "POOLS", {"TDM": (40, 1), "SNC": (80, 2)})


def test_report_reads_complete_shards(tmp_path, small, capsys):
    for s, i in (("TDM", 0), ("SNC", 0), ("SNC", 1)):
        shard(tmp_path, s, i, 40)
    K.report(NS(results=str(tmp_path), json=str(tmp_path / "rep.out")))
    rep = json.loads((tmp_path / "rep.out").read_text())
    assert rep["confirmed"] and rep["sets"]["SNC"]["gaps"]["C"][0] == pytest.approx(0.375)
    assert "confirmed" in capsys.readouterr().out


@pytest.mark.parametrize("over", [{"first not top": 1}, {"k0": ["x"]}, {"ids": ["a"] * 40}, {"sampled": {"main": 39}}])
def test_report_shows_nothing_if_a_check_fails(tmp_path, small, capsys, over):
    shard(tmp_path, "TDM", 0, 40)
    shard(tmp_path, "SNC", 0, 40)
    shard(tmp_path, "SNC", 1, 40, **over)
    with pytest.raises(SystemExit):
        K.report(NS(results=str(tmp_path), json=str(tmp_path / "rep.out")))
    assert "Rule" not in capsys.readouterr().out


def test_a_missing_shard_fails(tmp_path, small):
    _, fails = K.merge([shard(tmp_path, "TDM", 0, 40), shard(tmp_path, "SNC", 1, 40)])
    assert any("shards [1]" in f for f in fails)


def pools_file(path, drafts):
    with gzip.open(path, "wt") as f:
        json.dump({"set": "SNC", "counts": {}, "pools": [{"draft": d, "kind": "main", "in_training": False} for d in drafts]}, f)
    return str(path)


def test_split_deals_every_pool_once_and_refuses_a_used_draft(tmp_path):
    new, old = pools_file(tmp_path / "n.gz", "abcdef"), pools_file(tmp_path / "o.gz", "xyz")
    K.split(NS(pools=new, used=[old], n=6, shards=4, out=str(tmp_path / "s")))
    dealt = [p["draft"] for i in range(4) for p in K.read(tmp_path / "s" / f"pools-SNC-{i}.json.gz")["pools"]]
    assert sorted(dealt) == list("abcdef")
    with pytest.raises(AssertionError):
        K.split(NS(pools=new, used=[pools_file(tmp_path / "u.gz", "xa")], n=6, shards=4, out=str(tmp_path / "s")))


def record(win=0.5, rating=80.0):
    return {"id": "p", "kind": "main", "generated": [0], "roles": dict.fromkeys(("top", "first", "bestC", "bestC+", "bestC+/shown"), 0),
            "decks": [{"cards": {"A": 1}, "rating": rating, "win": {"rule": {"C": win}}}]}


def test_same_sees_a_changed_grade_unless_only_builds_count(tmp_path):
    for name, r in (("old", record()), ("new", record(win=0.6)), ("moved", record(rating=81.0))):
        with gzip.open(tmp_path / name, "wt") as f:
            json.dump({"records": [r]}, f)
    args = lambda new, b: NS(old=str(tmp_path / "old"), new=str(tmp_path / new), n=1, builds_only=b)
    K.same(args("old", False))
    K.same(args("new", True))
    for new, b in (("new", False), ("moved", True)):
        with pytest.raises(SystemExit):
            K.same(args(new, b))

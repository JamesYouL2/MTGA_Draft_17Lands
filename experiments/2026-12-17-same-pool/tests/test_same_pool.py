"""Pool sampling, building and grading one pool, and the report's statistics and rules."""

import gzip
import json
import math
import os
from collections import Counter

import numpy as np
import pytest

import pools
import same_pool
import same_pool_report as rep

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATASET = os.path.join(ROOT, "tests", "data", "MKM_PremierDraft_Data_2024_5_3.json")
FROZEN = os.path.join(ROOT, "experiments", "2026-12-17-measurement", "frozen")

HEADER = ("expansion,event_type,draft_id,draft_time,game_time,build_index,match_number,game_number,"
          "rank,opp_rank,main_colors,splash_colors,on_play,won,user_game_win_rate_bucket,"
          "user_n_games_bucket,deck_A,deck_B,deck_Plains,sideboard_A,sideboard_C,sideboard_Island")


def dump(tmp_path, rows):
    path = tmp_path / "games.csv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write("\n".join([HEADER] + rows) + "\n")
    return str(path)


def row(draft, build, deck_a="1.0", sb_c="1"):
    return f"MKM,PremierDraft,{draft},2024-01-01,2024-01-01,{build},1,1,gold,,WU,,True,True,0.56,50," \
           f"{deck_a},2,17.0,0,{sb_c},3"


# ---------------------------------------------------------------- pools.py

def test_pool_is_deck_plus_sideboard_without_basics_from_the_lowest_build(tmp_path):
    path = dump(tmp_path, [row("d1", 1, deck_a="3"), row("d1", 0), row("d1", 0), row("d2", 0)])
    kept, drafts = pools.sample(path, set(), 10, 10, "pool1")
    d1 = kept["out"]["d1"]
    assert d1["build"] == 0  # the lowest build_index, though build 1 came first
    assert d1["deck"] == {"A": 1, "B": 2, "Plains": 17}  # "1.0" is one copy; basics stay in the deck
    assert d1["pool"] == {"A": 1, "B": 2, "C": 1}  # sideboard added, basics (Island) left out
    assert drafts == {"out": 2, "in": 0}


def test_phase1_sample_matches_sample_games(tmp_path):
    import sample_games

    rows = [row(f"d{i}", b) for i in range(30) for b in (0, 1)]
    path = dump(tmp_path, rows)
    drafts, decks = pools.phase1_drafts(path, 7, "meas1")
    assert decks == 60
    with gzip.open(path, "rt", encoding="utf-8") as f:
        sampled = sample_games.read_decks(f, 7, salt="meas1")
    assert drafts == {d["id"].rsplit(":", 1)[0] for d in sampled}


def test_main_pools_avoid_the_phase1_sample_and_fall_back_when_none_are_left(tmp_path):
    rows = [row(f"d{i}", 0) for i in range(20)]
    path = dump(tmp_path, rows)
    out = tmp_path / "pools.json.gz"
    pools.main(["--games", path, "--set", "MKM", "--n", "5", "--n-in", "3", "--meas-n", "8",
                "--min-out", "1", "--out", str(out)])
    with gzip.open(out, "rt") as f:
        d = json.load(f)
    sample1, _ = pools.phase1_drafts(path, 8, "meas1")
    main = [p for p in d["pools"] if p["kind"] == "main"]
    k4 = [p for p in d["pools"] if p["kind"] == "k4"]
    assert len(main) == 5 and not any(p["draft"] in sample1 for p in main)
    assert len(k4) == 3 and all(p["draft"] in sample1 for p in k4) and all(p["in_training"] for p in k4)
    assert all(p["half"] == pools.half(p["draft"]) for p in d["pools"])
    # Every draft in the sample (KTK, TMT): the main pools come from it, flagged.
    pools.main(["--games", path, "--set", "MKM", "--n", "5", "--n-in", "3", "--meas-n", "100",
                "--out", str(out)])
    with gzip.open(out, "rt") as f:
        d = json.load(f)
    assert d["counts"]["main pools in training"] is True
    assert [p["kind"] for p in d["pools"]] == ["main"] * 5 and all(p["in_training"] for p in d["pools"])


def test_excluded_drafts_are_never_sampled(tmp_path):
    path = dump(tmp_path, [row(f"d{i}", 0) for i in range(10)])
    other = tmp_path / "other.json.gz"
    with gzip.open(other, "wt") as f:
        json.dump({"pools": [{"draft": "d3"}, {"draft": "d7"}]}, f)
    exclude = pools.excluded_drafts([str(other)])
    kept, drafts = pools.sample(path, set(), 20, 20, "pool2", exclude)
    assert set(kept["out"]) == {f"d{i}" for i in range(10)} - {"d3", "d7"}
    assert drafts["out"] == 8


def test_key_fields_reads_quoted_lines():
    cols = pools.key_columns(HEADER.split(","))
    assert cols == (2, 5)
    assert pools.key_fields('MKM,"Premier, Draft",d9,t,t,2,1', cols) == ("d9", "2")
    assert pools.key_fields("MKM,PremierDraft,d9,t,t,2,1,1", cols) == ("d9", "2")


def test_older_dumps_without_game_time_are_read(tmp_path):
    old = HEADER.replace("game_time,", "")
    path = tmp_path / "old.csv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write("\n".join([old] + [r.replace("2024-01-01,2024-01-01,", "2024-01-01,", 1)
                                   for r in (row("d1", 1, deck_a="3"), row("d1", 0))]) + "\n")
    kept, drafts = pools.sample(str(path), set(), 10, 10, "pool1")
    assert kept["out"]["d1"]["build"] == 0 and kept["out"]["d1"]["pool"] == {"A": 1, "B": 2, "C": 1}
    assert pools.phase1_drafts(str(path), 5, "meas1") == ({"d1"}, 2)
    with pytest.raises(SystemExit):
        pools.key_columns(["expansion", "draft_id"])


# ---------------------------------------------------------------- same_pool.py

@pytest.fixture(scope="module")
def built():
    """One MKM pool built and graded with the test dataset as both halves."""
    pytest.importorskip("lightgbm")
    from frozen import Judge

    half = same_pool.Half(DATASET)
    builder = same_pool.Builder()
    cards = sorted((c for c in half.b.dataset.get_card_ratings().values()
                    if "Land" not in c.get("types", []) and c.get("rarity") in ("common", "uncommon")),
                   key=lambda c: c["name"])
    pool = {c["name"]: 1 for c in cards[::7][:42]}
    spells = sorted(pool)[:23]
    p = {"id": "x:0", "kind": "main", "in_training": False, "half": 1, "main_colors": "WU",
         "splash_colors": "B", "skill": "0.56", "experience": "50", "rank": "gold",
         "pool": pool, "deck": {**{n: 1 for n in spells}, "Plains": 9, "Island": 8}}
    judges = [Judge(os.path.join(FROZEN, f"{n}.json")) for n in ("C", "C+", "D")]
    rec, problem = same_pool.build_pool(p, half, builder, judges[:2])
    assert problem is None
    same_pool.grade_pool(rec, half, builder, p)
    same_pool.judge_all([rec], judges, half.f.scorer)
    return rec, half, builder, judges, p


def test_every_required_deck_is_built_from_the_pool_and_judged(built):
    rec, *_ = built
    for role in same_pool.ROLES:
        if role not in same_pool.OPTIONAL:
            assert role in rec["roles"], role
    for d in rec["decks"]:
        assert d["judged"] and d["from_pool"]
        if not d.get("human"):
            assert d["n_cards"] == 40
        assert set(d["win"]) == set(same_pool.GRADINGS)
    assert rep.k0(rep.Data({"MKM": {"records": [rec], "sampled": {"main": 1}, "left_out": [],
                                    "decks_only": False}}, None), ["MKM"]) == []


def test_first_top_and_shown_follow_suggest_deck(built):
    rec, *_ = built
    shown = rec["shown"]
    assert rec["roles"]["first"] == shown[0]
    ratings = [rec["decks"][i]["rating"] for i in shown]
    assert rec["decks"][rec["roles"]["top"]]["rating"] == max(ratings)
    assert rec["fires"] == (rec["roles"]["first"] != rec["roles"]["top"])
    assert set(shown) <= set(rec["generated"])  # Suggest Deck shows some of the builds it made


def score_spec(beta):
    """A candidate score on the deck score alone: part = beta x (score - 75)."""
    return {"format": 1, "name": "V", "kind": "linear", "columns": ["score"], "mu": [0.0], "sd": [1.0],
            "beta": [beta], "c0": 0.0, "part_mean": 0.0}


def rebuild(built, scorer=None, guard=None):
    from frozen import Judge

    rec, half, builder, judges, p = built
    builder.scorer = None if scorer is None else (Judge(scorer), scorer["part_mean"])
    try:
        out, problem = same_pool.build_pool(p, half, builder, judges[:2],
                                            None if guard is None else (Judge(guard), guard["part_mean"]))
    finally:
        builder.scorer = None
    assert problem is None
    return out


def test_a_scorer_reranks_the_same_builds(built):
    rec, half, builder = built[:3]
    gen = lambda r: sorted(json.dumps(r["decks"][i]["cards"], sort_keys=True) for i in r["generated"])
    g = same_pool.Grader(half, sum(rec["pool"].values()))

    def score(d):  # the deck score on the builder's half, the pool's own size, the builder's colors
        cards = half.f.deck(d["cards"])
        return g.facts(d["cards"], *same_pool.built_colors(builder, cards, *d["built"]))["score"]

    for beta in (same_pool.V_POINT, -same_pool.V_POINT):
        out = rebuild(built, score_spec(beta))
        assert gen(out) == gen(rec)
        for i in out["generated"]:
            d = out["decks"][i]
            want = 75 + (1 if beta > 0 else -1) * score(d)
            assert math.isclose(d["rating"], want, abs_tol=1e-3)


def test_with_the_pool_charge_the_scorer_gives_score_builds_own_ratings(built):
    rec = built[0]
    assert same_pool.CHARGE == "pool"  # the default
    out = rebuild(built, score_spec(same_pool.V_POINT))
    ratings = {json.dumps(rec["decks"][i]["cards"], sort_keys=True): rec["decks"][i]["rating"]
               for i in rec["generated"]}
    short = 0
    for i in out["generated"]:
        d = out["decks"][i]
        assert math.isclose(d["rating"], ratings[json.dumps(d["cards"], sort_keys=True)], abs_tol=1e-3)
        short += sum(k for n, k in d["cards"].items() if n not in same_pool.BASICS) < 22
    assert short  # the test pool (38 cards) has builds the full-pool charge would charge


def test_guard_decks_are_40_cards_rated_and_graded(built):
    rec, half, builder, judges, p = built
    out = rebuild(built, guard=score_spec(same_pool.V_POINT))
    assert out["guard"] and set(out["guard"]) == set(out["guard_v"])
    for change, i in out["guard"].items():
        d = out["decks"][i]
        assert d["guard"] == change and sum(d["cards"].values()) == 40
    n_lands = lambda d: sum(k for n, k in d["cards"].items() if n in same_pool.BASICS)
    first = out["decks"][out["roles"]["first"]]
    if "19 lands" in out["guard"]:
        assert n_lands(out["decks"][out["guard"]["19 lands"]]) == n_lands(first) + 2
        assert out["guard_v"]["19 lands"] < 0
    same_pool.grade_pool(out, half, builder, p)
    same_pool.judge_all([out], judges, half.f.scorer)
    assert all(out["decks"][i]["judged"] for i in out["guard"].values())


def test_best_by_c_is_the_argmax_on_the_builders_half(built):
    rec, half, builder, judges, _ = built
    g = same_pool.Grader(half)
    best = {}
    for i in rec["generated"]:
        d = rec["decks"][i]
        cards = half.f.deck(d["cards"])
        f = g.facts(d["cards"], *same_pool.rule_colors(builder, cards))
        best[i] = float(judges[0].part([f])[0])
    assert rec["roles"]["bestC"] == max(best, key=best.get)


def test_rule_colors_put_the_top_two_main(built):
    rec, *_ = built
    for d in rec["decks"]:
        colors, splash = d["rule_colors"]
        assert splash == colors[2:]
    human = rec["decks"][rec["roles"]["human"]]
    assert human["registered_colors"] == [["W", "U", "B"], ["B"]]


def test_power_up_swaps_at_most_one_card_from_the_sideboard(built):
    rec, *_ = built
    for base, up in (("first", "first+P"), ("human", "human+P")):
        a, b = rec["decks"][rec["roles"][base]]["cards"], rec["decks"][rec["roles"][up]]["cards"]
        moved = sum((Counter(b) - Counter(a)).values())
        assert moved == (1 if rec["swapped"][up] else 0)
        assert sum(a.values()) == sum(b.values())


def test_grading_uses_the_deck_score_rebuilt_from_cards(built):
    rec, half, builder, _, _ = built
    from simulate import win_rate

    d = rec["decks"][rec["roles"]["first"]]
    g = same_pool.Grader(half, sum(rec["pool"].values()))
    s = g.score(half.f.deck(d["cards"]), *d["rule_colors"])
    assert math.isclose(d["facts"]["score"], s - 75.0)
    assert math.isclose(d["win"]["rule"]["deck score"], win_rate(s, half.f.scorer), abs_tol=1e-4)


# ---------------------------------------------------------------- the report

def fake_record(i, wins, fires=False, extra=None):
    """A record whose decks have the given win (every judge, every grading)."""
    decks = []
    roles = {}
    for k, (role, w) in enumerate(wins.items()):
        roles[role] = k
        decks.append({"roles": [role], "cards": {"A": 23, "Plains": 17}, "lands": {"Plains": 17},
                      "n_cards": 40, "judged": True, "from_pool": True, "human": role.startswith("human"),
                      "facts": {"lands": 17}, "rule_colors": [["W", "U"], []],
                      "win": {g: {j: w for j in same_pool.JUDGE_NAMES} for g in same_pool.GRADINGS},
                      **(extra or {})})
    return {"id": f"d{i}:0", "kind": "main", "in_training": False, "roles": roles, "decks": decks,
            "generated": [roles["first"]], "fires": fires, "pool": {"A": 23}}


def test_combine_is_equal_weight_over_sets():
    m, se, n = rep.combine({"X": np.array([1.0, 3.0]), "Y": np.array([10.0, 10.0, 10.0, 10.0])})
    assert m == 6.0 and n == 6
    assert math.isclose(se, math.sqrt(1.0 + 0.0) / 2)


def test_counts_needs_size_and_ses_on_c_and_cplus_and_the_sign_on_the_others():
    good = {"rule": {"C": (0.3, 0.05, 1), "C+": (0.3, 0.05, 1), "D": (0.2, 0.05, 1),
                     "deck score": (0.1, 0.04, 1)}}
    assert rep.counts(good)
    small = {"rule": dict(good["rule"], **{"C+": (0.2, 0.01, 1)})}
    assert not rep.counts(small)  # under 0.25 points
    noisy = {"rule": dict(good["rule"], **{"C": (0.3, 0.2, 1)})}
    assert not rep.counts(noisy)  # under 3 SEs
    other = {"rule": dict(good["rule"], D=(-0.2, 0.05, 1))}
    assert not rep.counts(other)  # D the other way
    loss = {"rule": {j: (-v[0], v[1], 1) for j, v in good["rule"].items()}}
    assert rep.counts(loss, -1) and not rep.counts(loss)


def test_consistent_flags_a_sign_change_across_colorings():
    row = {g: {"C": (0.3, 0.1, 1), "C+": (0.3, 0.1, 1)} for g in list(same_pool.GRADINGS) + ["typical"]}
    assert rep.consistent(row)
    row["registered"]["C+"] = (-0.1, 0.1, 1)
    assert not rep.consistent(row)


def test_k0_catches_short_decks_foreign_cards_missing_decks_and_exclusions():
    roles = {r: 0.5 for r in same_pool.ROLES if r not in same_pool.OPTIONAL}
    good = fake_record(0, roles)
    short = fake_record(1, roles)
    short["decks"][short["roles"]["first"]]["n_cards"] = 39
    foreign = fake_record(2, roles)
    foreign["decks"][foreign["roles"]["top"]]["from_pool"] = False
    lacking = fake_record(3, {k: v for k, v in roles.items() if k != "bestC+"})
    sets = {"MKM": {"records": [good, short, foreign, lacking], "sampled": {"main": 100},
                    "left_out": [["main", "fewer than 15 spells", 6]], "decks_only": False}}
    fails = rep.k0(rep.Data(sets, None), ["MKM", "OTJ"])
    text = "\n".join(fails)
    assert "sets missing: ['OTJ']" in text and "6.0% > 5%" in text
    assert "builder deck of 39 cards" in text and "not in the pool" in text and "no ['bestC+']" in text


def test_readings_pair_by_pool():
    roles = {r: 0.0 for r in same_pool.ROLES if r not in same_pool.OPTIONAL}
    recs = [fake_record(i, dict(roles, first=50.0 + i, human=49.0)) for i in range(4)]
    data = rep.Data({"MKM": {"records": recs}}, None)
    m, se, n = data.reading("first", "human", "C+")
    assert n == 4 and math.isclose(m, 2.5)


def test_block_split_adds_up_to_the_cplus_reading_for_small_changes():
    from frozen import Judge

    spec = json.load(open(os.path.join(FROZEN, "C+.json")))
    j = Judge(spec)
    cols = spec["columns"]
    rng = np.random.default_rng(1)
    base = {c: float(m) for c, m in zip(cols, spec["mu"])}
    recs = []
    for i in range(30):
        head = {c: v + 0.02 * s * rng.standard_normal() for (c, v), s in zip(base.items(), spec["sd"])}
        r = fake_record(i, {"first": 0.0, "human": 0.0})
        for role, f in (("first", head), ("human", base)):
            d = r["decks"][r["roles"][role]]
            d["facts"] = f
            d["win"]["rule"]["C+"] = float(j.win([f])[0])
        recs.append(r)
    data = rep.Data({"MKM": {"records": recs}}, spec)
    blocks = rep.block_split(data, "first", "human")
    total = sum(blocks[b][0] for b in rep.BLOCKS)
    assert math.isclose(total, data.reading("first", "human", "C+")[0], rel_tol=0.02, abs_tol=1e-4)


def test_keep_min_pool_drops_short_pools_from_both_runs():
    short, full = fake_record(0, {"first": 50.0}), fake_record(1, {"first": 50.0})
    short["pool"], full["pool"] = {"A": 37, "B": 1}, {"A": 41, "B": 1}
    sets, k2 = {"MKM": {"records": [short, full]}}, {"MKM": {"records": [dict(short)]}}
    rep.keep_min_pool(sets, k2, 42)
    assert [r["id"] for r in sets["MKM"]["records"]] == ["d1:0"]
    assert k2["MKM"]["records"] == []


def test_outputs_with_different_charges_are_refused(tmp_path):
    for code, charge in (("AAA", {}), ("BBB", {"charge": "pool"})):
        with gzip.open(tmp_path / f"sp-{code}.json.gz", "wt") as f:
            json.dump({"set": code, "records": [], "sampled": {"main": 0}, "left_out": [], "decks_only": False,
                       **charge}, f)
    with pytest.raises(SystemExit, match="mix"):
        rep.load(str(tmp_path))
    with pytest.raises(SystemExit, match="mix"):
        rep.load_slim(str(tmp_path), lambda r: r)


@pytest.mark.parametrize("spells, pool_n, charge, want", [
    (21, 45, "pool", True), (22, 45, "pool", False), (20, 39, "pool", False), (19, 39, "pool", True),
    (21, 39, "full", True)])
def test_charged_uses_the_scorers_own_threshold(spells, pool_n, charge, want):
    facts = {f"cmc{i}": 0 for i in range(1, 7)} | {"cmc2": spells}
    assert rep.charged({"facts": facts}, pool_n, charge) is want

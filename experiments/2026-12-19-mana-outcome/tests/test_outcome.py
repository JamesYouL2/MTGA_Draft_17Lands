import gzip
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import outcome as O  # noqa: E402

N_FACTS = len(O.SPELL_FACTS) + len(O.TERMS)


def made_up(n=20000, gain=0.0, hidden=0.0, seed=0, games=5):
    """Decks whose lands cost `gain` points of win rate for what the search adds,
    and whose players' win rates follow the shortfall by `hidden`."""
    rng = np.random.default_rng(seed)
    x = np.maximum(0, rng.normal(0.9, 1.1, n))
    skill = np.round(0.55 + 0.04 * rng.normal(size=n) - hidden * x / 100, 2)
    facts = rng.normal(size=(n, N_FACTS))
    top = rng.normal(80, 5, n)
    p = 0.55 + (skill - 0.55) + 0.02 * facts[:, 0] - gain / 100 / O.ADDS["payable"] * x
    cells = np.zeros((n, 4))
    for at in (0, 2):
        cells[:, at + 1] = games
        cells[:, at] = rng.binomial(games, np.clip(p, 0, 1))
    rows = [{"id": f"d{j // 2}:{j % 2}", "set": "AB"[j % 2], "skill": f"{skill[j]:.2f}", "experience": "10",
             "rank": "gold", "human": [top[j] - x[j], 0, 0, 50.0], "M3": [top[j], 0, 0, 50.0 + x[j]],
             "facts": facts[j].tolist(), "lands": 17, "changed": bool(x[j] > 0)} for j in range(n)]
    return rows, cells


def test_finds_a_planted_gain():
    rows, cells = made_up(gain=2.0)
    g, se = O.gain_of(rows, cells)
    assert abs(g - 2.0) < 3 * se and g > 5 * se


def test_se_is_honest_with_no_gain():
    z = [g / se for g, se in (O.gain_of(*made_up(n=3000, seed=s)) for s in range(60))]
    assert abs(np.mean(z)) < 0.45 and 0.75 < np.std(z) < 1.25


def test_player_control_takes_out_better_players():
    rows, cells = made_up(hidden=2.0, n=40000)
    g, se = O.gain_of(rows, cells)
    without, se2 = O.gain_of(rows, cells, buckets=())
    assert abs(g) < 3.5 * se
    assert without > 5 * se2
    b, bse = O.balance(rows)
    assert abs(b - 2.0 * O.ADDS["payable"]) < 4 * bse


def test_verdict():
    assert O.verdict(0.25, 0.07) == "pass"
    assert O.verdict(0.17, 0.01) == "fail: the gain is below the bar"
    assert O.verdict(0.25, 0.15) == "fail: undecided"
    assert O.verdict(0.15, 0.07) == "fail: undecided"
    assert O.verdict(0.0, 0.05) == "fail: the gain is below the bar"


def test_sample_counts_games_by_deck(tmp_path):
    head = "draft_id,build_index,on_play,won,main_colors,splash_colors,user_game_win_rate_bucket," \
           "user_n_games_bucket,rank,deck_Forest,deck_Elf,sideboard_Elf"
    row = lambda d, b, play, won, elves: f"{d},{b},{play},{won},G,,0.56,10,gold,17,{elves},1"
    path = tmp_path / "games.csv.gz"
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write("\n".join([head, row("a", 0, "True", "True", 23), row("b", 0, "True", "True", 24),
                           row("a", 0, "False", "False", 23), row("a", 0, "True", "False", 23),
                           row("a", 1, "False", "True", 23)]) + "\n")
    decks, results, dropped = O.read_sample(str(path), keep=1)
    assert results == {"a:0": [1, 2, 0, 1], "a:1": [0, 0, 1, 1]}
    assert dropped == 1
    assert decks["a:0"]["deck"] == {"Elf": 23, "Forest": 17} and decks["a:0"]["pool"] == {"Elf": 24}
    assert not any("won" in k or "wins" in k for k in decks["a:0"])
    few, _, _ = O.read_sample(str(path), keep=10**9)
    assert not few


def test_checks_fail_on_a_missing_shard_and_moved_lands():
    rows, _ = made_up(n=400)
    got = {"A": {"shards": 2, "seen": {0}, "decks": 400, "skipped": 0}}
    ref = {r["id"]: {"human": r["human"][0] + 0.01, "M3": r["M3"][0]} for r in rows}
    ch = O.checks(got, rows, ref, ["A"])
    assert not ch["every shard of every set is here"][0]
    assert not ch["lands read as in the power run"][0]
    good = {i: {"human": r["human"] - 0.01, "M3": r["M3"]} for i, r in ref.items()}
    got["A"]["seen"] = {0, 1}
    ch = O.checks(got, rows, good, ["A"])
    assert ch["every shard of every set is here"][0] and ch["lands read as in the power run"][0]

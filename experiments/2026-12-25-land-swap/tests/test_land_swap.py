import csv
import gzip
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import land_report as L  # noqa: E402
import swaps as W  # noqa: E402

LANDS = {"Plains", "Island", "Dual", "Dual B"}
BASE = {"Bear": 22, "Ogre": 1, "Plains": 9, "Island": 8}


def deck(**change):
    d = dict(BASE)
    for n, k in change.items():
        d[n.replace("_", " ")] = d.get(n.replace("_", " "), 0) + k
    return {n: k for n, k in d.items() if k}


def test_one_card_steps_are_told_apart():
    s = lambda a, b: W.step(a, b, LANDS)  # noqa: E731
    assert s(BASE, deck(Plains=-1, Elf=1)) == "cut"
    assert s(deck(Plains=-1, Elf=1), BASE) == "add"
    assert s(BASE, deck(Ogre=-1, Elf=1)) == "spell"
    assert s(BASE, deck(Plains=-2, Island=1, Elf=1)) == "cut"      # basics rebalanced too
    assert s(BASE, deck(Plains=-1, Island=1)) is None              # lands only
    assert s(BASE, deck(Plains=-2, Elf=2)) is None                 # two lands
    assert s(BASE, deck(Plains=-1, Ogre=-1, Elf=2)) is None        # a second spell changed
    assert s(BASE, deck(Plains=-2, Dual=1, Dual_B=0, Elf=1)) == "cut"
    assert s(BASE, deck(Plains=-3, Dual=1, Dual_B=1, Elf=1)) is None
    assert s(BASE, deck(Elf=1)) is None                            # 41 cards


def test_reading_a_dump(tmp_path):
    names = ["Bear", 'Elf, the "Quick"', "Plains"]
    head = ["expansion", "draft_id", "draft_time", "build_index", "match_number", "game_number", "main_colors", "on_play", "won"]
    head += [f"{p}_{n}" for n in names for p in ("deck", "sideboard")] + ["user_n_games_bucket", "user_game_win_rate_bucket"]
    rows = [["X", "d1", "t", 1, 2, 1, "WU", "True", "False", 23, 0, 1, 0, 16, 0, 100, 0.56],
            ["X", "d1", "t", 0, 1, 1, "WU", "False", "True", 23, 0, 0, 1, 17, 0, 100, 0.56],
            ["X", "d2", "t", 0, 1, 1, "WU", "True", "True", 23, 0, 0, 1, 17, 0, 50, ""]]
    with gzip.open(tmp_path / "g.csv.gz", "wt", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows([head, *rows])
    cards = {str(i): {"name": n, "cmc": 2, "types": ["Land"] if n == "Plains" else ["Creature"]} for i, n in enumerate(names)}
    (tmp_path / "d.json").write_text(json.dumps({"card_ratings": cards}))
    lands, cmc = W.lands_and_costs(str(tmp_path / "d.json"))
    (s,) = W.swaps(*W.read(str(tmp_path / "g.csv.gz")), lands, cmc, "X")
    assert (s["kind"], s["lands"], s["before"], s["after"], s["record"]) == ("cut", 17, [[1, 0]], [[0, 1]], [1, 0])
    assert (s["skill"], s["games"], s["cmc"]) == (0.56, 100.0, 2.0)


def players(effect, seed, n=30000):
    """Drafters who change something after a loss, more often than after a win, until 7
    wins or 3 losses. effect: what 16 lands adds to their win rate."""
    r, out = random.Random(seed), []
    for i in range(n):
        p, lands, wins, losses, runs = r.uniform(0.45, 0.65), r.choice([16, 17, 17]), 0, 0, [[]]
        kinds, starts = [], []
        while wins < 7 and losses < 3:
            won = r.random() < p + (effect if lands == 16 else 0)
            runs[-1].append([int(won), 0])
            wins, losses = wins + won, losses + (not won)
            if r.random() < (0.1 if won else 0.35):
                move = r.random() < 0.3
                kinds.append(("cut" if lands == 17 else "add") if move else "spell")
                starts.append((lands, [wins, losses]))
                lands = 33 - lands if move else lands
                runs.append([])
        for k, (kind, (start, record)) in enumerate(zip(kinds, starts)):
            if runs[k + 1]:
                out.append({"draft": i, "step": k, "kind": kind, "lands": start, "before": runs[k], "after": runs[k + 1],
                            "record": record, "skill": round(p, 1), "games": 100, "cmc": 2.5})
    return out


def test_swapping_after_a_loss_reads_zero_and_a_real_gain_is_found():
    for effect in (0.0, 0.05):
        rows = players(effect, seed=5)
        for fn in L.READINGS.values():
            m, s = fn(rows)
            assert s < 1.5 and abs(m - 100 * effect) < 3 * s, (fn.__name__, effect, m, s)


def test_verdicts():
    v = lambda a, b: L.verdict({"x": a, "y": b})  # noqa: E731
    assert v((1.0, 0.2), (0.8, 0.2)) == "16 is better"
    assert v((1.0, 0.2), (0.2, 0.2)).startswith("not settled")
    assert v((-0.2, 0.2), (0.0, 0.1)).startswith("17 stays")
    assert v((-1.0, 0.2), (-0.8, 0.2)) == "17 is better"

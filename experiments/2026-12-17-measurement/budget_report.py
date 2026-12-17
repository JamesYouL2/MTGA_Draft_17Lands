"""Merge budget.py's per-level outputs into the M1 and M4 report (PROTOCOL.md).

    python budget_report.py BUDGET_DIR --json budget.json > budget.md
"""

import argparse
import glob
import json
import os

import numpy as np

from budget import LADDER


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("dir")
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    out, rows = None, {}
    for path in sorted(glob.glob(os.path.join(args.dir, "**", "budget-*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            js = json.load(f)
        out = out or js
        rows.update({k: v for k, v in js["ladder"].items() if v})
    out["ladder"] = rows
    s2 = lambda k: rows[k]["s"] ** 2 if k in rows else float("nan")
    sig = lambda k: k in rows and rows[k]["s"] >= 2 * rows[k]["s_se"]
    base, player = s2("set + play"), s2("+ player")
    out["share_player"] = 1 - player / base
    out["share_after_player"] = {k: 1 - s2(k) / player for k, _ in LADDER[2:7] if k in rows}
    out["share_reversed"] = {k: 1 - s2(k) / base for k, _ in LADDER[7:] if k in rows}
    power = {}
    for k in ("set + play", "+ player", "+ composition (B)"):
        if k in rows:
            V = rows[k]["resid_var"]
            power[k] = {str(d): int(np.ceil(8 * V / (d / 100) ** 2)) for d in (0.25, 0.5, 1, 2)}
    out["power"] = power
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)

    print("# The budget (M1) and power (M4)\n")
    print(f"{out['decks']} decks, {int(out['games'])} games, {out['games_per_deck']:.2f} games a deck, "
          f"game win rate {out['win_rate']:.4f}.\n")
    print("## Game win rate by tracked record before the game\n")
    print("| wins-losses before | games | win rate |\n|---|---|---|")
    for w, l, n, wr in out["record"]:
        print(f"| {w}-{l} | {n:,} | {100 * wr:.1f} |")
    print("\n## Deck-to-deck spread left at each level\n")
    print("Record terms and the spread fit together; s is in log-odds against opponents of the same "
          "record.\n")
    print("| level | s, log-odds (SE) | win-rate points | scale c | wins-before terms (1..6) | "
          "losses-before (1, 2) |\n|---|---|---|---|---|---|")
    for k, _ in LADDER:
        r = rows.get(k)
        if r:
            wb = " ".join(f"{x:+.2f}" for x in r["wins_before"])
            lb = " ".join(f"{x:+.2f}" for x in r["losses_before"])
            print(f"| {k} | {r['s']:.4f} ({r['s_se']:.4f}) | {r['s_points']:.2f} | {r['c']:.3f} | {wb} | {lb} |")
    print(f"\nThe player buckets explain {out['share_player']:.1%} of the set-and-play spread (s^2)"
          f"{'' if sig('+ player') else '; the spread left after them is within 2 SEs of zero'}.\n")
    print("Share of the spread left after the player buckets that each deck part explains "
          "(only readable where the spread is clear of zero):\n")
    for k, v in out["share_after_player"].items():
        print(f"- {k}: {v:.1%}{'' if sig(k) else ' (its spread is within 2 SEs of zero)'}")
    print("\nDeck parts first, before the player (share of the set-and-play spread):\n")
    for k, v in out["share_reversed"].items():
        print(f"- {k}: {v:.1%}")
    print("\n## Power (M4)\n")
    print("Decks per arm to see a difference in mean game win rate at 2 SEs between two groups of real "
          "decks, from the spread of deck residuals (game results less a plain fit) after each level:\n")
    print("| residuals after | 0.25 pts | 0.5 pts | 1 pt | 2 pts |\n|---|---|---|---|---|")
    for k, v in power.items():
        print(f"| {k} | " + " | ".join(f"{v[d]:,}" for d in ("0.25", "0.5", "1", "2")) + " |")


if __name__ == "__main__":
    main()

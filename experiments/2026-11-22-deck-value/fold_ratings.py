"""Two independent rating sets from one game dump (P3CONFIRM.md).

    python fold_ratings.py --games games.csv.gz --drafts drafts.json.gz \
        --dataset dataset.json.gz --a ratings_a.json.gz --b ratings_b.json.gz

The games of the drafts in --drafts are left out of both, as holdout.py's
--heldout leaves them out. Every other draft goes to half A or half B by a hash
of its draft ID, so all builds of one pool land in the same half. Each output is
the app's dataset with win rates from its half only. As in holdout.py, a card is
rated where it has MIN_SAMPLES copies in hand in the whole dump, so both halves
rate the same cards. Copies are counted as 17Lands counts them (since the rerun
of 2026-11-24; run 45259059583 counted a card once per game).
"""

import argparse
import csv
import gzip
import json
import os
import sys

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools")
sys.path.insert(0, os.path.join(TOOLS, "AdvisorReplay"))
import holdout  # noqa: E402  (puts Tools/DeckScoreFit on the path)
from decks import deck_hash  # noqa: E402
from games import ALL, _count, read_games  # noqa: E402

SALT = "p3fold"
TWO_COLORS = "2c"  # land_counts: two-color decks with no splash


def land_counts(lines, lands, keep):
    """{group: {land: [copies in hand, won, copies not drawn, won]}} over the games
    of decks where keep(deck key), counted as read_games(copies=True) counts.

    A game counts in "All Decks" and in its deck's group: its main colors
    alone if it has no splash ("WR"), else main colors + splash ("WR+B").
    A two-color deck with no splash also counts in "2c", every such deck. The
    groups of read_games mix splash decks into their main colors, where a dual
    land fixes the splash; a two-color deck's lands are priced on two-color
    decks alone."""
    lines = iter(lines)
    header = next(csv.reader([next(lines)]))
    col = {name: i for i, name in enumerate(header)}
    cards = [(n, col[f"deck_{n}"], col.get(f"opening_hand_{n}"), col.get(f"drawn_{n}"),
              col.get(f"tutored_{n}")) for n in lands if f"deck_{n}" in col]
    out = {}
    for fields in csv.reader(lines):
        if not keep(f"{fields[col['draft_id']]}:{fields[col['build_index']]}"):
            continue
        won = fields[col["won"]] == "True"
        main, splash = fields[col["main_colors"]], fields[col["splash_colors"]]
        groups = [out.setdefault(ALL, {})]
        if main:
            groups.append(out.setdefault(f"{main}+{splash}" if splash else main, {}))
            if len(main) == 2 and not splash:
                groups.append(out.setdefault(TWO_COLORS, {}))
        for name, d, oh, dr, tu in cards:
            in_deck = _count(fields[d])
            if not in_deck:
                continue
            seen = sum(_count(fields[i]) for i in (oh, dr) if i is not None)
            unseen = max(in_deck - seen - (_count(fields[tu]) if tu is not None else 0), 0)
            for g in groups:
                c = g.setdefault(name, [0, 0, 0, 0])
                c[0] += seen
                c[2] += unseen
                if won:
                    c[1] += seen
                    c[3] += unseen
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--games", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--a", required=True)
    ap.add_argument("--b", required=True)
    ap.add_argument("--land-counts",
                    help="Also write half B's copy counts for every land, basics included "
                         "(wiring/LANDS.md)")
    ap.add_argument("--land-counts-a",
                    help="The same for half A (wiring/LANDTERM.md)")
    args = ap.parse_args(argv)

    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        held = {d["id"] for d in json.load(f)}
    with gzip.open(args.dataset, "rt", encoding="utf-8") as f:
        data = json.load(f)

    def fold_of(key):
        draft = key.rsplit(":", 1)[0]
        return 0 if draft in held else 1 + deck_hash(draft, SALT) % 2

    with gzip.open(args.games, "rt", encoding="utf-8", newline="") as f:
        _, folds = read_games(f, set(), fold_of=fold_of, copies=True)
    whole = holdout.merged(holdout.merged(folds[0], folds[1]), folds[2])
    for path, counts in ((args.a, folds[1]), (args.b, folds[2])):
        with gzip.open(path, "wt", encoding="utf-8") as f:
            json.dump(holdout.rebuilt(data, counts, whole), f)
    lands = {"Plains", "Island", "Swamp", "Mountain", "Forest"} | {
        c.get("name", "").split(" // ")[0]
        for c in data["card_ratings"].values() if "Land" in c.get("types", [])}
    for out_path, half in ((args.land_counts, 2), (args.land_counts_a, 1)):
        if not out_path:
            continue
        with gzip.open(args.games, "rt", encoding="utf-8", newline="") as f:
            counts = land_counts(f, lands, lambda key, half=half: fold_of(key) == half)
        with gzip.open(out_path, "wt", encoding="utf-8") as f:
            json.dump(counts, f)
    games = [sum(c[0] for c in folds[i].get(ALL, {}).values()) for i in range(3)]
    total = sum(games)
    print(f"Games in hand: sampled drafts {games[0] / total:.1%}, half A {games[1] / total:.1%}, "
          f"half B {games[2] / total:.1%}")


if __name__ == "__main__":
    main()

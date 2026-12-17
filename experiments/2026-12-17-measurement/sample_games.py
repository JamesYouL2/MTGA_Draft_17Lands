"""Sample decks from a 17Lands game dump, with play/draw results (PROTOCOL.md).

    python sample_games.py --games games.csv.gz --decks 60000 --salt meas1 --out decks.json.gz

The same hash as Tools/DeckScoreFit/decks.py picks the decks. Each deck keeps
its wins and games on the play and on the draw, its games in match order (on
the play, won), its first game's rank and its draft time, beside what decks.py
keeps. Standard library only.
"""

import argparse
import csv
import gzip
import heapq
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "Tools", "DeckScoreFit"))
from decks import deck_hash  # noqa: E402


def read_decks(lines, n, salt=""):
    lines = iter(lines)
    header = next(csv.reader([next(lines)]))
    col = {name: i for i, name in enumerate(header)}
    deck_cols = [(i, name[len("deck_"):]) for i, name in enumerate(header) if name.startswith("deck_")]
    kept, heap = {}, []
    for line in lines:
        if '"' in line:
            fields = next(csv.reader([line]))
        else:
            fields = line.rstrip("\r\n").split(",")
        key = f"{fields[col['draft_id']]}:{fields[col['build_index']]}"
        deck = kept.get(key)
        if deck is None:
            h = deck_hash(key, salt)
            if len(heap) < n:
                heapq.heappush(heap, (-h, key))
            elif h < -heap[0][0]:
                del kept[heapq.heapreplace(heap, (-h, key))[1]]
            else:
                continue
            deck = kept[key] = {
                "id": key,
                "main_colors": fields[col["main_colors"]],
                "splash_colors": fields[col["splash_colors"]],
                "skill": fields[col["user_game_win_rate_bucket"]],
                "experience": fields[col["user_n_games_bucket"]],
                "rank": fields[col["rank"]],
                "draft_time": fields[col["draft_time"]],
                "cards": {
                    name: copies
                    for i, name in deck_cols
                    if fields[i] and (copies := int(float(fields[i])))
                },
                "play": [0, 0],  # wins, games on the play
                "draw": [0, 0],
                "seq": [],  # (match number, on the play, won), put in match order below
            }
        on_play, won = fields[col["on_play"]] == "True", fields[col["won"]] == "True"
        cell = deck["play"] if on_play else deck["draw"]
        cell[0] += won
        cell[1] += 1
        deck["seq"].append((int(fields[col["match_number"]] or 0), int(on_play), int(won)))
    for deck in kept.values():
        deck["seq"] = [[p, w] for _, p, w in sorted(deck["seq"], key=lambda t: t[0])]
    return sorted(kept.values(), key=lambda d: d["id"])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--games", required=True)
    ap.add_argument("--decks", type=int, default=60000)
    ap.add_argument("--salt", default="meas1")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with gzip.open(args.games, "rt", encoding="utf-8", newline="") as f:
        decks = read_decks(f, args.decks, args.salt)
    with gzip.open(args.out, "wt", encoding="utf-8") as f:
        json.dump(decks, f)
    games = sum(d["play"][1] + d["draw"][1] for d in decks)
    print(f"Kept {len(decks)} decks with {games} games")


if __name__ == "__main__":
    main()

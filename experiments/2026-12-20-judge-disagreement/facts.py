"""Deck facts of drafters' decks the judges never saw, with results kept apart.

    python facts.py --games games.csv.gz --set SNC --prep PREP --src APP --out facts/ --results results/

A deck is one build of one draft. Drafts with a deck in the judges' training
sample (the 60,000 lowest deck hashes, salt meas1) are left out whole, and so are
decks of another size than 40. The facts are the graders' own (same_pool.Grader):
the deck's top two colors are main and the rest a splash, missing spells are
charged by the pool's size, and ratings come from the half of drafts the deck is
not in. OUT/SET.npz holds the facts and how many games were played; whether they
were won goes to RESULTS/SET.npz, which size.py never opens.
"""

import argparse
import csv
import multiprocessing
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in ("2026-12-17-same-pool", "2026-12-17-measurement", "2026-11-22-deck-value/judge2"):
    sys.path.insert(0, os.path.join(HERE, "..", p))
import same_pool  # noqa: E402
from judge2 import TERMS  # noqa: E402
from judge3 import LAND_FACTS, SPELL_FACTS  # noqa: E402
from pools import half, key_columns, key_fields, open_lines, parse, phase1_drafts  # noqa: E402

FACTS = ("score",) + tuple(TERMS) + tuple(SPELL_FACTS) + tuple(LAND_FACTS)
BUCKETS = ("skill", "experience", "rank")
W = {}


def read_decks(path, seen):
    """({id: deck}, {id: [wins, games on the play, wins, games on the draw]}) of 40-card
    decks from drafts not in seen."""
    decks, results, dropped = {}, {}, set()
    with open_lines(path) as lines:
        header = next(csv.reader([next(lines)]))
        col = {name: i for i, name in enumerate(header)}
        cols = key_columns(header)
        deck_cols = [(i, c[len("deck_"):]) for i, c in enumerate(header) if c.startswith("deck_")]
        sb_cols = [(i, c[len("sideboard_"):]) for i, c in enumerate(header) if c.startswith("sideboard_")]
        for line in lines:
            draft, build = key_fields(line, cols)
            key = f"{draft}:{build}"
            if draft in seen or key in dropped:
                continue
            fields = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
            if key not in decks:
                d = parse(fields, col, deck_cols, sb_cols)
                if sum(d["deck"].values()) != 40:
                    dropped.add(key)
                    continue
                decks[key] = {"id": key, "deck": d["deck"], "pool": sum(d["pool"].values()),
                              **{k: d[k] for k in BUCKETS}}
                results[key] = [0, 0, 0, 0]
            at = 0 if fields[col["on_play"]] == "True" else 2
            results[key][at] += fields[col["won"]] == "True"
            results[key][at + 1] += 1
    return decks, results, len(dropped)


def start(src, prep):
    sys.path.insert(0, os.path.abspath(src))
    W["half"] = {h: same_pool.Half(os.path.join(prep, f"ratings_{'ab'[h - 1]}.json.gz")) for h in (1, 2)}
    W["builder"] = same_pool.Builder()


def measure(d):
    """The deck's facts in FACTS' order, or why it was skipped."""
    clean = W["half"][3 - half(d["id"].rsplit(":", 1)[0])]
    cards = {}
    for n, k in d["deck"].items():
        c = clean.canon(n)
        if c is None:
            return "card not in the ratings"
        cards[c] = cards.get(c, 0) + k
    deck = clean.f.deck(cards)
    if deck is None:
        return "card not in the ratings"
    f = same_pool.Grader(clean, d["pool"]).facts(cards, *same_pool.rule_colors(W["builder"], deck))
    return "no score" if f is None else [float(f[k]) for k in FACTS]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--games", "--set", "--prep", "--src", "--out", "--results"):
        ap.add_argument(k, required=True)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args(argv)
    seen, _ = phase1_drafts(args.games, 60000, "meas1")
    decks, results, dropped = read_decks(args.games, seen)
    ids = sorted(decks)[: args.limit or None]
    with multiprocessing.Pool(args.workers, start, (args.src, args.prep)) as pool:
        got = pool.map(measure, [decks[i] for i in ids], chunksize=200)
    skipped = Counter(g for g in got if isinstance(g, str))
    kept = [(i, g) for i, g in zip(ids, got) if not isinstance(g, str)]
    if ids and not kept:
        raise SystemExit(f"{args.set}: no deck could be read, {dict(skipped)}")
    ids, got = [i for i, _ in kept], [g for _, g in kept]  # both empty if every draft trained the judges
    cells = np.array([results[i] for i in ids], dtype=np.int16).reshape(-1, 4)
    for d in (args.out, args.results):
        os.makedirs(d, exist_ok=True)
    np.savez_compressed(os.path.join(args.out, f"{args.set}.npz"), id=np.array(ids, dtype=str), facts=np.array(got, dtype=float).reshape(-1, len(FACTS)),
                        names=np.array(FACTS), games=cells[:, [1, 3]],
                        **{k: np.array([decks[i][k] for i in ids]) for k in BUCKETS})
    np.savez_compressed(os.path.join(args.results, f"{args.set}.npz"), id=np.array(ids, dtype=str), wins=cells[:, [0, 2]])
    print(f"{args.set}: {len(ids)} decks, {int(cells[:, [1, 3]].sum())} games; left out {len(seen)} training drafts, "
          f"{dropped} decks not of 40 cards, {dict(skipped)}")


if __name__ == "__main__":
    main()

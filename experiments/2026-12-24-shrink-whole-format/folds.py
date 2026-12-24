"""Fresh drafts, and each quarter's ratings for the judges with the other three
quarters' for the advisor (PROTOCOL.md).

    python folds.py --games games.csv.gz --sampled sampled.json.gz --earlier drafts.json.gz \
        --template ratings_a.json.gz --keep 960 --set FDN --out prep

Writes PREP/SET/drafts.json.gz and, for each rotation f, in PREP/SET-f{f}:
judge.json.gz and {most,quarter}-{base,shrink}.json.gz. most-gihwr-only.json.gz
is most-base again, under the name of the cell that reads it.
"""

import argparse
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-24-early-ratings"))
from ratings import holdout, rated, read_games, shrink, write  # noqa: E402
from decks import deck_hash  # noqa: E402  (Tools/DeckScoreFit, put on the path by holdout)

FOLDS = 4
HELD = FOLDS  # read_games' fifth fold: the drafts the advisor drafts


def fresh(sampled, earlier, keep):
    used = {d["id"] for d in earlier}
    left = [d for d in sampled if d["id"] not in used][:keep]
    if len(left) != keep or len({d["id"] for d in left}) != keep:
        raise SystemExit(f"{len(left)} fresh drafts, some twice or fewer than {keep}")
    return left


def fold(draft, held):
    return HELD if draft in held else deck_hash(draft, "shrink-whole-format") % FOLDS


def rotation(template, counts, f):
    """{name: dataset} when the judges read fold f of the FOLDS counts."""
    others = [counts[(f + k) % FOLDS] for k in range(1, FOLDS)]
    most = {}
    for c in others:
        most = holdout.merged(most, c)
    out = {"judge": holdout.rebuilt(template, counts[f], holdout.merged(most, counts[f]))}
    for size, c in (("most", most), ("quarter", others[0])):
        base = holdout.rebuilt(template, c, c)
        out[f"{size}-base"], out[f"{size}-shrink"] = base, shrink(base)
    out["most-gihwr-only"] = out["most-base"]
    return out


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--games", "--sampled", "--earlier", "--template", "--set", "--out"):
        ap.add_argument(name, required=True)
    ap.add_argument("--keep", type=int, required=True)
    args = ap.parse_args(argv)
    drafts = fresh(read(args.sampled), read(args.earlier), args.keep)
    held = {d["id"] for d in drafts}
    with gzip.open(args.games, "rt", encoding="utf-8", newline="") as f:
        _, counts = read_games(f, set(), copies=True, fold_of=lambda key: fold(key.rsplit(":", 1)[0], held))
    if not counts[HELD]:
        raise SystemExit("none of the drafts are in the game data")
    os.makedirs(os.path.join(args.out, args.set), exist_ok=True)
    write(os.path.join(args.out, args.set, "drafts.json.gz"), drafts)
    template = read(args.template)
    for f in range(FOLDS):
        where = os.path.join(args.out, f"{args.set}-f{f}")
        os.makedirs(where, exist_ok=True)
        for name, data in rotation(template, counts, f).items():
            write(os.path.join(where, f"{name}.json.gz"), data)
            if not name.endswith(("shrink", "only")):
                print(f"{args.set} rotation {f} {name}: %d of %d cards rated" % rated(data))


if __name__ == "__main__":
    main()

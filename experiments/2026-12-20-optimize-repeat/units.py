"""Earlier samples to leave out, the drafters' decks, and shards.

    python units.py used --old used/*/pools-SNC*.json.gz used/pool5/*/*.json.gz \
        --out used.json.gz
    python units.py attach --games games.csv.gz --pools sampled.json.gz --n 5000 --used used.json.gz \
        --out units.json.gz
    python units.py split --units units.json.gz --shards 2 --out shards
    python units.py plan

`used` writes the drafts of every earlier sample (same_pool's files, whose pools
are draft:build, and the kit's) as one list for pools.py --used. `attach` adds
to each sampled pool the drafter's deck of the same build, basics included. It
keeps the first n pools, in sample order, whose deck has exactly 40 cards and
whose pool no other kept draft has, and checks that none was used before.
Standard library only.
"""

import argparse
import csv
import gzip
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
import pools  # noqa: E402

SHARD = 2500


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def write(path, data):
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(data, f)


def drafts_of(sample):
    """The draft IDs of a pools file, in either format."""
    items = sample["pools"] if isinstance(sample, dict) else sample
    return {p.get("draft") or p["id"].split(":")[0] for p in items}


def used(args):
    old = set()
    for path in args.old:
        old |= drafts_of(read(path))
    write(args.out, [{"id": d} for d in sorted(old)])
    print(f"{len(old)} drafts in {len(args.old)} earlier sample files")


def decks(games, wanted):
    """{draft: (build, {name: copies})}: the deck of each wanted draft's lowest build."""
    header, lines = pools.rows(games)
    cols = [(i, c.split("_", 1)[1]) for i, c in enumerate(header) if c.startswith("deck_")]
    out = {}
    for draft, build, line in lines:
        if draft not in wanted or (draft in out and build >= out[draft][0]):
            continue
        fields = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
        deck = {}
        for i, name in cols:
            if fields[i] and (k := int(float(fields[i]))):
                deck[name] = deck.get(name, 0) + k
        out[draft] = (build, dict(sorted(deck.items())))
    return {d: deck for d, (_, deck) in out.items()}


def attach(args):
    sampled = read(args.pools)
    old = set()
    for path in args.used:
        old |= drafts_of(read(path))
    shared = {u["id"] for u in sampled} & old
    if shared:
        raise SystemExit(f"{len(shared)} sampled pools were used before")
    found = decks(args.games, {u["id"] for u in sampled})
    kept, seen, why = [], set(), {"deck not 40 cards": 0, "same pool as another draft": 0}
    for u in sampled:
        deck = found[u["id"]]
        key = tuple(sorted(u["pool"].items()))
        if sum(deck.values()) != 40:
            why["deck not 40 cards"] += 1
        elif key in seen:
            why["same pool as another draft"] += 1
        else:
            seen.add(key)
            kept.append({**u, "deck": deck})
        if len(kept) == args.n:
            break
    if len(kept) < args.n:
        raise SystemExit(f"only {len(kept)} pools kept of {len(sampled)}, {args.n} asked for: {why}")
    write(args.out, kept)
    print(f"{args.n} pools kept, none used before; passed over on the way: {why}")


def split(args):
    units = read(args.units)
    for i in range(args.shards):
        write(os.path.join(args.out, f"pools-{i}.json.gz"), units[i :: args.shards])
    print(f"{len(units)} pools in {args.shards} shards")


def plan(args):
    """The build matrix: every set dealt into shards of about SHARD pools."""
    with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
        sizes = json.load(f)["pools"]
    jobs = [{"set": s, "shards": -(-n // SHARD), "shard": i}
            for s, n in sorted(sizes.items()) for i in range(-(-n // SHARD))]
    print(json.dumps({"include": jobs}))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("used")
    u.add_argument("--old", nargs="+", required=True)
    u.add_argument("--out", required=True)
    a = sub.add_parser("attach")
    a.add_argument("--games", required=True)
    a.add_argument("--pools", required=True)
    a.add_argument("--used", nargs="+", required=True)
    a.add_argument("--n", type=int, required=True)
    a.add_argument("--out", required=True)
    s = sub.add_parser("split")
    s.add_argument("--units", required=True)
    s.add_argument("--shards", type=int, required=True)
    s.add_argument("--out", required=True)
    sub.add_parser("plan")
    args = ap.parse_args(argv)
    {"used": used, "attach": attach, "split": split, "plan": plan}[args.cmd](args)


if __name__ == "__main__":
    main()

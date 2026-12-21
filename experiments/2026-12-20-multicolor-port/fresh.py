"""Earlier pools in the kit's format, the fresh drafts left, and shards.

    python fresh.py used --games games.csv.gz --old used/*/pools-SNC*.json.gz \
        --out used-SNC.json.gz [--any-draft] [--json count.json]
    python fresh.py split --pools pools-SNC.json.gz --used used-SNC.json.gz --n 13917 \
        --shards 6 --out shards

`used` reads every earlier sample of the set (same_pool's pools files, whose
pools are draft:build), writes their drafts as one list for pools.py --used, and
counts the drafts in the dump that are in none of them and, unless --any-draft,
not in the judges' training. `split` checks a new sample is fresh, then deals it
into shards. Standard library only.
"""

import argparse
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
    old, sets = set(), set()
    for path in args.old:
        d = read(path)
        if isinstance(d, dict):
            sets.add(d["set"])
        old |= drafts_of(d)
    code = pools.expansion(args.games)
    if sets - {code}:
        raise SystemExit(f"earlier samples are for {sorted(sets)}, the dump for {code}")
    _, lines = pools.rows(args.games)
    dump = {draft for draft, _, _ in lines}
    trained = set() if args.any_draft else pools.training_drafts(args.games, None)
    fresh = dump - trained - old
    write(args.out, [{"id": d} for d in sorted(old)])
    count = {"set": code, "drafts in dump": len(dump), "in the judges' training": len(trained & dump),
             "in earlier samples": len(old & dump), "earlier samples outside the dump": len(old - dump),
             "fresh": len(fresh), "any draft": args.any_draft}
    print(json.dumps(count))
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(count, f)


def plan(args):
    """The build matrix: every set's parts, dealt into shards of about SHARD pools."""
    with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
        sizes = json.load(f)
    jobs = []
    for s, n in sorted(sizes["pools"].items()):
        parts = {"main": n}
        if s in sizes["cast"]:
            parts = {"fresh": n, "extra": sizes["cast"][s] - n}
        for part, k in parts.items():
            shards = -(-k // SHARD)
            jobs += [{"set": s, "part": part, "n": k, "shards": shards, "shard": i} for i in range(shards)]
    print(json.dumps({"include": jobs}))


def split(args):
    units = read(args.pools)
    ids = [u["id"] for u in units]
    if len(ids) != len(set(ids)) or len(ids) != args.n:
        raise SystemExit(f"{len(ids)} pools ({len(set(ids))} distinct), expected {args.n}")
    old = set()
    for path in args.used:
        old |= drafts_of(read(path))
    shared = set(ids) & old
    if shared:
        raise SystemExit(f"{len(shared)} pools were used before")
    outside = ""
    if args.outside_training:
        trained = set(ids) & pools.training_drafts(args.outside_training, None)
        if trained:
            raise SystemExit(f"{len(trained)} pools are from the judges' training")
        outside = ", none from the judges' training"
    print(f"{len(ids)} pools, none used before{outside}, in {args.shards} shards")
    for i in range(args.shards):
        write(os.path.join(args.out, f"pools-{i}.json.gz"), units[i :: args.shards])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    u = sub.add_parser("used")
    u.add_argument("--games", required=True)
    u.add_argument("--old", nargs="+", required=True)
    u.add_argument("--any-draft", action="store_true")
    u.add_argument("--out", required=True)
    u.add_argument("--json")
    sub.add_parser("plan")
    s = sub.add_parser("split")
    s.add_argument("--pools", required=True)
    s.add_argument("--used", nargs="+", required=True)
    s.add_argument("--n", type=int, required=True)
    s.add_argument("--shards", type=int, required=True)
    s.add_argument("--out", required=True)
    s.add_argument("--outside-training", metavar="GAMES", help="Also check no pool is a training draft of this dump")
    args = ap.parse_args(argv)
    {"used": used, "plan": plan, "split": split}[args.cmd](args)


if __name__ == "__main__":
    main()

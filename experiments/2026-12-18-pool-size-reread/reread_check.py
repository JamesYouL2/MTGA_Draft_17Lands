"""R0 for the pool-size re-read: the re-run builds the same decks as the original run.

For each set, compares a re-run same_pool.py output with the original one:
the same pools, the same builds in every pool, and, where the ranking did not
use the grader (2A's Suggest Deck roles, and 2B's V0), the same first deck.
Where a candidate score ranks (2B's V1-V5), the first deck may move, since
its score column is charged differently; the share that moved is reported.
On pools of 42 cards or more the two charges are the same number, so there
every deck and every grade must equal the original's.

Usage: python reread_check.py --old DIR --new DIR --sets ... [--labels V0 V1 ...]
"""
import argparse
import glob
import gzip
import hashlib
import json
import os
import sys

# Roles Suggest Deck itself picks, unchanged by the grader's charge.
APP_ROLES = ("first", "top")
FULL = 42  # deck_scorer charges against min(42, pool size)


def key(cards):
    return hashlib.sha1(json.dumps(cards, sort_keys=True).encode()).hexdigest()[:20]


def find(root, name):
    hits = glob.glob(os.path.join(root, "**", name), recursive=True)
    return hits[0] if len(hits) == 1 else None


def summary(path):
    """{pool id: (builds, {role: deck key}, shown keys, every deck's key and grades on a
    full pool or None)} and the output's charge."""
    with gzip.open(path, "rt", encoding="utf-8") as f:
        d = json.load(f)
    out = {}
    for r in d["records"]:
        k = lambda i: key(r["decks"][i]["cards"])
        full = None
        if sum(r.get("pool", {}).values()) >= FULL:
            full = [(key(x["cards"]), json.dumps(x.get("win"), sort_keys=True)) for x in r["decks"]]
        out[r["id"]] = (sorted(k(i) for i in r["generated"]),
                        {role: k(i) for role, i in r["roles"].items()},
                        [k(i) for i in r.get("shown", [])], full)
    return out, d.get("charge", "full")


def compare(old, new, ranked_by_app):
    """Failures, and the share of pools whose first deck moved."""
    fails = []
    if set(old) != set(new):
        fails.append(f"pools differ ({len(set(old) ^ set(new))})")
    moved = n = 0
    for i in sorted(set(old) & set(new)):
        (g0, r0, s0, f0), (g1, r1, s1, f1) = old[i], new[i]
        if g0 != g1:
            fails.append(f"{i}: builds differ")
        if f0 != f1:
            fails.append(f"{i}: a full pool's decks or grades differ")
        n += 1
        moved += r0.get("first") != r1.get("first")
        if ranked_by_app:
            for role in APP_ROLES:
                if r0.get(role) != r1.get(role):
                    fails.append(f"{i}: {role} deck differs")
            if s0 != s1:
                fails.append(f"{i}: shown decks differ")
    return fails, (moved / n if n else None)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--labels", nargs="*", default=[""],
                    help="2B's labels (V0 V1 ...); none for 2A's unlabeled outputs")
    args = ap.parse_args(argv)
    fails = []
    print("| set | run | pools | first deck moved |\n|---|---|---|---|")
    for s in args.sets:
        for label in args.labels or [""]:
            name = f"sp-{label + '-' if label else ''}{s}.json.gz"
            po, pn = find(args.old, name), find(args.new, name)
            if po is None or pn is None:
                fails.append(f"{s} {label or '2A'}: {name} missing from {'old' if po is None else 'new'}")
                continue
            old, c0 = summary(po)
            new, c1 = summary(pn)
            if c0 != "full" or c1 != "pool":
                fails.append(f"{s} {label or '2A'}: charges are {c0!r} (old) and {c1!r} (new)")
            f, moved = compare(old, new, ranked_by_app=label in ("", "V0"))
            fails += [f"{s} {label or '2A'}: {x}" for x in f[:20]]
            print(f"| {s} | {label or '2A'} | {len(new)} | {'-' if moved is None else f'{moved:.2%}'} |")
    print()
    if fails:
        print(f"**R0 FAILED** ({len(fails)}):\n")
        for x in fails[:100]:
            print(f"- {x}")
        sys.exit(1)
    print("**R0 passed:** the same pools and builds as the original runs, the same Suggest Deck "
          f"decks (first, top, shown) where the app ranks, and on pools of {FULL}+ cards the same "
          "decks and grades.")


if __name__ == "__main__":
    main()

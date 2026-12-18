"""Sample real pools from a 17Lands game dump (PROTOCOL.md, Pools).

    python pools.py --games games.csv.gz --set FDN --n 10000 --n-in 1000 --out pools-FDN.json.gz

A pool is one draft: the deck_ and sideboard_ cards of the draft's lowest
build_index in the dump, basics left out. The human deck is that build's deck_
cards, basics included.

Pass 1 finds the Phase 1 sample (the --meas-n lowest deck hashes with salt
--meas-salt, as sample_games.py took them), so pools can come from drafts with
no deck in it. Pass 2 keeps the lowest draft hashes (salt --salt) of two kinds:
up to --n drafts outside the sample ("main"), and --n-in inside it ("k4", for
check K4). A set with fewer than --min-out drafts outside the sample (KTK and
TMT were sampled whole) takes its main pools from inside it, flagged
in_training. Standard library only.
"""

import argparse
import csv
import gzip
import heapq
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))
from decks import deck_hash  # noqa: E402

BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}
FOLD_SALT = "p3fold"  # the rating halves' draft split (meas_features.FOLD_SALT)
# Where draft_id and build_index sit is read from each dump's header: newer
# dumps have a game_time column before build_index, older ones (DMU, NEO, SNC)
# don't.


def half(draft_id):
    """1 (A) or 2 (B), as fold_ratings.py splits drafts."""
    return 1 + deck_hash(draft_id, FOLD_SALT) % 2


def open_lines(path):
    return gzip.open(path, "rt", encoding="utf-8", newline="") if path.endswith(".gz") else open(path, encoding="utf-8", newline="")


def key_columns(header):
    """(draft_id, build_index) column positions; both must lead the dump."""
    try:
        cols = header.index("draft_id"), header.index("build_index")
    except ValueError:
        raise SystemExit(f"unexpected dump columns: {header[:8]}")
    if max(cols) > 10:
        raise SystemExit(f"unexpected dump columns: {header[:12]}")
    return cols


def key_fields(line, cols):
    """(draft_id, build_index) from a dump line, without parsing the rest."""
    last = max(cols)
    f = line.split(",", last + 1)
    if any('"' in x for x in f[: last + 1]):
        f = next(csv.reader([line]))
    return f[cols[0]], f[cols[1]]


def phase1_drafts(path, n, salt):
    """Drafts with a deck in Phase 1's sample: the n lowest deck hashes."""
    heap, seen = [], set()
    with open_lines(path) as lines:
        cols = key_columns(next(csv.reader([next(lines)])))
        for line in lines:
            draft, build = key_fields(line, cols)
            key = f"{draft}:{build}"
            if key in seen:
                continue
            seen.add(key)
            h = deck_hash(key, salt)
            if len(heap) < n:
                heapq.heappush(heap, (-h, key))
            elif h < -heap[0][0]:
                heapq.heapreplace(heap, (-h, key))
    return {key.rsplit(":", 1)[0] for _, key in heap}, len(seen)


def parse(fields, col, deck_cols, sb_cols):
    deck, pool = Counter(), Counter()
    for i, name in deck_cols:
        if fields[i] and (n := int(float(fields[i]))):
            deck[name] += n
            if name not in BASICS:
                pool[name] += n
    for i, name in sb_cols:
        if fields[i] and (n := int(float(fields[i]))) and name not in BASICS:
            pool[name] += n
    return {
        "main_colors": fields[col["main_colors"]],
        "splash_colors": fields[col["splash_colors"]],
        "skill": fields[col["user_game_win_rate_bucket"]],
        "experience": fields[col["user_n_games_bucket"]],
        "rank": fields[col["rank"]],
        "deck": dict(sorted(deck.items())),
        "pool": dict(sorted(pool.items())),
    }


def excluded_drafts(paths):
    """Drafts already used by another run's pools (pools.py outputs)."""
    out = set()
    for path in paths:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            out |= {p["draft"] for p in json.load(f)["pools"]}
    return out


def sample(path, sample1, n, n_in, salt, exclude=frozenset()):
    """{kind: {draft: record}}: the lowest draft hashes outside and inside sample1."""
    heaps = {"out": [], "in": []}
    size = {"out": n, "in": n_in}
    kept = {"out": {}, "in": {}}
    drafts = {"out": set(), "in": set()}
    with open_lines(path) as lines:
        header = next(csv.reader([next(lines)]))
        col = {name: i for i, name in enumerate(header)}
        cols = key_columns(header)
        deck_cols = [(i, c[len("deck_"):]) for i, c in enumerate(header) if c.startswith("deck_")]
        sb_cols = [(i, c[len("sideboard_"):]) for i, c in enumerate(header) if c.startswith("sideboard_")]
        for line in lines:
            draft, build = key_fields(line, cols)
            if draft in exclude:
                continue
            kind = "in" if draft in sample1 else "out"
            drafts[kind].add(draft)
            heap, k = heaps[kind], kept[kind]
            rec = k.get(draft)
            if rec is not None:
                if int(build) >= rec["build"]:
                    continue
            else:
                h = deck_hash(draft, salt)
                if len(heap) < size[kind]:
                    heapq.heappush(heap, (-h, draft))
                elif heap and h < -heap[0][0]:
                    del k[heapq.heapreplace(heap, (-h, draft))[1]]
                else:
                    continue
            fields = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
            k[draft] = {"draft": draft, "build": int(build), "hash": deck_hash(draft, salt),
                        **parse(fields, col, deck_cols, sb_cols)}
    return kept, {kind: len(v) for kind, v in drafts.items()}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--games", required=True)
    ap.add_argument("--set", required=True)
    ap.add_argument("--n", type=int, default=10000)
    ap.add_argument("--n-in", type=int, default=1000)
    ap.add_argument("--min-out", type=int, default=1000)
    ap.add_argument("--salt", default="pool1")
    ap.add_argument("--meas-salt", default="meas1")
    ap.add_argument("--meas-n", type=int, default=60000)
    ap.add_argument("--exclude", nargs="*", default=[],
                    help="Other runs' pools files: their drafts are left out")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    exclude = excluded_drafts(args.exclude)
    sample1, decks = phase1_drafts(args.games, args.meas_n, args.meas_salt)
    # The main pools may have to come from inside the sample: keep enough of both.
    kept, drafts = sample(args.games, sample1, args.n, max(args.n, args.n_in), args.salt, exclude)
    by_hash = lambda recs: sorted(recs.values(), key=lambda r: r["hash"])
    out_pools, in_pools = by_hash(kept["out"]), by_hash(kept["in"])
    if drafts["out"] >= args.min_out:
        main_pools, k4 = out_pools[: args.n], in_pools[: args.n_in]
        main_in_training = False
    else:
        main_pools, k4 = in_pools[: args.n], []
        main_in_training = True
    pools = []
    for kind, recs, in_training in (("main", main_pools, main_in_training), ("k4", k4, True)):
        for r in recs:
            r = dict(r)
            del r["hash"]
            pools.append({"id": f"{r['draft']}:{r['build']}", "kind": kind, "in_training": in_training,
                          "half": half(r["draft"]), **r})
    counts = {"decks in dump": decks, "drafts in dump": drafts["out"] + drafts["in"],
              "drafts outside the Phase 1 sample": drafts["out"], "main pools": len(main_pools),
              "main pools in training": main_in_training, "k4 pools": len(k4),
              "drafts excluded (other runs' pools)": len(exclude)}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with gzip.open(args.out, "wt", encoding="utf-8") as f:
        json.dump({"set": args.set, "salt": args.salt, "counts": counts, "pools": pools}, f)
    print(f"{args.set} pools: {json.dumps(counts)}")


if __name__ == "__main__":
    main()

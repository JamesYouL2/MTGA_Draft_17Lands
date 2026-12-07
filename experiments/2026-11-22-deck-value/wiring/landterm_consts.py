"""The land term's two constants, from half A (wiring/LANDTERM.md).

    python landterm_consts.py ROOT --out consts.json

ROOT holds fold_ratings.py's land-counts-A.json.gz per set, each in a folder
named for the set. In two-color decks with no splash ("2c"), per set:
- basic_iwd: the IWD of the five basics pooled, in win-rate points;
- seen: the share of nonbasic land copies seen in a game, all nonbasics pooled.
Each constant is the equal-weight mean over sets.
"""

import argparse
import glob
import gzip
import json
import os

TWO_COLORS = "2c"
BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest"}


def per_set(counts):
    group = counts.get(TWO_COLORS, {})
    s = sw = u = uw = 0
    ns = nu = 0
    for name, (seen, won, unseen, unseen_won) in group.items():
        if name in BASICS:
            s, sw, u, uw = s + seen, sw + won, u + unseen, uw + unseen_won
        else:
            ns, nu = ns + seen, nu + unseen
    if not (s and u and ns + nu):
        return None
    return {"basic_iwd": 100.0 * (sw / s - uw / u), "seen": ns / (ns + nu),
            "basic_copies_seen": s, "nonbasic_copies": ns + nu}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("root")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    sets = {}
    for path in sorted(glob.glob(os.path.join(args.root, "**", "land-counts-A.json.gz"), recursive=True)):
        code = os.path.basename(os.path.dirname(path))
        with gzip.open(path, "rt", encoding="utf-8") as f:
            r = per_set(json.load(f))
        if r:
            sets[code] = r
    if not sets:
        raise SystemExit("No half-A land counts found.")
    out = {
        "basic_iwd": sum(r["basic_iwd"] for r in sets.values()) / len(sets),
        "seen": sum(r["seen"] for r in sets.values()) / len(sets),
        "sets": sets,
    }
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(f"{len(sets)} sets: basic IWD {out['basic_iwd']:+.3f} points, seen share {out['seen']:.4f}\n")
    print("| set | basic IWD | seen share |\n|---|---|---|")
    for code, r in sorted(sets.items()):
        print(f"| {code} | {r['basic_iwd']:+.3f} | {r['seen']:.4f} |")


if __name__ == "__main__":
    main()

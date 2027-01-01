"""Pools to build from: the ones the app drafted in an earlier run, and the ones the same drafts' players ended with.

    python make_units.py --graded graded/KTK-*.json.gz --drafts prep/KTK/drafts.json.gz --out units

Each id is draft:app or draft:player. Writes OUT/part-0.json.gz ... with both pools of a draft in one part.
"""

import argparse
import gzip
import json
import os
from collections import Counter

BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def without_basics(pool):
    return {n: k for n, k in pool.items() if n.replace("Snow-Covered ", "") not in BASICS}


def players_pool(draft):
    """The cards taken: those held at the last pick, and the last one."""
    last = max(draft["picks"], key=lambda p: (p[0], p[1]))
    return dict(Counter([*last[4], last[2]]))


def units(graded, drafts):
    app = {u: a["shipped"]["pool"] for g in graded for u, a in g["units"].items()}
    out = []
    for d in drafts:
        if d["id"] in app:
            out.append([{"id": f"{d['id']}:{who}", "pool": without_basics(pool)}
                        for who, pool in (("app", app[d["id"]]), ("player", players_pool(d)))])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--graded", nargs="+", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--parts", type=int, default=4)
    a = ap.parse_args()
    both = units([read(p) for p in a.graded], read(a.drafts))
    os.makedirs(a.out, exist_ok=True)
    for i in range(a.parts):
        with gzip.open(os.path.join(a.out, f"part-{i}.json.gz"), "wt", encoding="utf-8") as f:
            json.dump([u for pair in both[i :: a.parts] for u in pair], f)
    print(f"{len(both)} drafts, two pools each")


if __name__ == "__main__":
    main()

"""Pools that the splash build run did not use.

    python make_units.py --used prep/KTK/drafts.json.gz --drafts new/*/KTK/drafts.json.gz --graded drafted/*.json.gz --out units

Players' pools come from the --drafts files, the app's from the --graded ones. No draft of --used is taken, and none twice.
Writes OUT/player-0.json.gz ... and OUT/app-0.json.gz ...
"""

import argparse
import gzip
import importlib.util
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("splash_build_units", os.path.join(HERE, "..", "2027-01-01-splash-build", "make_units.py"))
old = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(old)


def units(used, drafts, graded):
    """{"player": units, "app": units}. used: draft ids."""
    player, app = {}, {}
    for d in (d for f in drafts for d in f):
        if d["id"] not in used:
            player.setdefault(d["id"], old.players_pool(d))
    for u, arms in ((u, a) for g in graded for u, a in g["units"].items()):
        if u not in used:
            app.setdefault(u, arms["shipped"]["pool"])
    return {who: [{"id": f"{u}:{who}", "pool": old.without_basics(pool)} for u, pool in sorted(x.items())]
            for who, x in (("player", player), ("app", app))}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--used", required=True)
    for k in ("--drafts", "--graded"):
        ap.add_argument(k, nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--parts", type=int, default=4)
    a = ap.parse_args()
    got = units({d["id"] for d in old.read(a.used)}, [old.read(p) for p in a.drafts], [old.read(p) for p in a.graded])
    os.makedirs(a.out, exist_ok=True)
    for who, x in got.items():
        for i in range(a.parts):
            with gzip.open(os.path.join(a.out, f"{who}-{i}.json.gz"), "wt", encoding="utf-8") as f:
                json.dump(x[i :: a.parts], f)
    print(", ".join(f"{len(x):,} pools ({who})" for who, x in got.items()))


if __name__ == "__main__":
    main()

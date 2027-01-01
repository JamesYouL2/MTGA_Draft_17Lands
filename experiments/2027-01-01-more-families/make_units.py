"""Pools no earlier splash or three-color test has used.

    python make_units.py --drafts new.json.gz --used prep/KTK/drafts.json.gz old/*.json.gz --app graded/*.json.gz --out units

Players' pools come from --drafts, the app's from the --app files. --used are drafts, or built files whose units are left out.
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


def ids(data):
    """The drafts of a sample or of a built file, whatever pool of them it used."""
    return {d["id"] for d in data} if isinstance(data, list) else {u.split(":")[0] for u in data["units"]}


def units(drafts, used, app, most):
    player = [{"id": f"{d['id']}:player", "pool": old.without_basics(old.players_pool(d))} for d in drafts if d["id"] not in used][:most]
    return {"player": player, "app": [{"id": f"{u}:app", "pool": old.without_basics(a["shipped"]["pool"])} for f in app for u, a in f["units"].items()]}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--drafts", required=True)
    for k in ("--used", "--app"):
        ap.add_argument(k, nargs="+", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--most", type=int, default=2000)
    ap.add_argument("--parts", type=int, default=4)
    a = ap.parse_args()
    used = set().union(*(ids(old.read(p)) for p in a.used))
    got = units(old.read(a.drafts), used, [old.read(p) for p in a.app], a.most)
    os.makedirs(a.out, exist_ok=True)
    for who, x in got.items():
        for i in range(a.parts):
            with gzip.open(os.path.join(a.out, f"{who}-{i}.json.gz"), "wt", encoding="utf-8") as f:
                json.dump(x[i :: a.parts], f)
    print(", ".join(f"{len(x):,} pools ({who})" for who, x in got.items()))


if __name__ == "__main__":
    main()

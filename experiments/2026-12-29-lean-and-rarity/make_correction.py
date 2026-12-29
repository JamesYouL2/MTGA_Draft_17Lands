"""How far a card's color and rarity should move its GIH WR, for each set from the OTHER 18.

    python make_correction.py --reads 'read/*/read/*.json' --ratings 'prep-{set}/{set}/ratings_a.json.gz' --out correction.json

Input: what each card is worth by the luck of the draw, and its GIH WR from the other half of the drafts (run 52431767453,
experiments/2026-12-28-blind-spots). Worth is fit on GIH WR and the kinds. A kind's points are its slope over GIH WR's,
so they are on GIH WR's scale. A colorless common has none.
"""

import argparse
import glob
import gzip
import json

import numpy as np

from arms_kinds import KINDS, kinds


def points(sets, left_out):
    A, y, w = [], [], []
    for s, (x, v, g, k) in sets.items():
        if s != left_out:
            out = lambda a: a - np.average(a, axis=0, weights=k)  # noqa: E731
            A.append(np.column_stack([out(g), out(x)])), y.append(out(v)), w.append(k)
    A, y, w = np.vstack(A), np.concatenate(y), np.concatenate(w)
    b = np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (w * y))
    return (b[1:] / b[0]).round(3).tolist()


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--reads", "--ratings", "--out"):
        ap.add_argument(k, required=True)
    a = ap.parse_args()
    sets = {}
    for p in sorted(glob.glob(a.reads)):
        with open(p, encoding="utf-8") as f:
            r = json.load(f)
        with gzip.open(a.ratings.replace("{set}", r["set"]), "rt", encoding="utf-8") as f:
            data = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
        rows = [(kinds(data[c["card"]]), c["value"], c["gihwr"], 1 / (c["se"] ** 2 + 0.4**2)) for c in r["cards"] if c["card"] in data]
        sets[r["set"]] = tuple(np.array(x, float) for x in zip(*rows))
    if len(sets) != 19:
        raise SystemExit(f"{len(sets)} sets, not 19")
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"kinds": KINDS, "points": {s: points(sets, s) for s in sets}}, f, indent=0)


if __name__ == "__main__":
    main()

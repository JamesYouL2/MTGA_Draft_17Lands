"""Fit the gaps arm's amounts, for each set from the OTHER 18.

    python make_ratings.py --prep 'prep-{set}/{set}' --out ratings.json

Input: earlier runs' rating halves and what each spell is worth by the luck of the draw (luck.npz), each half's worth against the other
half's ratings. Worth is fit on GIH WR, the kinds and the two gaps. All are then divided by the slope of worth on GIH WR when only the
kinds stand beside it. So a point of the new rating is worth what a point of the kinds rating is, and the weight of the fit to the pair
and every other part of the advisor keep their balance.
"""

import argparse
import gzip
import json
import os

import numpy as np

import rates

SETS = "BLB DFT DMU DSK EOE FDN FIN FRA HOB KTK LTR MSH NEO OTJ SNC SOS TDM TLA TMT".split()
NOISE = 0.16  # worth's own spread around the fit, as in make_correction.py


def readings(folder):
    z, rows = np.load(os.path.join(folder, "luck.npz")), []
    for h, x in ((1, "a"), (2, "b")):
        with gzip.open(os.path.join(folder, f"ratings_{x}.json.gz"), "rt", encoding="utf-8") as f:
            cards = list(json.load(f)["card_ratings"].values())
        gap, by = rates.gaps(cards), {c["name"]: c for c in rates.rated(cards)}
        for i, n in enumerate(z[f"names{3 - h}"]):
            if (c := by.get(str(n))):
                rows.append([rates.everywhere(c)["gihwr"], *rates.kinds(c), *gap[c["name"]], z[f"v{3 - h}_0"][i], 1 / (z[f"C{3 - h}_0"][i, i] + NOISE)])
    r = np.array(rows, float)
    k = r[:, -1]
    return r[:, :-1] - np.average(r[:, :-1], axis=0, weights=k), k


def slopes(sets, columns):
    A, y, w = (np.concatenate(x) for x in zip(*((r[:, columns], r[:, -1], k) for r, k in sets)))
    return np.linalg.solve(A.T @ (A * w[:, None]), A.T @ (w * y))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--prep", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    data = {s: readings(a.prep.replace("{set}", s)) for s in SETS}
    out = {}
    for s in SETS:
        others = [data[x] for x in SETS if x != s]
        b = slopes(others, list(range(11))) / slopes(others, list(range(9)))[0]
        out[s] = {"rate": round(b[0], 3), "kinds": b[1:9].round(3).tolist(), "drawn": round(b[9], 3), "opening": round(b[10], 3)}
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump({"games": rates.GAMES, "sets": out}, f, indent=0)
    for k in ("rate", "drawn", "opening"):
        x = [v[k] for v in out.values()]
        print(f"{k}: {np.mean(x):.3f} ({min(x):.3f} to {max(x):.3f})")
    print("kinds:", np.mean([v["kinds"] for v in out.values()], axis=0).round(2).tolist())


if __name__ == "__main__":
    main()

"""The registered check: duals in two-color decks, with and without the decks that hold a fetch.

    python no_fetch.py --hands DIR --prep DIR SET ...
"""

import argparse
import gzip
import json
import os

import numpy as np

import hands
import land_value as lv
import value as v


def one(code, hand_dir, prep):
    z = np.load(os.path.join(hand_dir, code + ".npz"))
    with gzip.open(os.path.join(prep, code, code, "ratings_a.json.gz"), "rt", encoding="utf-8") as f:
        cards = hands.lands_of(json.load(f))
    main = z["main"]
    ok = (np.char.str_len(main) == 2) & (z["splash"] == "") & (z["mulligans"] == 0)
    d = {k: z[k][ok] for k in ("deck", "opening_hand", "drawn", "won", "play", "skill", "draft")}
    n = d["deck"].sum(1)
    sane = (n >= 14) & (n <= 20) & (d["opening_hand"] + d["drawn"] <= d["deck"]).all(1)
    d = {k: x[sane] for k, x in d.items()}
    pairs, ix = np.unique(main[ok][sane], return_inverse=True)
    table = np.array([[lv.KINDS.index(k) for k in v.kinds(z["names"], cards, p, "")] for p in pairs])[ix]
    deck, hand, draw = (np.pad(a, ((0, 0), (0, len(lv.KINDS) - a.shape[1]))) for a in (v.by_kind(d[k], table) for k in ("deck", "opening_hand", "drawn")))
    y = v.baseline(d, np.ones(len(deck), bool), hand.sum(1))
    ho, dr = v.excess(hand, deck), v.excess(draw, deck - hand)
    out = []
    for keep in (np.ones(len(deck), bool), deck[:, lv.KINDS.index("fetch")] == 0):
        use = [k for k in range(1, len(lv.KINDS)) if hand[keep, k].sum() >= lv.FEW]
        e = lv.estimate(y[keep], ho[keep][:, use], dr[keep][:, use], deck[keep][:, use], hand[keep][:, use], draw[keep][:, use], d["draft"][keep])[use.index(1)]
        out.append((int(keep.sum()), e["value"], e["se"]))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--hands", required=True)
    ap.add_argument("--prep", required=True)
    ap.add_argument("sets", nargs="+")
    a = ap.parse_args()
    print("| set | all decks: games | dual, value a copy | no fetch: games | dual, value a copy |\n|---|---|---|---|---|", flush=True)
    rows = []
    for code in a.sets:
        r = one(code, a.hands, a.prep)
        rows.append(r)
        print(f"| {code} | " + " | ".join(f"{n:,} | {m:+.3f} ({s:.3f})" for n, m, s in r) + " |", flush=True)
    print("| mean | " + " | ".join(f" | {np.mean([r[i][1] for r in rows]):+.3f} ({np.sqrt(sum(r[i][2] ** 2 for r in rows)) / len(rows):.3f})" for i in (0, 1)) + " |")

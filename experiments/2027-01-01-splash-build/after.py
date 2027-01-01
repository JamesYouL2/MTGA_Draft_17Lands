"""Looked at after the verdicts (RESULTS.md, "Afterwards"): the break-even costs as deck score charges, and how many pools clear the bar.

    python after.py read/ datasets/
"""

import glob
import json
import os
import sys

import numpy as np

import break_even as B


def main(folder, datasets):
    rows, pools = [], {"app": 0, "player": 0}
    for path in sorted(glob.glob(os.path.join(folder, "**", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        sd = B.spread(os.path.join(datasets, f"{r['set']}.json.gz"))
        rows += [(r["set"], sd, x) for x in r["splashes"] if x["score"] is not None]
        for k in pools:
            pools[k] += r["pools"][k]
    get = lambda k: np.array([x[k] for _, _, x in rows])  # noqa: E731
    sets, size, fixers, sample = np.array([s for s, _, _ in rows]), get("size"), get("fixers"), get("sample")
    gain, usual = get("gain") * np.array([s for _, s, _ in rows]), np.mean(list({s: sd for s, sd, _ in rows}.values()))
    c, n = np.array([B.cell(s, f) for s, f in zip(size, fixers)]), len(B.SIZES) * len(B.FIXING)
    b, _ = B.fit(gain, get("score"), c, sets, n)
    print("the whole deck score asks, GIH WR in all:", {B.label(k): round(float(b[1 + k] / b[0]), 1) for k in range(n)})
    for name, y in (("names", get("names")), ("luck at 0.7", get("luck") - 0.3 * get("stranded"))):
        b, _ = B.fit(gain, y, c, sets, n)
        need = b[1:] / b[0]
        x = np.column_stack([np.ones(len(c)), size, np.maximum(0, 2 - fixers)])
        charge = np.linalg.lstsq(x, need[c] / usual * B.PER_SD, rcond=None)[0]
        print(f"{name}: charges that ask the same: splash {charge[0]:.2f}, a card {charge[1]:.2f}, a missing fixer {charge[2]:.2f}")
        for who in pools:
            for k in B.SIZES:
                at = (sample == who) & (size == k)
                ok, now = at & (gain > need[c]), at & (get("score") > 0)
                print(f"  {who}'s pools, {k}: {ok.sum() / pools[who]:.1%} clear the bar, names {get('names')[ok].mean():+.2f}, luck"
                      f" {get('luck')[ok].mean():+.2f}; the deck score wants {now.sum() / pools[who]:.1%}")


if __name__ == "__main__":
    main(*sys.argv[1:])

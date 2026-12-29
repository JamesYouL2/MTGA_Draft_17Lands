"""Is it staying in the colors that pays, or being the kind of drafter who does?

    python lean_check.py SET.npz dataset.json.gz out.json

Repeats the staying-in readings with the drafter's habit so far held equal: how much more often than others they
stayed in at the same gaps on every earlier pick. Also a placebo: the choice can't change the pack opened later.
"""

import json
import sys

import numpy as np

import common as C

WHEN = {"P1 4-6": (3, 6), "P1 7-10": (6, 10), "P2 1-4": (15, 19), "P2 5-9": (19, 24)}


def main(path, dataset, dest):
    d = C.load(path, dataset)
    out = {}
    for h in (0, 1):
        at = np.flatnonzero(d["ok"] & (d["half"] == h))
        res, w = C.noise_cut(d, at)
        pool, _ = C.pools(d, at)
        q, col, sp = d["q"][h], d["col"], d["spell"]
        n = len(at)
        packs, picks = d["packs"][at].reshape(n, 45, 16), d["picks"][at].reshape(n, 45)
        ln, _ = C.lane(pool)
        ln &= pool > 0
        s = d["skill"][at] * 100 - 55
        habit, seen = np.zeros(n), np.zeros(n)
        later = packs[:, 30]
        best_later = np.where((later > 0) & sp[later], q[later], -99).max(1)
        rows = {k: [] for k in WHEN}
        for p in range(1, 24):
            pk, t, l = packs[:, p], picks[:, p], ln[:, p]
            any_ = col[pk].any(-1)
            ins = ~(col[pk] & ~l[:, None]).any(-1) & any_
            qq = np.where((pk > 0) & sp[pk], q[pk], -99)
            a, b = np.where(ins, qq, -99).max(1), np.where(~ins & any_, qq, -99).max(1)
            f = (a > -50) & (b > -50) & sp[t] & col[t].any(1) & (np.abs(b - a) < 8)
            tin = ~(col[t] & ~l).any(1) & col[t].any(1)
            gap = b - a
            for k, (x, y) in WHEN.items():
                if x <= p < y:
                    i = np.flatnonzero(f)
                    po = pool[i, p]
                    conc = np.sort(po, 1)[:, ::-1][:, :2].sum(1) / np.maximum(1e-6, po.sum(1))
                    rows[k].append(np.column_stack([i, np.full(len(i), p), gap[i], np.maximum(a, b)[i], tin[i], conc, po.sum(1) / p,
                                                    (habit / np.maximum(1, seen))[i], a[i]]))
            cell = np.clip(np.floor(gap), -8, 8).astype(int) + 8
            m = np.bincount(cell[f], tin[f], 17) / np.maximum(1, np.bincount(cell[f], minlength=17))
            habit[f] += tin[f] - m[cell[f]]
            seen[f] += 1
        for k, r in rows.items():
            g = np.concatenate(r)
            i, gap, tin = g[:, 0].astype(int), g[:, 2], g[:, 4]
            fx = g[:, 1] * 100 + np.floor(gap)
            base = [g[:, 3], g[:, 5], g[:, 6], s[i], s[i] ** 2]
            for lo, hi in ((-8, 8), (1, 3), (3, 5), (5, 8)):
                v = (gap >= lo) & (gap < hi)
                for name, more in (("", []), (", habit held equal", [g[:, 7]])):
                    b1, s1 = C.fit(res[i[v]], [tin[v]] + [c[v] for c in base + more], w[i[v]], fx[v])
                    out.setdefault(f"{k}: staying in, outsider {lo} to {hi} better{name}, win", [None, None])[h] = [float(b1[0]), float(s1[0])]
            v = best_later[i] > -50
            b1, s1 = C.fit(best_later[i[v]], [tin[v]] + [c[v] for c in base], w[i[v]], fx[v])
            out.setdefault(f"{k}: placebo, best card in the P3 first pack, win", [None, None])[h] = [float(b1[0]), float(s1[0])]
    json.dump(out, open(dest, "w"))


if __name__ == "__main__":
    main(*sys.argv[1:4])

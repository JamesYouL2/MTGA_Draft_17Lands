"""The advisor and strong players on the same packs: who stays in the colors taken so far?

    python robot.py SET.npz dataset.json.gz out.json scan-main-*.json

The scans name the advisor's top card for picks 1 to 9 of 300 strong drafts. A draft is found in the arrays by its picks.
"""

import json
import sys

import numpy as np

import common as C


def main(path, dataset, dest, scans):
    d = C.load(path, dataset)
    names = {n: i for i, n in enumerate(d["names"])}
    front = {}
    for n, i in names.items():
        front.setdefault(n.split(" // ")[0], i)
    look = lambda n: names.get(n, front.get(n.split(" // ")[0], 0))  # noqa: E731
    rows = [r for p in scans for r in json.load(open(p))["rows"]]
    by = {}
    for r in rows:
        by.setdefault(r[0], []).append(r)
    flat = d["picks"].reshape(len(d["picks"]), 45)
    cand = np.flatnonzero(d["strong"])
    found, spots = [], []
    for i, rs in by.items():
        t = [((r[1] - 1) * 15 + r[2] - 1, look(r[3])) for r in rs]
        t = [x for x in t if x[1]]
        ok = cand
        for p, c in t:
            ok = ok[flat[ok, p] == c]
        if len(ok) == 1:
            found.append(ok[0])
            spots += [(len(found) - 1, (r[1] - 1) * 15 + r[2] - 1, look(r[3]), look(r[4])) for r in rs]
    at = np.array(found)
    s = np.array(spots)
    s = s[(s[:, 2] > 0) & (s[:, 3] > 0)]
    k, p, took, top = s.T
    pool, _ = C.pools(d, at)
    ln, _ = C.lane(pool)
    ln &= pool > 0
    l = ln[k, p]
    q = d["q"][d["half"][at][k][:, None], (pk := d["packs"][at].reshape(len(at), 45, 16)[k, p])]
    q = np.where((pk > 0) & d["spell"][pk], q, -99)
    col = d["col"][pk]
    any_ = col.any(-1)
    ins = ~(col & ~l[:, None]).any(-1) & any_
    a, b = np.where(ins, q, -99).max(1), np.where(~ins & any_, q, -99).max(1)
    gap = b - a
    f = (a > -50) & (b > -50)
    inside = lambda c: ~(d["col"][c] & ~l).any(1) & d["col"][c].any(1)  # noqa: E731
    pt, ct = inside(took), inside(top)
    qual = lambda c: d["q"][d["half"][at][k], c]  # noqa: E731
    best = q.max(1)
    out = {"drafts asked": len(by), "drafts found": len(at), "agree": float((took == top).mean())}
    from analyze import STAGES
    for n, (x, y) in STAGES.items():
        if d["no_first"] and x < 3:
            continue
        v = f & (p >= x) & (p < y)
        for who, z, c in (("player", pt, took), ("advisor", ct, top)):
            use = v & d["spell"][c] & d["col"][c].any(1)
            out[f"{n}: {who} stays in"] = float(z[use].mean())
            for lo, hi in ((-1, 1), (1, 3), (3, 5), (5, 8)):
                g = use & (gap >= lo) & (gap < hi)
                out[f"{n}: {who} leaves a draft, outsider {lo} to {hi} better"] = float((~z[g]).sum() / len(at))
                if g.sum() > 15:
                    out[f"{n}: {who} stays in, outsider {lo} to {hi} better"] = float(z[g].mean())
            out[f"{n}: {who} gives up in win rate"] = float((best - qual(c))[v & d["spell"][c]].mean())
        out[f"{n}: agree"] = float((took == top)[(p >= x) & (p < y)].mean())
    # first pack of rounds 2 and 3 with a bomb outside the colors
    bm = d["bomb_at"]
    cut = np.array(bm)[d["half"][at][k]][:, None]
    off = (q >= cut) & (col.sum(-1) == 1) & ~ins
    on = (q >= cut) & ins
    for r in (1, 2):
        v = (p == 15 * r) & off.any(1) & ~on.any(1)
        isb = lambda c: (qual(c) >= cut[:, 0]) & d["spell"][c]  # noqa: E731
        out[f"p{r+1} off-color bomb, n"] = int(v.sum())
        out[f"p{r+1} off-color bomb, player takes"] = float(isb(took)[v].sum())
        out[f"p{r+1} off-color bomb, advisor takes"] = float(isb(top)[v].sum())
    json.dump(out, open(dest, "w"))


if __name__ == "__main__":
    main(*sys.argv[1:4], sys.argv[4:])

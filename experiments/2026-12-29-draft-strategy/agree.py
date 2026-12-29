"""How often would two strong players take the same card from the same spot?

    python agree.py SET.npz dataset.json.gz out.json [scan files of the advisor's top card]

A choice model fit on strong drafts: each card has a pull of its own, plus a pull for matching the colors
taken so far, which grows over the draft. Two players who follow it agree with chance sum(p^2). Tested on
drafts it was not fit on.
"""

import json
import sys

import numpy as np
from scipy.optimize import minimize

import common as C

STAGE = np.array([0] + [1] * 3 + [2] * 5 + [3] * 6 + [4] * 15 + [5] * 15)
MOST = 6000


def spots(d, at):
    pool, _ = C.pools(d, at)
    share = pool / np.maximum(1e-6, pool.sum(-1, keepdims=True))
    ln, _ = C.lane(pool)
    ln &= pool > 0
    use = [p for p in range(45) if p % 15 < 9]
    pk = d["packs"][at].reshape(len(at), 45, 16)[:, use]
    t = d["picks"][at].reshape(len(at), 45)[:, use]
    cc = d["col"][pk]
    nc = cc.sum(-1)
    match = np.where(cc, share[:, use][:, :, None], 1).min(-1) * (nc > 0)
    inside = ~(cc & ~ln[:, use][:, :, None]).any(-1) & (nc > 0)
    st = np.broadcast_to(STAGE[use][None], t.shape)
    where = np.broadcast_to(np.array(use)[None], t.shape)
    ok = ((pk == t[..., None]).sum(-1) >= 1) & ((pk > 0).sum(-1) >= 2)
    who = np.broadcast_to(at[:, None], t.shape)
    return pk[ok].astype(int), t[ok].astype(int), match[ok], inside[ok], nc[ok], st[ok], where[ok], who[ok]


def score(b, n, s):
    pk, _, match, inside, nc, st, _, _ = s
    k = b[n:].reshape(4, 6)
    u = b[pk] + k[0][st][:, None] * match + k[1][st][:, None] * inside + k[2][st][:, None] * (nc == 0) + k[3][st][:, None] * (nc > 1)
    u = np.where(pk > 0, u, -1e9)
    u -= u.max(1, keepdims=True)
    e = np.exp(u)
    return e / e.sum(1, keepdims=True)


def fit(n, s):
    pk, t, match, inside, nc, st, _, _ = s
    y = pk == t[:, None]
    y = y / y.sum(1, keepdims=True)
    f = [match, inside.astype(float), (nc == 0).astype(float), (nc > 1).astype(float)]

    def loss(b):
        p = score(b, n, s)
        r = (p - y) * (pk > 0)
        g = np.zeros_like(b)
        g[:n] = np.bincount(pk.ravel(), r.ravel(), n)
        g[0] = 0
        for i, x in enumerate(f):
            g[n + 6 * i : n + 6 * i + 6] = np.bincount(st, (r * x).sum(1), 6)
        ll = -np.log(np.maximum(1e-12, (p * y).sum(1))).sum()
        return (ll + 0.05 * (b @ b)) / len(t), (g + 0.1 * b) / len(t)

    return minimize(loss, np.zeros(n + 24), jac=True, method="L-BFGS-B", options={"maxiter": 150}).x


def main(path, dataset, dest):
    d = C.load(path, dataset)
    at = np.flatnonzero(d["ok"] & d["strong"])
    at = np.random.default_rng(0).permutation(at)[:MOST]
    cut = len(at) * 2 // 3
    n = len(d["names"])
    b = fit(n, spots(d, at[:cut]))
    s = spots(d, at[cut:])
    p = score(b, n, s)
    pk, t, _, inside, nc, st, where, who = s
    q = d["q"][d["half"][who][:, None], pk]
    q = np.where((pk > 0) & d["spell"][pk], q, -99)
    agree, best = (p * p).sum(1), p.max(1)
    right = pk[np.arange(len(t)), p.argmax(1)] == t
    out = {"picks": len(t), "agree": agree.mean(), "model right": right.mean(), "model expects right": best.mean()}
    for w in np.unique(where):
        out[f"pick {w//15+1}-{w%15+1:02d}"] = agree[where == w].mean()
    top = q.argmax(1)
    r = np.arange(len(t))
    out["take the highest win rate"] = (pk[r, top] == t).mean()
    srt = np.sort(q, 1)[:, ::-1]
    lead = srt[:, 0] - srt[:, 1]
    late = where >= 4
    ins = np.where(inside, q, -99).max(1)
    outq = np.where(~inside & (nc > 0), q, -99).max(1)
    gap = outq - ins
    both = late & (ins > -50) & (outq > -50)
    for name, f in {
        "best card clearly ahead (3+ points)": lead >= 3, "best two within 1 point": lead < 1,
        "off-color card 3+ better": both & (gap >= 3), "off-color card 1-3 better": both & (gap >= 1) & (gap < 3), "level": both & (abs(gap) < 1),
        "in-color card 3+ better": both & (gap <= -3),
        "a rare is the best card": d["rare"][pk[r, top]] == 2, "a common is the best card": d["rare"][pk[r, top]] == 0,
        "a land was taken": d["land"][t]}.items():
        if f.sum() > 200:
            out["spot: " + name] = agree[f].mean()
            out["share: " + name] = f.mean()
            out["real top choice taken: " + name] = right[f].mean()
    json.dump({k: float(v) for k, v in out.items()}, open(dest, "w"))


if __name__ == "__main__":
    main(*sys.argv[1:4])

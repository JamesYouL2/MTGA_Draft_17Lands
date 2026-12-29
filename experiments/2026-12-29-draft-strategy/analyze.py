"""One set's readings, for the two halves of its drafts: {name: [[value, se], [value, se]]}.

    python analyze.py SET.npz dataset.json.gz out.json
"""

import json
import sys

import numpy as np

import common as C


def put(out, name, h, value, se=0.0):
    if not np.isfinite(value) or not np.isfinite(se):
        return
    out.setdefault(name, [None, None])[h] = [float(value), float(se)]


def rate(out, name, h, flags):
    flags = np.asarray(flags)
    if len(flags) >= 30:
        put(out, name, h, flags.mean(), flags.std() / len(flags) ** 0.5)


def open_bomb(d, at, h, out, res, w, pool, main):
    """A bomb in the first pack of a round: does it get taken, played, does it change the colors, does it win?"""
    q, col, sp = d["q"][h], d["col"], d["spell"]
    bomb = sp & (q >= d["bomb_at"][h])
    known = main.sum(1) == 2
    for r in (0, 1, 2):
        pack = d["packs"][at, r, 0]
        seen = (pack > 0).sum(1) >= 10
        t = d["picks"][at, r, 0]
        b = bomb[pack]
        has = b.any(1)
        if r == 0:
            u = seen & (t > 0)
            x = [has[u]]
            b1, s1 = C.fit(res[u], x, w[u])
            put(out, "p1 bomb: win", h, b1[0], s1[0])
            rate(out, "p1 bomb: taken", h, bomb[t[u & has]])
            rate(out, "p1 bomb: played if taken", h, (d["deck"][at, t] > 0)[u & bomb[t] & known])
            continue
        ln, o = C.lane(pool[:, 15 * r])
        cc = col[pack]
        nc = cc.sum(-1)
        inside = b & ~(cc & ~ln[:, None]).any(-1)
        touch = b & ~inside & (nc == 1)            # one color, outside the pair
        half_in = b & ~inside & (nc >= 2)          # gold, not castable in the pair
        on, off = inside.any(1), touch.any(1) & ~inside.any(1)
        rest = has & ~on & ~off
        pair = o[:, 0] * 5 + o[:, 1]
        u = seen & (t > 0)
        b1, s1 = C.fit(res[u], [on[u], off[u], rest[u]], w[u], pair[u])
        for k, n in enumerate(("on", "off", "gold")):
            put(out, f"p{r+1} bomb {n}: win", h, b1[k], s1[k])
        put(out, f"p{r+1} bomb on less off: win", h, b1[0] - b1[1], np.hypot(s1[0], s1[1]))
        same = (main == ln).all(1)
        for n, f in (("on", on), ("off", off), ("none", ~has)):
            f = f & u & known
            rate(out, f"p{r+1} bomb {n}: share of drafts", h, f[u & known])
            if n != "none":
                bt = bomb[t] & f
                rate(out, f"p{r+1} bomb {n}: taken", h, bt[f])
                rate(out, f"p{r+1} bomb {n}: played", h, (bt & (d["deck"][at, t] > 0))[f])
                rate(out, f"p{r+1} bomb {n}: main color of the deck", h, (bt & ~(col[t] & ~main).any(1))[f])
                rate(out, f"p{r+1} bomb {n}: taken, strong", h, bt[f & d["strong"][at]])
                rate(out, f"p{r+1} bomb {n}: main color, strong", h, (bt & ~(col[t] & ~main).any(1))[f & d["strong"][at]])
            rate(out, f"p{r+1} bomb {n}: colors changed", h, ~same[f])
        # wins a bomb adds for each time it was played because it was opened
        for k, (n, f) in enumerate((("on", on), ("off", off))):
            pl = (bomb[t] & (d["deck"][at, t] > 0)).astype(float)
            b2, _ = C.fit(pl[u], [on[u], off[u], rest[u]], w[u], pair[u])
            put(out, f"p{r+1} bomb {n}: win for each one played", h, b1[k] / b2[k], s1[k] / abs(b2[k]))
        # off-color bomb opened: took it against passed it, pool held equal
        po = pool[:, 15 * r]
        tot = po.sum(1)
        srt = np.sort(po, 1)[:, ::-1]
        s = d["skill"][at] * 100 - 55
        v = u & off
        ctl = [tot, srt[:, 0] / np.maximum(1e-6, tot), srt[:, 1] / np.maximum(1e-6, tot), s, s * s]
        b2, s2 = C.fit(res[v], [bomb[t][v]] + [c[v] for c in ctl], w[v], pair[v])
        put(out, f"p{r+1} bomb off: took it, less passed: win", h, b2[0], s2[0])
        # one main color or two: how lopsided the pool is, second color over first
        p = pool[:, 15 * r]
        top = np.sort(p, 1)[:, ::-1]
        two = top[:, 1] / np.maximum(1e-6, top[:, 0])
        third = top[:, 2] / np.maximum(1e-6, top[:, 1])
        cut = np.quantile(two[u], [1 / 3, 2 / 3])
        for n, f in (("one main color", two <= cut[0]), ("even two", two >= cut[1])):
            v = u & f
            b1, s1 = C.fit(res[v], [on[v], off[v], rest[v]], w[v], pair[v])
            put(out, f"p{r+1} {n}, bomb off: win", h, b1[1], s1[1])
            put(out, f"p{r+1} {n}, any bomb: win", h, *[z[0] for z in C.fit(res[v], [has[v]], w[v], pair[v])])
            rate(out, f"p{r+1} {n}, bomb off: main color", h, (bomb[t] & ~(col[t] & ~main).any(1))[v & off & known])
            rate(out, f"p{r+1} {n}: colors changed", h, ~same[v & known])
        # paid off overall? held equal: total quality of the pool so far and of its best card
        pk = d["picks"][at, :r].reshape(len(at), -1)
        qq = np.where((pk > 0) & sp[pk], q[pk], -5)
        good, best = np.sort(qq, 1)[:, ::-1][:, :6 * r].sum(1), qq.max(1)
        z = lambda x: (x - x[u].mean()) / x[u].std()  # noqa: E731
        b1, s1 = C.fit(res[u], [z(two)[u], z(third)[u], z(good)[u], z(best)[u]], w[u], pair[u])
        put(out, f"p{r+1} second color as deep as first (per SD): win", h, b1[0], s1[0])
        put(out, f"p{r+1} third color as deep as second (per SD): win", h, b1[1], s1[1])


STAGES = {"P1 2-3": (1, 3), "P1 4-6": (3, 6), "P1 7-10": (6, 10), "P2 1-4": (15, 19), "P2 5-9": (19, 24), "P3 1-4": (30, 34), "P3 5-9": (34, 39)}


def lean(d, at, h, out, res, w, pool):
    """Best card inside the lane against the best outside, and how the draft went after each choice."""
    q, col, sp = d["q"][h], d["col"], d["spell"]
    n = len(at)
    packs = d["packs"][at].reshape(n, 45, 16)
    picks = d["picks"][at].reshape(n, 45)
    ln, _ = C.lane(pool)
    ln &= pool > 0
    strong = d["strong"][at]
    for name, (a, b) in STAGES.items():
        if d["no_first"] and a < 3:
            continue
        got = []
        for p in range(a, b):
            pk, t = packs[:, p], picks[:, p]
            l = ln[:, p]
            inside = ~(col[pk] & ~l[:, None]).any(-1) & col[pk].any(-1)
            qq = np.where((pk > 0) & sp[pk], q[pk], -99)
            i, o = np.where(inside, qq, -99).max(1), np.where(~inside & col[pk].any(-1), qq, -99).max(1)
            tin = ~(col[t] & ~l).any(1) & col[t].any(1)
            f = (i > -50) & (o > -50) & sp[t] & col[t].any(1)
            po = pool[:, p]
            conc = np.sort(po, 1)[:, ::-1][:, :2].sum(1) / np.maximum(1e-6, po.sum(1))
            got.append(np.column_stack([np.flatnonzero(f), np.full(f.sum(), p), (o - i)[f], np.maximum(o, i)[f], tin[f], conc[f], po.sum(1)[f] / max(1, p)]))
        g = np.concatenate(got)
        k, gap, best, tin = g[:, 0].astype(int), g[:, 2], g[:, 3], g[:, 4]
        for who, f in (("all", np.ones(len(k), bool)), ("strong", strong[k])):
            for lo, hi in ((-1, 1), (1, 3), (3, 5), (5, 8)):
                rate(out, f"{name}: stays in when the outsider is {lo} to {hi} better, {who}", h, tin[f & (gap >= lo) & (gap < hi)])
            # the gap at which half stay: logistic in gap
            x = np.column_stack([np.ones(f.sum()), np.clip(gap[f], -8, 8)])
            c = np.zeros(2)
            for _ in range(12):
                m = 1 / (1 + np.exp(-x @ c))
                c += np.linalg.solve(x.T @ (x * (m * (1 - m))[:, None]) + 1e-6 * np.eye(2), x.T @ (tin[f] - m))
            put(out, f"{name}: gap where half leave, {who}", h, -c[0] / c[1])
        # matched: same pick, same gap (1 point), same drafter record (res), with the rest held equal
        f = np.abs(gap) < 8
        k, gap, best, tin, conc, qual, p = k[f], gap[f], best[f], tin[f], g[f, 5], g[f, 6], g[f, 1]
        fx = p * 100 + np.floor(gap)
        s = (d["skill"][at][k] * 100 - 55)
        ctrl = [best, conc, qual, s, s * s]
        b1, s1 = C.fit(res[k], [tin] + ctrl, w[k], fx)
        put(out, f"{name}: staying in, win", h, b1[0], s1[0])
        b1, s1 = C.fit(res[k], [tin, tin * gap] + ctrl, w[k], fx)
        put(out, f"{name}: staying in at no gap, win", h, b1[0], s1[0])
        put(out, f"{name}: staying in, each point of gap, win", h, b1[1], s1[1])
        for lo, hi in ((-1, 1), (1, 3), (3, 5), (5, 8)):
            v = (gap >= lo) & (gap < hi)
            b1, s1 = C.fit(res[k[v]], [tin[v]] + [c[v] for c in ctrl], w[k[v]], fx[v])
            put(out, f"{name}: staying in when the outsider is {lo} to {hi} better, win", h, b1[0], s1[0])
        v = strong[k]
        b1, s1 = C.fit(res[k[v]], [tin[v]] + [c[v] for c in ctrl], w[k[v]], fx[v])
        put(out, f"{name}: staying in, strong, win", h, b1[0], s1[0])


def commit(d, at, h, out, res, w, pool, end, main):
    """When the lane first becomes the deck's colors for good, and how often it moves late."""
    known = main.sum(1) == 2
    ln, _ = C.lane(np.concatenate([pool, end[:, None]], 1))
    same = (ln == main[:, None]).all(2)                         # before each pick, and at the end
    shared = (ln & main[:, None]).sum(2)
    last_wrong = np.where(~same, np.arange(46), -1).max(1)
    settle = last_wrong + 1
    strong = d["strong"][at] & known
    for who, u in (("all", known), ("strong", strong)):
        for n, p in (("after 5 picks", 5), ("after pack 1", 15), ("P2 pick 5", 19), ("after pack 2", 30), ("P3 pick 5", 34)):
            rate(out, f"pair {n} is the final pair, {who}", h, same[u, p])
            rate(out, f"pair {n}: one color changed, {who}", h, shared[u, p] == 1)
            rate(out, f"pair {n}: both changed, {who}", h, shared[u, p] == 0)
        top = np.argmax(np.concatenate([pool, end[:, None]], 1), 2)
        for n, p in (("pick 1", 1), ("5 picks", 5), ("pack 1", 15), ("pack 2", 30)):
            rate(out, f"top color after {n} is in the deck, {who}", h, main[u, top[u, p]] if p > 1 or not d["no_first"] else [])
        for k in range(6):
            t = d["picks"][at, 0, k]
            f = u & d["spell"][t]
            rate(out, f"P1 pick {k+1} is in the deck, {who}", h, (d["deck"][at, t] > 0)[f])
    # wins by when the colors settled, with the quality of the first five picks held equal
    q = d["q"][h]
    if d["no_first"]:
        return
    f5 = d["picks"][at, 0, :5]
    early = np.where(d["spell"][f5], q[f5], -3).mean(1)
    open5 = np.where(d["spell"][d["packs"][at, 0, :5]], q[d["packs"][at, 0, :5]], -9).max(2).mean(1)
    bins = [(0, 6, "by pick 5"), (6, 11, "picks 6-10"), (11, 16, "picks 11-15"), (16, 21, "early pack 2"), (21, 31, "late pack 2"), (31, 47, "pack 3 or never")]
    u = known
    x = [((settle >= a) & (settle < b))[u] for a, b, _ in bins]
    b1, s1 = C.fit(res[u], x[:2] + x[3:] + [early[u], open5[u]], w[u])
    names = [b[2] for b in bins]
    for i, n in enumerate(names):
        rate(out, f"settled {n}: share", h, x[i])
        rate(out, f"settled {n}: share, strong", h, ((settle >= bins[i][0]) & (settle < bins[i][1]))[strong])
    for n, v, s in zip(names[:2] + names[3:], b1, s1):
        put(out, f"settled {n}, less picks 11-15: win", h, v, s)
    # how many colors are the first five picks
    c5 = d["col"][f5] & d["spell"][f5][..., None]
    in_top = np.sort(c5.sum(1), 1)[:, ::-1]
    nmax = in_top[:, 0]
    b1, s1 = C.fit(res[u], [(nmax == 3)[u], (nmax >= 4)[u], early[u], open5[u]], w[u])
    put(out, "first five: 3 of one color, less 2 or fewer: win", h, b1[0], s1[0])
    put(out, "first five: 4-5 of one color, less 2 or fewer: win", h, b1[1], s1[1])
    for n, f in (("2 or fewer", nmax <= 2), ("3", nmax == 3), ("4-5", nmax >= 4)):
        rate(out, f"first five: {n} of one color, share", h, f[u])


def decks(d, at, h, out, res, w):
    """Bombs or depth: what the final deck's best cards and its other cards are worth."""
    q, sp = d["q"][h], d["spell"]
    deck = d["deck"][at] * sp[None]
    n = deck.sum(1)
    f = (n >= 21) & (n <= 25)
    deck, r, ww = deck[f], res[f], w[f]
    bomb = q >= d["bomb_at"][h]
    nb = (deck * bomb).sum(1).astype(float)
    order = np.argsort(-np.where(sp, q, -99))
    cum = np.cumsum(deck[:, order], 1)
    prev = cum - deck[:, order]
    part = lambda a, b: (np.clip(cum, a, b) - np.clip(prev, a, b)) @ q[order] / (b - a)  # noqa: E731
    top3, mid, low = part(0, 3), part(3, 14), part(14, 21)
    rest = (deck * ~bomb) @ q / np.maximum(1, (deck * ~bomb).sum(1))
    b1, s1 = C.fit(r, [nb, rest], ww)
    put(out, "deck: one more bomb: win", h, b1[0], s1[0])
    put(out, "deck: other spells one point better on average: win", h, b1[1], s1[1])
    put(out, "deck: bombs, SD", h, nb.std())
    put(out, "deck: bombs, mean", h, nb.mean())
    put(out, "deck: others' quality, SD", h, rest.std())
    put(out, "deck: bombs, win points per SD", h, b1[0] * nb.std(), s1[0] * nb.std())
    put(out, "deck: others' quality, win points per SD", h, b1[1] * rest.std(), s1[1] * rest.std())
    b1, s1 = C.fit(r, [top3, mid, low], ww)
    for n2, v, s, x, k in zip(("best 3", "4th-14th", "15th-21st"), b1, s1, (top3, mid, low), (3, 11, 7)):
        put(out, f"deck: {n2} spells, win points per SD", h, v * x.std(), s * x.std())
        put(out, f"deck: {n2} spells, one card a point better: win", h, v / k, s / k)
    zr = (rest - rest.mean()) / rest.std()
    cells = {"no bombs, deep": (nb == 0) & (zr > 0.8), "3+ bombs, thin": (nb >= 3) & (zr < -0.8), "no bombs, average": (nb == 0) & (abs(zr) < 0.4), "1-2 bombs, average": (nb > 0) & (nb < 3) & (abs(zr) < 0.4), "3+ bombs, average": (nb >= 3) & (abs(zr) < 0.4), "3+ bombs, deep": (nb >= 3) & (zr > 0.8), "no bombs, thin": (nb == 0) & (zr < -0.8)}
    m = np.average(r, weights=ww)
    for k, c in cells.items():
        if c.sum() > 100:
            put(out, f"cell {k}: win over average", h, np.average(r[c], weights=ww[c]) - m, r[c].std() / c.sum() ** 0.5)
            put(out, f"cell {k}: share", h, c.mean())


def main(path, dataset, dest):
    d = C.load(path, dataset)
    out = {}
    for h in (0, 1):
        at = np.flatnonzero(d["ok"] & (d["half"] == h))
        res, w = C.noise_cut(d, at)
        pool, end = C.pools(d, at)
        mains = np.array([[c in m for c in C.COLORS] for m in d["main"][at]])
        put(out, "drafts", h, len(at))
        put(out, "strong drafts", h, d["strong"][at].sum())
        open_bomb(d, at, h, out, res, w, pool, mains)
        lean(d, at, h, out, res, w, pool)
        commit(d, at, h, out, res, w, pool, end, mains)
        decks(d, at, h, out, res, w)
    put(out, "unrated names", 0, d["unknown"].sum() - 1)
    put(out, "bomb line over the average card", 0, np.mean(d["bomb_at"]))
    json.dump(out, open(dest, "w"))


if __name__ == "__main__":
    main(*sys.argv[1:])

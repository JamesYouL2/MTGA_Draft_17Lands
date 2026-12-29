"""Strong players' picks against the grain, what others would take, and what it cost.

    python mistakes.py SET dataset.json.gz SET.npz out.json [more]

"more": only the checks added after the first readings. Fits are kept next to the output.
"""

import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-draft-strategy"))
import agree as M  # noqa: E402
import common as C  # noqa: E402

SURE, ODD, TRAIN = 0.5, 0.1, 7000
KINDS = ("took a land", "passed a land", "left the colors", "stayed in the colors", "same colors, rarer but worse",
         "same colors, worse", "same colors, level", "same colors, better")
WHEN = {"P1 1-3": (0, 3), "P1 4-9": (3, 9), "P2": (15, 24), "P3": (30, 39)}


def roles(names, dataset):
    """(creature, removal, trick, mana value) of each card."""
    by = {}
    for c in json.load(gzip.open(dataset))["card_ratings"].values():
        by.setdefault(c["name"], c)
        by.setdefault(c["name"].split(" // ")[0], c)
    out = np.zeros((len(names), 4))
    for i, n in enumerate(names):
        c = by.get(n) or by.get(n.split(" // ")[0])
        if c:
            out[i] = "Creature" in c["types"], "removal" in c["tags"], "combat_trick" in c["tags"], c["cmc"]
    return out


def fitted(n, d, train, dest, s, h):
    at = os.path.join(os.path.dirname(os.path.abspath(dest)), "..", "fits", f"{s}-{h}.npy")
    if not os.path.exists(at):
        os.makedirs(os.path.dirname(at), exist_ok=True)
        np.save(at, M.fit(n, M.spots(d, train)))
    return np.load(at)


def main(s, dataset, path, dest, more_only=False):
    d = C.load(path, dataset)
    n, col, land = len(d["names"]), d["col"], d["land"]
    role = roles(d["names"], dataset)
    fix = np.array(json.load(open(os.path.join(HERE, "correction.json")))["points"][s])
    kind_of = np.column_stack([col & (col.sum(1) == 1)[:, None], col.sum(1) > 1, d["rare"] == 1, d["rare"] == 2]).astype(float)
    strong = np.flatnonzero(d["ok"] & d["strong"])
    out, spots, examples = {"read": {}, "count": {}}, [], []
    for h in (0, 1):
        rng = np.random.default_rng(h)
        train = rng.permutation(strong[d["half"][strong] != h])[:TRAIN]
        at = strong[d["half"][strong] == h]
        b = fitted(n, d, train, dest, s, h)
        S = M.spots(d, at)
        p = M.score(b, n, S)
        pk, t, match, inside, nc, st, where, who = S
        r = np.arange(len(t))
        # copies of a card in a pack are one choice
        same = pk == t[:, None]
        pt = (p * same).sum(1)
        a = pk[r, p.argmax(1)]
        pa = (p * (pk == a[:, None])).sum(1)
        res = np.zeros(len(d["half"]))
        rs, ws = C.noise_cut(d, at)
        res[at] = rs
        W = np.zeros(len(res))
        W[at] = ws
        q = d["q"][h]
        ina = inside[r, p.argmax(1)] | (col[a].sum(1) == 0)
        intk = inside[r, same.argmax(1)] | (col[t].sum(1) == 0)
        gap = q[t] - q[a]
        gap2 = gap + (kind_of[t] - kind_of[a]) @ fix
        base = where >= 1  # no colors before the first pick
        k = np.select([land[t] & ~land[a], land[a] & ~land[t], base & ina & ~intk, base & ~ina & intk,
                       (d["rare"][t] > d["rare"][a]) & (gap < 0), gap <= -1, gap < 1], range(7), 7)
        k[land[t] & land[a]] = 6
        odd = (pa >= SURE) & (pt <= ODD) & (t != a)
        usual = (pa >= SURE) & (t == a)
        # against the grain so far in the draft, beyond what the model expects
        expect = np.where(pa >= SURE, (p * (p <= ODD)).sum(1), 0)
        o = np.lexsort((where, who))
        extra = (odd - expect)[o]
        cum = np.cumsum(extra) - extra
        first = np.r_[True, who[o][1:] != who[o][:-1]]
        start = np.maximum.accumulate(np.where(first, r, 0))
        habit = np.zeros(len(t))
        habit[o] = cum - cum[start]
        pool, _ = C.pools(d, at)
        ix = np.searchsorted(at, who)
        po = pool[ix, where]
        srt = np.sort(po, 1)[:, ::-1]
        qual = po.sum(1) / np.maximum(1, where)
        conc = srt[:, :2].sum(1) / np.maximum(1e-6, po.sum(1))
        qq = np.sort(np.where((pk > 0) & d["spell"][pk], q[pk], -8), 1)[:, ::-1]
        more = [q[a], qq[:, 0], qq[:, 1], qq[:, 2], qual, conc, habit, pa]
        fx = where * 20 + np.floor(pa * 10)
        nd = len(at)
        put = lambda name, v, e=0.0: out["read"].setdefault(name, [None, None]).__setitem__(h, [float(v), float(e)])  # noqa: E731
        later = d["packs"][at][:, 2, 0]
        later = np.where((later > 0) & d["spell"][later], q[later], -99).max(1)[ix]
        played = d["deck"][who, t] > 0
        put("all: drafts", nd)
        put("all: picks", len(t))
        put("all: picks where 50%+ would agree", (pa >= SURE).mean())
        put("all: model says", pa[pa >= SURE].mean())
        put("all: took it", (t == a)[pa >= SURE].mean())
        put("all: odd picks a draft", odd.sum() / nd)
        put("all: odd expected", expect.sum() / nd)

        def cost(name, f):
            put(f"{name}: a draft", f.sum() / nd)
            if f.sum() < 150:
                return
            u = f | usual
            v, e = C.fit(res[who[u]], [f[u]] + [m[u] for m in more], W[who[u]], fx[u])
            put(f"{name}: win", v[0], e[0])
            u &= (where < 30) & (later > -50)
            if (f & u).sum() > 150:
                v, e = C.fit(later[u], [f[u]] + [m[u] for m in more], W[who[u]], fx[u])
                put(f"{name}: placebo", v[0], e[0])
            put(f"{name}: played", played[f].mean())
            put(f"{name}: worse by GIH WR", -gap[f].mean())
            put(f"{name}: others would take", pa[f].mean())

        if more_only:
            # Two clear colors: they hold 85% of the pool's weight and the second has a quarter of it; from pack 1 pick 7 on.
            clear = (where >= 6) & (srt[:, 0] + srt[:, 1] >= 0.85 * po.sum(1)) & (srt[:, 1] >= 0.25 * po.sum(1))
            one_a, one_t = col[a].sum(1) == 1, col[t].sum(1) == 1
            sp = ~land[t] & ~land[a]
            base_usual = usual
            for w, (x, y) in {"": (0, 45), ", P1": (0, 15), ", P2": (15, 30), ", P3": (30, 45)}.items():
                z = clear & sp & (where >= x) & (where < y)
                usual = base_usual & z & one_a & ina
                cost(f"clear colors: left them{w}", odd & z & (k == 2) & one_a & one_t)
                usual = base_usual & z & one_a & ~ina
                cost(f"clear colors: stayed{w}", odd & z & (k == 3) & one_a)
                usual = base_usual & z & ina
                cost(f"clear colors: same colors, worse by 1+{w}", odd & z & (k >= 4) & (gap <= -1))
                cost(f"clear colors: same colors, level or better{w}", odd & z & (k >= 4) & (gap > -1))
            usual = base_usual
            for lo, hi in ((-99, -3), (-3, -1), (-1, 1), (1, 99)):
                cost(f"clear colors: left them, {lo} to {hi}", odd & clear & sp & (k == 2) & one_t & (gap >= lo) & (gap < hi))
            fits_in = intk & (col[t].sum(1) > 1)
            tl = odd & (k == 0)
            cost("took a land: a dual in both colors", tl & fits_in)
            cost("took a land: other colors", tl & ~fits_in & (col[t].sum(1) > 0))
            cost("took a land: colorless", tl & (col[t].sum(1) == 0))
            rarer = odd & sp & (d["rare"][t] == 2) & (d["rare"][a] < 2)
            cost("any colors: a rare over a better common or uncommon", rarer & (gap <= -1))
            cost("any colors: a rare over a level or worse one", rarer & (gap > -1))
            for i, name in enumerate(KINDS[:6]):
                f = odd & (k == i)
                for lab, m in (("ended in the deck", played), ("never played", ~played)):
                    cost(f"{name}, {lab}", f & m)
            continue
        cost("all", odd)
        cost("all, 70%+ would agree", odd & (pa >= 0.7))
        for w, (x, y) in WHEN.items():
            cost(f"all, {w}", odd & (where >= x) & (where < y))
        for i, name in enumerate(KINDS):
            f = odd & (k == i)
            cost(name, f)
            for w, (x, y) in WHEN.items():
                cost(f"{name}, {w}", f & (where >= x) & (where < y))
        put("the usual card: played", (d["deck"][who, a] > 0)[usual].mean())
        spell = ~land[t] & ~land[a]
        for g, label in ((gap, "GIH WR"), (gap2, "corrected GIH WR")):
            for lo, hi in ((-99, -5), (-5, -3), (-3, -1), (-1, 1), (1, 3), (3, 99)):
                cost(f"{label} {lo} to {hi}", odd & spell & (g >= lo) & (g < hi))
        for lo, hi in ((-99, -3), (-3, -1), (-1, 99)):
            z = spell & (gap >= lo) & (gap < hi)
            cost(f"left, {lo} to {hi}", odd & (k == 2) & z)
            cost(f"stayed, {lo} to {hi}", odd & (k == 3) & z)
        flat = odd & (k >= 4)
        ra, rt = role[a], role[t]
        for name, f in {
            "creature over removal": (rt[:, 0] == 1) & (rt[:, 1] == 0) & (ra[:, 1] == 1), "removal over a creature": (rt[:, 1] == 1) & (ra[:, 0] == 1) & (ra[:, 1] == 0),
            "trick over anything": (rt[:, 2] == 1) & (ra[:, 2] == 0), "costs 2+ more mana": rt[:, 3] - ra[:, 3] >= 2, "costs 2+ less mana": ra[:, 3] - rt[:, 3] >= 2,
            "a rare over a common or uncommon": (d["rare"][t] == 2) & (d["rare"][a] < 2), "passed a rare": (d["rare"][a] == 2) & (d["rare"][t] < 2),
            "a gold card": (col[t].sum(1) > 1) & (col[a].sum(1) == 1)}.items():
            cost(f"role: {name}", flat & f & spell)
        # one more odd pick, a draft
        for name, f in (("worse by 1+", odd & (gap <= -1)), ("not worse", odd & (gap > -1))):
            c = np.bincount(ix[f], minlength=nd)
            e0 = np.bincount(ix, expect, nd)
            v, e = C.fit(rs, [c, e0], ws)
            put(f"a draft: each odd pick {name}, win", v[0], e[0])
            put(f"a draft: share with none {name}", (c == 0).mean())
        # which cards, and examples
        f = odd & (gap <= -1)
        pairs, cnt = np.unique(np.column_stack([t[f], a[f]]), axis=0, return_counts=True)
        for i in np.argsort(-cnt)[:15]:
            out["count"].setdefault(f"{d['names'][pairs[i,0]]} over {d['names'][pairs[i,1]]}", []).append(int(cnt[i]))
        f = np.flatnonzero(odd & spell & (pa >= 0.8) & (pt <= 0.03) & (q[t] > -50) & (gap < -4))
        for i in f[np.argsort(gap[f])][:12]:
            w = who[i]
            examples.append({"set": s, "pack": int(where[i] // 15 + 1), "pick": int(where[i] % 15 + 1), "took": str(d["names"][t[i]]), "p took": float(pt[i]),
                             "usual": str(d["names"][a[i]]), "p usual": float(pa[i]), "gap": float(gap[i]), "kind": KINDS[k[i]], "played": bool(played[i]),
                             "rare": bool(d["rare"][t[i]] == 2), "record": f"{d['wins'][w]}-{d['losses'][w]}",
                             "pool": [str(d["names"][c]) for c in d["picks"][w].ravel()[: where[i]] if c],
                             "pack cards": [[str(d["names"][c]), round(float(x), 2)] for c, x in sorted(zip(pk[i], p[i]), key=lambda z: -z[1]) if c]})
    out["examples"] = examples
    with open(dest, "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(s, "drafts", [int(x[0]) for x in out["read"]["all: drafts"]])


if __name__ == "__main__":
    main(*sys.argv[1:5], more_only=len(sys.argv) > 5)

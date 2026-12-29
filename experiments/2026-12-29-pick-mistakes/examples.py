"""Real picks against the grain by players with two clear colors, where the usual card was in both sides' reach.

    python examples.py SET dataset.json.gz SET.npz out.json      (uses mistakes.py's kept fits; out.json only locates them)
"""

import sys

import numpy as np

from mistakes import C, M, TRAIN, fitted


def main(s, dataset, path, dest):
    d = C.load(path, dataset)
    N, col, q_all = d["names"], d["col"], d["q"]
    strong = np.flatnonzero(d["ok"] & d["strong"])
    h = 0
    train = np.random.default_rng(h).permutation(strong[d["half"][strong] != h])[:TRAIN]
    at = strong[d["half"][strong] == h]
    S = M.spots(d, at)
    p = M.score(fitted(len(N), d, train, dest, s, h), len(N), S)
    pk, t, _, inside, _, _, where, who = S
    r, q = np.arange(len(t)), q_all[h]
    j = p.argmax(1)
    a, pa, pt = pk[r, j], p.max(1), (p * (pk == t[:, None])).sum(1)
    po = C.pools(d, at)[0][np.searchsorted(at, who), where]
    srt = np.sort(po, 1)[:, ::-1]
    clear = (where >= 6) & (srt[:, :2].sum(1) >= 0.85 * po.sum(1)) & (srt[:, 1] >= 0.25 * po.sum(1))
    z = clear & d["spell"][t] & d["spell"][a] & inside[r, j] & (pa >= 0.8) & (pt <= 0.03) & (d["rare"][a] < 2)
    inn = inside[r, (pk == t[:, None]).argmax(1)]
    gap = q[t] - q[a]
    for name, f in {"weaker card, same colors": z & inn & (d["rare"][t] < 2), "left the colors": z & ~inn & col[t].any(1) & (d["rare"][t] < 2),
                    "a rare": z & (d["rare"][t] == 2)}.items():
        i = np.flatnonzero(f & (gap <= -3))
        for x in i[np.argsort(gap[i])][:3]:
            w = who[x]
            lane = "".join(np.array(list(C.COLORS))[np.argsort(-po[x])[:2]])
            print(f"{s} P{where[x]//15+1}p{where[x]%15+1} {name} | in {lane} | took {N[t[x]]} ({pt[x]:.1%}) not {N[a[x]]} ({pa[x]:.0%}) | {gap[x]:.1f} |"
                  f" {'played' if d['deck'][w, t[x]] else 'never played'} | {d['main'][w]} {d['wins'][w]}-{d['losses'][w]}")


if __name__ == "__main__":
    main(*sys.argv[1:5])

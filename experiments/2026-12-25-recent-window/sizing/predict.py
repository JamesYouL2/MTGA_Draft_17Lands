"""Sizing: how well does each window of days predict the games after it? One set's daily counts (pkl)."""
import pickle, sys, os
from datetime import date
import numpy as np
D = os.path.expanduser("~/.cache/early-ratings/"); s = sys.argv[1]
names, K, P = pickle.load(open(f"{D}{s}.pkl", "rb"))
g = {}
for (d, c), (n, w, k) in K.items(): g[d] = g.get(d, 0) + k
start = date.fromisoformat(min(d for d in g if g[d] >= 1000)); day = lambda d: (date.fromisoformat(d) - start).days + 1
def tot(a, b, col=None):
    n = np.zeros(len(names)); w = np.zeros(len(names))
    for (d, c), v in K.items():
        if a <= day(d) <= b and (col is None or c == col): n += v[0]; w += v[1]
    return n, w
def picks(a, b):
    q = {}
    for d, m in P.items():
        if a <= day(d) <= b:
            for c, (k, t) in m.items(): x = q.setdefault(c, [0, 0]); x[0] += k; x[1] += t
    return np.array([q[c][1] / q[c][0] if c in q and q[c][0] >= 50 else np.nan for c in names])
last = max(map(day, g)); print(s, "days", last)
for S in (21, 28, 35):
    N, W = tot(S + 1, 999); G = sum(v for d, v in g.items() if day(d) > S)
    if G < 8000: continue
    apick = picks(S + 1, 999)
    wins = {"all": 1, "14": S - 13, "21": S - 20, "28": S - 27, "no wk1": 8}
    ref = tot(1, S); ok = (N >= 300) & (tot(S - 13, S)[0] >= 500)
    p2 = W[ok] / N[ok]; nv = p2 * (1 - p2) / N[ok]; wt = N[ok]
    for name, a in wins.items():
        if a < 1 or (name not in ("all",) and a == 1): continue
        n, w = tot(a, S); p1 = w[ok] / n[ok]
        e = p1 - p2; e = e - np.average(e, weights=wt)             # only differences between cards matter
        mse = np.average(e**2, weights=wt) - np.average(nv, weights=wt); own = np.average(p1 * (1 - p1) / n[ok], weights=wt)
        m = ok & ~np.isnan(apick) & ~np.isnan(picks(a, S)); ae = picks(a, S)[m] - apick[m]
        print(f"  day {S} {name:7s} cards {ok.sum()} later games {G//1000}k  error^2 {mse*1e4:.3f} of it own noise {own*1e4:.3f} -> drift {(mse-own)*1e4:.3f} pts^2 | average pick rms {np.sqrt(np.mean(ae**2)):.3f}  mean {ae.mean():+.3f}")
    sd = np.sqrt(np.average((p2 - np.average(p2, weights=wt))**2, weights=wt) - np.average(nv, weights=wt)); print(f"  true spread of cards {100*sd:.2f} pts")

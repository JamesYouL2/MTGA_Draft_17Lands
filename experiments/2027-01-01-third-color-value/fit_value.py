"""Fit value.py on real drafts: in packs 2 and 3, a player of two colors takes the best card of the two or the best card that one more color casts.

    python fit_value.py table --src APP --npz KTK.npz --ratings ratings_a.json.gz ratings_b.json.gz --set KTK --out tables/KTK.npz
    python fit_value.py fit tables/*.npz --out values

What the draft won, less what the player's past win rate leads to expect, on the model's terms, with the cards held, the pack, the colors and the
player's own taste for such cards held equal within the set. Each set is then given the fit of the others."""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import value  # noqa: E402

COLORS, DRAFTS, FIRST = "WUBRG", 60_000, 10


def mask(colors):
    return sum(1 << COLORS.index(c) for c in colors)


def of(m):
    return [c for i, c in enumerate(COLORS) if m >> i & 1]


def cards(app, names):
    """The app's own view of every card, as arrays."""
    from src import constants
    from src.card_utils import overall_win_rate
    from src.mana_cost import off_color_requirements as off

    n = len(names)
    k = {"rate": np.zeros(n), "cast": np.zeros((n, 32), bool), "pips": np.zeros((n, 32), np.int8), "land": np.zeros(n, bool), "cols": np.zeros((n, 5), np.float32),
         "fix": np.zeros((n, 32, 5), bool), "good": np.zeros(n, bool)}
    for i, name in enumerate(names):
        c = (app.cards([name]) or [None])[0] if name else None
        if c is None:
            continue
        k["rate"][i], k["land"][i] = overall_win_rate(c), value.is_land(c)
        k["good"][i] = not k["land"][i] and value.playable(k["rate"][i], app.metrics)
        for x in c.get("colors", []):
            k["cols"][i, COLORS.index(x)] = 1
        for m in range(32):
            o = off(c, of(m))
            k["cast"][i, m], k["pips"][i, m] = not o, len(o)
            for j, x in enumerate(COLORS):
                k["fix"][i, m, j] = bool(m >> j & 1) and value.fixes(c, x, of(m))
    mean, sd = app.metrics.get_metrics("All Decks", constants.DATA_FIELD_GIHWR_ESTIMATE)
    w = np.maximum(0.2, 1 + 2 * (k["rate"] - mean) / sd)
    w[k["rate"] < mean - sd] = 0
    k["weight"] = (w[:, None] * k["cols"]).astype(np.float32)
    k["count"] = k["cols"] * ~k["land"][:, None]
    k["family"] = np.array([value.family_rate(app, of(m)) if m else 0.0 for m in range(32)])
    k["mean"] = mean
    return k


def top_two(weight, count, size):
    """The advisor's first two main colors, as masks, or 0 (engine._identify_main_colors)."""
    total = count.sum(1)
    lead = np.zeros_like(count, bool)
    o = np.argsort(-count, 1, kind="stable")[:, :2]
    np.put_along_axis(lead, o, True, 1)
    lead &= count > 0
    late = (size >= 15) & (total > 5)
    ok = np.where(late[:, None], lead | (count >= 0.15 * total[:, None]), weight >= 2.5)
    o = np.argsort(-weight, 1, kind="stable")
    ok = np.take_along_axis(ok, o, 1)
    rank = np.cumsum(ok, 1)
    m = ((1 << o) * (ok & (rank <= 2))).sum(1)
    return np.where(rank[:, -1] >= 2, m, 0)


def choices(P, K, half, k, t, third_pack):
    """One row a (draft, color) at pick t: the model's terms and the controls."""
    n, I = len(P), np.arange(len(P))
    H = half[:, None]
    pool, pack, took = P[:, :t], K[:, t], P[:, t]
    at = lambda name, ids: k[name][H if ids.ndim > 1 else half, ids]  # noqa: E731
    m2 = top_two(at("weight", pool).sum(1), at("count", pool).sum(1), (pool > 0).sum(1))
    real = (pack > 0) & ~at("land", pack) & (at("rate", pack) > 0)
    rate = at("rate", pack)
    mine = real & k["cast"][H, pack, m2[:, None]]
    ga = np.where(mine, rate, -1)
    A, best = pack[I, ga.argmax(1)], ga.max(1)
    good, rows = at("good", pool), []
    for c in range(5):
        m3 = m2 | 1 << c
        one = real & ~mine & k["cast"][H, pack, m3[:, None]]
        gx = np.where(one, rate, -1)
        X, other = pack[I, gx.argmax(1)], gx.max(1)
        q = np.flatnonzero((m2 > 0) & (m2 >> c & 1 == 0) & (best > 0) & (other - best >= 0) & ((took == X) | (took == A)))
        if not len(q):
            continue
        h, pq, g = half[q], pool[q], good[q]
        H2 = h[:, None]
        own = g & k["cast"][H2, pq, m2[q][:, None]]
        held = (g & ~own & k["cast"][H2, pq, m3[q][:, None]]).sum(1)
        fixers = k["fix"][H2, pq, m3[q][:, None], c].sum(1)
        pair, trio = k["family"][h, m2[q]], k["family"][h, m3[q]]
        mean = k["mean"][h]
        pips = k["pips"][h, X[q], m2[q]]
        quality = np.where(own, at("rate", pool)[q] - mean[:, None], 0).sum(1)
        terms = value.basis(other[q] - best[q], trio - pair, held, fixers, own.sum(1), third_pack, pips, clip=np.clip)
        rows.append(np.column_stack([q, t + 0 * q, c + 0 * q, m2[q], took[q] == X[q], best[q] - mean, quality, *[x + 0.0 * q for x in terms]]))
    return rows


KEYS = ("q", "t", "c", "m2", "take", "best", "quality", *value.NAMES)


def table(a):
    sys.path[:0] = [os.path.join(HERE, "..", "..", "Tools", x) for x in ("Experiments", "AdvisorReplay")] + [os.path.abspath(a.src)]
    import lab

    z = np.load(a.npz, allow_pickle=True)
    skill, games, half = z["skill"], z["games"], z["half"].astype(int)
    idx = np.flatnonzero((games > 0) & np.isfinite(skill))
    if len(idx) > DRAFTS:
        idx = np.sort(np.random.default_rng(0).choice(idx, DRAFTS, False))
    names = [str(x) for x in z["names"]]
    apps = [lab.App(p) for p in a.ratings]
    # A draft is rated by the games of the other half's drafts. Which file has those is read off the win rates.
    seen = np.array([[shown(app, n) for n in names] for app in apps])
    with np.errstate(invalid="ignore"):
        true = np.nan_to_num(100 * z["gih_w"] / z["gih_n"])
    has = (seen > 0).all(0) & (z["gih_n"] > 500).all(0)
    own = [int(np.argmin([np.abs(seen[f] - true[h])[has].mean() for f in (0, 1)])) for h in (0, 1)]
    if sorted(own) != [0, 1]:
        raise SystemExit("can't tell the halves apart")
    two = [cards(apps[1 - own[h]], names) for h in (0, 1)]
    k = {x: np.array([two[0][x], two[1][x]]) for x in two[0]}
    P, K = z["picks"][idx].reshape(len(idx), 45).astype(int), z["packs"][idx]
    K, half = K.reshape(len(idx), 45, -1), half[idx]
    y = 100 * z["gwon"][idx] / games[idx]
    past, level = skill[idx].astype(float), np.unique(z["ngames"][idx], return_inverse=True)[1]
    S = np.eye(level.max() + 1)[level]
    S = np.column_stack([S, S * (past - past.mean())[:, None]])
    S = S[:, np.abs(S).sum(0) > 0]
    y = y - S @ np.linalg.lstsq(S, y, rcond=None)[0]
    rows = [r for pack in (1, 2) for p in range(FIRST) for r in choices(P, K, half, k, 15 * pack + p, pack == 2)]
    R = np.concatenate(rows)
    d = {n: R[:, i] for i, n in enumerate(KEYS)}
    q = d["q"].astype(int)
    take, T = d["take"], np.column_stack([d[n] for n in value.NAMES])
    n = np.bincount(q)[q]
    taste = np.where(n > 1, (np.bincount(q, take)[q] - take) / np.maximum(n - 1, 1), take.mean())
    dummies = [np.eye(len(u))[v][:, 1:] for u, v in (np.unique(d[x], return_inverse=True) for x in ("m2", "c", "t"))]
    ctl = np.column_stack([T, d["best"], d["quality"], d["best"] * d["pack 3"], d["quality"] * d["pack 3"], taste, n == 1, *dummies, S[q]])
    X = take[:, None] * T
    both = np.column_stack([X, y[q]])
    both = both - ctl @ np.linalg.lstsq(ctl.T @ ctl + 1e-6 * np.eye(ctl.shape[1]), ctl.T @ both, rcond=None)[0]
    o = np.argsort(q, kind="stable")
    cut = np.flatnonzero(np.r_[True, np.diff(q[o]) > 0])
    Z, r = both[:, :-1][o], both[:, -1][o]
    p = Z.shape[1]
    # per draft: what the clustered standard errors of any coefficients need
    G = np.add.reduceat(np.column_stack([Z * r[:, None], (Z[:, :, None] * Z[:, None, :]).reshape(len(Z), -1)]), cut, 0)
    np.savez_compressed(a.out, A=Z.T @ Z, B=Z.T @ r, M=G.T @ G, p=p, n=len(R), takes=int(take.sum()), drafts=len(cut),
                        means=T.mean(0), shares=np.array([(T[:, i] > 0).mean() for i in range(p)]), set=a.set)
    print(a.set, len(R), "choices", f"{take.mean():.0%} took the third color")


def shown(app, name):
    c = (app.cards([name]) or [None])[0] if name else None
    return float(c["deck_colors"]["All Decks"].get("gihwr") or 0) if c else 0.0


def solve(tables, drop=()):
    """Coefficients and clustered SEs of the sets' pooled choices. drop: terms left out."""
    p = len(value.NAMES)
    keep = [i for i, n in enumerate(value.NAMES) if n not in drop]
    A, B, M = (sum(t[x] for t in tables) for x in "ABM")
    inv = np.linalg.inv(A[np.ix_(keep, keep)])
    b = np.zeros(p)
    b[keep] = inv @ B[keep]
    L = np.zeros((p + p * p, p))   # a draft's score is its Z'r less Z'Z b, a linear map of its row of G
    L[:p] = np.eye(p)
    for j in range(p):
        for i in range(p):
            L[p + i * p + j, i] = -b[j]
    V = inv @ (L.T @ M @ L)[np.ix_(keep, keep)] @ inv
    se = np.zeros(p)
    se[keep] = np.sqrt(np.diag(V))
    return b, se


def slope(t, b):
    """Points won for each point said, in a set the fit hasn't seen, and its SE."""
    p = len(b)
    d = b @ t["A"] @ b
    s = b @ t["B"] / d
    w = np.concatenate([b, -s * np.outer(b, b).ravel()])
    return float(s), float(np.sqrt(w @ t["M"] @ w) / d), p


def fit(a):
    tables = [dict(np.load(f, allow_pickle=True)) for f in a.tables]
    os.makedirs(a.out, exist_ok=True)
    print("| set | slope out of sample (SE) | choices |\n|---|---|---|")
    for t in tables:
        rest = [u for u in tables if u is not t]
        b, se = solve(rest)
        plain, _ = solve(rest, ("edge",))
        s = slope(t, b)
        with open(os.path.join(a.out, f"{t['set']}.json"), "w", encoding="utf-8") as f:
            json.dump({"by": dict(zip(value.NAMES, b.round(5).tolist())), "se": dict(zip(value.NAMES, se.round(5).tolist())),
                       "without the trio's rate": dict(zip(value.NAMES, plain.round(5).tolist())), "slope": s[:2], "slope without": slope(t, plain)[:2]}, f, indent=1)
        print(f"| {t['set']} | {s[0]:+.2f} ({s[1]:.2f}), without the trio's rate {slope(t, plain)[0]:+.2f} ({slope(t, plain)[1]:.2f}) | {int(t['n']):,} |")
    b, se = solve(tables)
    print("\n| term | points of game win rate (SE), all sets |\n|---|---|")
    for n, x, e in zip(value.NAMES, b, se):
        print(f"| {n} | {x:+.3f} ({e:.3f}) |")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="what", required=True)
    one = sub.add_parser("table")
    for x in ("--src", "--npz", "--set", "--out"):
        one.add_argument(x, required=True)
    one.add_argument("--ratings", nargs=2, required=True)
    two = sub.add_parser("fit")
    two.add_argument("tables", nargs="+")
    two.add_argument("--out", required=True)
    args = ap.parse_args()
    {"table": table, "fit": fit}[args.what](args)

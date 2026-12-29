"""One set: where the advisor and strong players differ, and what the luck of the draw says.

    python read_set.py --set NEO --games games.csv.gz --draft-dump draft.csv.gz --dataset dataset.json.gz \
        --main scans/main-*.json --lands scans/lands-*.json --out read/NEO.json

The advisor's ratings are from half 1 of the games (Tools/Experiments/ratings.py),
so the picks are judged by card values from half 2. A kind's gap between its value
and its GIH WR takes each from a different half, both ways, and averages.
"""

import argparse
import csv
import gzip
import json
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
for p in (HERE, os.path.join(HERE, "..", "Experiments")):
    sys.path.insert(0, p)
import luck  # noqa: E402
from groups import groups, is_land  # noqa: E402
from ratings import half  # noqa: E402

LAST_CARD = 0.55   # SDs of GIH WR below the mean a drafter's 23rd spell sits (exp/replacement-value)
ONE_SIDED, ENOUGH = 0.5, 20  # a card only one side likes: (advisor - players) / both, and picks by both
APP_ONLY, PLAYERS_ONLY = "the advisor takes, strong players pass", "strong players take, the advisor passes"


def maindeck_share(path, front):
    """{card: share of games it was in the deck, once taken in picks 1 to 9}."""
    import pyarrow as pa
    import pyarrow.csv as pc
    from pyarrow.compute import less

    cols = ["pick", "pick_number", "pick_maindeck_rate"]
    opts = pc.ConvertOptions(include_columns=cols, column_types={"pick": pa.string(), "pick_number": pa.float32(), "pick_maindeck_rate": pa.float32()})
    n, s = Counter(), Counter()
    with pc.open_csv(path, convert_options=opts, read_options=pc.ReadOptions(block_size=1 << 26)) as reader:
        for b in reader:
            t = pa.Table.from_batches([b])
            t = t.filter(less(t["pick_number"], 9)).group_by("pick").aggregate([("pick_maindeck_rate", "sum"), ("pick_maindeck_rate", "count")])
            for name, total, k in zip(*(t[c].to_pylist() for c in ("pick", "pick_maindeck_rate_sum", "pick_maindeck_rate_count"))):
                name = front.get(name, name)
                n[name] += k
                s[name] += total or 0
    return {c: s[c] / n[c] for c in n if n[c] >= 50}


def line(g, v, C):
    """Value against GIH WR: (intercept, slope, SD of cards about the line beyond chance)."""
    se2, tau2 = np.diag(C), 0.0
    for _ in range(50):
        w = 1 / (se2 + tau2)
        X = np.column_stack([np.ones(len(g)), g])
        a, b = np.linalg.solve(X.T @ (X * w[:, None]), X.T @ (w * v))
        r = v - a - b * g
        new = max(0.0, tau2 + ((w * r * r).sum() - (len(g) - 2)) / w.sum())
        if abs(new - tau2) < 1e-9:
            break
        tau2 = new
    return float(a), float(b), float(np.sqrt(tau2))


def gap(ix, g, v, C, fit):
    """[mean value of the cards ix over what their GIH WR says, SE]."""
    a, b, tau = fit
    w = 1 / (np.diag(C)[ix] + tau**2)
    c = np.zeros(len(v))
    c[ix] = w / w.sum()
    return [float(c @ (v - a - b * g)), float(np.sqrt(c @ C @ c + tau**2 * (c @ c)))]


def both(x, y):
    return [(x[0] + y[0]) / 2, float(np.hypot(x[1], y[1]) / 2)]


def picks(rows, drafts, kind, share, base, name_at, v, C, side=None, member=None):
    """[win-rate points a draft from taking the advisor's card, not the player's, SE], and picks a draft.
    side 4 or 3: only where the advisor's card (4) or the player's (3) is in member."""
    per = defaultdict(lambda: np.zeros(len(v) + 1))
    n = 0
    for r in rows:
        if r[5] == 0 or r[3] == r[4] or (side and r[side] not in member):
            continue
        n += 1
        for card, sign in ((r[4], 1), (r[3], -1)):
            j, m = name_at.get(card), share.get(card, share[None])
            # Thin cards count at what their GIH WR says (base), read ones at their value.
            if j is not None:
                per[r[0]][j] += sign * m
                per[r[0]][-1] -= sign * m * base[None]
            else:
                per[r[0]][-1] += sign * m * (base.get(card, base[None]) - base[None])
    M = np.array(list(per.values())) if per else np.zeros((1, len(v) + 1))
    c = M.sum(0) / drafts
    each = np.r_[M[:, :-1] @ v + M[:, -1], np.zeros(drafts - len(per))]
    return [float(c[:-1] @ v + c[-1]), float(np.sqrt(c[:-1] @ C @ c[:-1] + each.var() / drafts))], n / drafts


def scans(paths):
    rows, drafts = [], 0
    for p in paths:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        rows, drafts = rows + d["rows"], drafts + d["drafts"]
    return rows, drafts


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--set", "--games", "--draft-dump", "--dataset", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--main", nargs="+", required=True)
    ap.add_argument("--lands", nargs="*", default=[])
    ap.add_argument("--deal", action="store_true", help="Deal the wins at random first: every gap should read zero")
    a = ap.parse_args(argv)
    csv.field_size_limit(1 << 30)
    with gzip.open(a.dataset, "rt", encoding="utf-8") as f:
        cards = {c["name"]: c for c in json.load(f)["card_ratings"].values()}
    front = {}
    for n in cards:
        front.setdefault(n.split(" // ")[0], n)
        front.setdefault(n, n)
    spells = {f for f, n in front.items() if not is_land(cards[n])}
    d = luck.read_games(a.games, spells)
    d["names"] = [front[n] for n in d["names"]]
    if a.deal:
        d["won"] = np.random.default_rng(1).permutation(d["won"])
    ids, at = np.unique(d["draft"], return_inverse=True)
    halves, ok = np.array([half(i) for i in ids])[at], luck.usable(d)
    G, V = {}, {}
    for h in (1, 2):
        g, n = luck.gihwr(d, halves == h)
        G[h] = dict(zip(d["names"], g))
        V[h] = luck.values(d, ok & (halves == h))
        played = n
    rows, drafts = scans(a.main)
    app, players = Counter(r[4] for r in rows), Counter(r[3] for r in rows)
    lean = lambda c: (app[c] - players[c]) / max(1, app[c] + players[c]) if app[c] + players[c] >= ENOUGH else 0  # noqa: E731
    member = defaultdict(set)
    for n, c in cards.items():
        for k in groups(c):
            member[k].add(n)
        if not is_land(c) and abs(lean(n)) >= ONE_SIDED:
            member[APP_ONLY if lean(n) > 0 else PLAYERS_ONLY].add(n)
    share = maindeck_share(a.draft_dump, front)
    share[None] = float(np.mean(list(share.values())))

    fits, gaps, card_gaps = {}, defaultdict(list), defaultdict(list)
    for h in (1, 2):
        names, v, C = V[h]
        g = np.array([G[3 - h][n] for n in names])
        fits[h] = line(g, v, C)
        for k, m in member.items():
            ix = np.array([j for j, n in enumerate(names) if n in m], dtype=int)
            if len(ix):
                gaps[k].append(gap(ix, g, v, C, fits[h]) + [len(ix)])
        for j, n in enumerate(names):
            card_gaps[n].append([v[j], np.sqrt(C[j, j]), v[j] - fits[h][0] - fits[h][1] * g[j], g[j]])

    names, v, C = V[2]
    lo, slope, _ = fits[2]
    g1 = np.array([G[1][n] for n in d["names"]])
    mean = float((g1 * played).sum() / played.sum())
    last = lo + slope * (mean - LAST_CARD * float(np.sqrt(np.average((g1 - mean) ** 2, weights=played))))
    base = {n: lo + slope * x for n, x in G[1].items()}
    base[None] = last
    name_at = {n: j for j, n in enumerate(names)}
    lands = member["land"]
    spell_rows = [r for r in rows if r[3] not in lands and r[4] not in lands]
    out = {"set": a.set, "dealt": a.deal, "games": int(ok.sum()), "drafts": drafts, "picks": len(rows),
           "agree": sum(r[5] == 0 for r in rows) / len(rows), "slope": [fits[1][1], fits[2][1]], "tau": [fits[1][2], fits[2][2]],
           "sd_gihwr": float(np.sqrt(np.average((g1 - mean) ** 2, weights=played))), "last_card": last,
           "read_cards": len(names), "groups": {}, "lands": {}}
    out["all picks"], out["differ"] = picks(spell_rows, drafts, None, share, base, name_at, v, C)
    for k, m in member.items():
        if m & lands:
            continue
        e = {"app": sum(app[c] for c in m) / drafts, "players": sum(players[c] for c in m) / drafts,
             "share": float(np.average([share.get(c, share[None]) for c in m], weights=[app[c] + 0.01 for c in m]))}
        if len(gaps[k]) == 2:
            e["gap"] = both(*gaps[k])
            e["cards"] = gaps[k][0][2]
        for side, tag in ((4, "app took"), (3, "players took")):
            e[tag], e[tag + " n"] = picks(spell_rows, drafts, k, share, base, name_at, v, C, side, m)
        out["groups"][k] = e
    for label, paths in (("main", a.main), ("lands", a.lands)):
        if paths:
            r, n = scans(paths)
            t, p = Counter(x[4] for x in r), Counter(x[3] for x in r)
            out["lands"][label] = {"app": sum(t[c] for c in lands) / n, "players": sum(p[c] for c in lands) / n,
                                   "top": [[c, t[c] / n, p[c] / n] for c in sorted(lands, key=lambda c: -abs(t[c] - p[c]))[:5]]}
    out["cards"] = [{"card": n, "value": float(np.mean([x[0] for x in e])), "se": float(np.hypot(*[x[1] for x in e]) / 2), "gap": float(np.mean([x[2] for x in e])),
                     "gihwr": float(np.mean([x[3] for x in e])), "share": share.get(n), "app": app[n] / drafts, "players": players[n] / drafts}
                    for n, e in card_gaps.items() if len(e) == 2]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(f"{a.set}: {out['games']:,} games, {len(names)} cards read, {drafts} drafts, advisor less players {out['all picks'][0]:+.2f} ({out['all picks'][1]:.2f}) a draft")


if __name__ == "__main__":
    main()

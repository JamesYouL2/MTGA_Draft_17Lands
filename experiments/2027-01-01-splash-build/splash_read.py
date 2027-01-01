"""What a set's own game results say a splash adds to a deck (PROTOCOL.md).

    python splash_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-*.json.gz --out read/KTK.json

The graders are ../2027-01-01-three-colors/three_read.py's: luck with colors paid for, names and facts, each fit on the half of the drafts
that the deck was NOT built on. Besides every pair of arms' mean it writes each pool's reading where a splash was made, with what the splash
looked like, so that splash_report.py can group them.
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-three-colors"))
import three_read  # noqa: E402

one_read, lean_read, set_read = three_read.one_read, three_read.lean_read, three_read.set_read
SPLASHES = ("splash-1", "splash-2", "splash-3")
PAIRS = (*((s, "two") for s in SPLASHES), ("half", "shipped"), ("none", "shipped"), ("none", "half"), ("weaker", "two"))
for module in (three_read, one_read, lean_read, set_read):
    module.PAIRS = PAIRS
ALL = ("luck", "names", "facts")
NO_MULLIGANS = {"DMU"}          # sets whose public games leave nearly all mulligans out: they can't price one
MULLIGAN = [0.0273, -14.77]     # the other 18 sets' average: more mulligans for a stranded spell in a random hand, and points lost by one


def price_mulligans(path, which):
    """Put the other sets' price of a mulligan in a set's mana.json, if its games can't say."""
    if which in NO_MULLIGANS:
        with open(path, encoding="utf-8") as f:
            prices = json.load(f)
        for h in ("1", "2"):
            prices[h]["mulligans"] = MULLIGAN
        with open(path, "w", encoding="utf-8") as f:
            json.dump(prices, f, indent=1)


def describe(app, two, splash, pool_size):
    """What a splash deck has that the two-color one hasn't. app: lab.App on the half it was built on."""
    from judges import deck_facts
    from src.advisor.mana_base import ManaSourceAnalyzer
    from src.card_utils import overall_win_rate
    from src.mana_cost import color_requirements

    of = {c["name"]: c for c in app.cards(sorted({*two, *splash}))}
    spell = lambda n: n in of and "Land" not in of[n].get("types", [])  # noqa: E731
    new = [n for n, k in splash.items() if spell(n) for _ in range(k - two.get(n, 0))]
    gone = [n for n, k in two.items() if spell(n) for _ in range(k - splash.get(n, 0))]
    mean, sd = app.metrics.get_metrics("All Decks", "gihwr")
    z = lambda n: (overall_win_rate(of[n]) - mean) / sd  # noqa: E731
    mine = ManaSourceAnalyzer([{**of[n], "count": k} for n, k in splash.items() if n in of and "Basic" not in of[n].get("types", [])])
    asks = [{c for s in color_requirements(of[n]) for c in s} for n in new]
    score = [(deck_facts(app.reader, d, pool_size) or {}).get("score") for d in (two, splash)]
    return {"best": max(map(z, new)), "new": float(np.mean([z(n) for n in new])), "gain": float(sum(map(z, new)) - sum(map(z, gone))),
            "fixers": int(mine.total_fixing_cards), "colors": "".join(sorted(set.union(*asks))) if asks else "",
            "score": None if None in score else float(score[1] - score[0]), "cards": new}


def graded(D, kind, sims, side, deals):
    """{pair: [points, SE]}, {pair: points of each pool} and the z of dealt results, on facts or names."""
    v = set_read.View(D, kind)
    X = {a: v.of(*(np.array(c) for c in zip(*x))) for a, x in sims.items()}
    ridge = {h: v.penalty(D, h) for h in (1, 2)}
    fits = {h: D.fit(h, v.X, ridge[h]) for h in (1, 2)}
    k, read, each, z = v.X.shape[1], {}, {}, []
    for a, b in PAIRS:
        name = f"{a} - {b}"
        read[name] = set_read.reading([((X[a] - X[b])[side == h], fits[3 - h][0][:k], *fits[3 - h][1:]) for h in (1, 2)])
        points = np.zeros(len(side))
        for h in (1, 2):
            slopes, _, p = fits[3 - h]
            points[side == h] = 100 * p * (1 - p) * ((X[a] - X[b])[side == h] @ slopes[:k])
        each[name] = points
    for i in range(deals):
        for h in (1, 2):
            m = (X[PAIRS[0][0]] - X[PAIRS[0][1]])[side == h].mean(axis=0)
            b, V, _ = D.fit(3 - h, v.X, ridge[3 - h], cells=D.dealt(3 - h, 100 + i))
            z.append(float(m @ b[:k] / np.sqrt(m @ V @ m)))
    return read, each, z


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--src", "--set", "--prep", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--graded", nargs="+", required=True)
    ap.add_argument("--smoke", action="store_true", help="Deal the results at random first: shows no real reading")
    a = ap.parse_args()
    os.environ["SET"] = a.set
    sys.path.insert(0, os.path.abspath(a.src))
    import features
    import lab
    from judges import deck_facts

    paths = {h: os.path.join(a.prep, f"ratings_{x}.json.gz") for h, x in ((1, "a"), (2, "b"))}
    for h, p in paths.items():
        with gzip.open(p, "rt", encoding="utf-8") as f:
            one_read.RATINGS[h] = list(json.load(f)["card_ratings"].values())
    for c in one_read.RATINGS[1]:
        for n in (c["name"].split(" // ")[0], c["name"]):
            lean_read.KIND_OF.setdefault(n, lean_read.kinds(c))
    D = set_read.Decks(os.path.join(a.prep, "decks.npz"))
    if a.smoke:
        for h in (1, 2):
            D.cells = D.dealt(h, h)
    apps = {h: features.App(p) for h, p in paths.items()}
    for x in apps.values():
        x.full_names = set_read.DumpNames(x.full_names)
    builders = {h: lab.App(p) for h, p in paths.items()}
    files = [lab.read(p) for p in a.graded]
    units = [x for f in files for x in f["units"].items()]
    sampled = sum(f["sampled"] for f in files)
    if len({u for u, _ in units}) != len(units):
        raise SystemExit("a pool is in two shards")
    sims = set_read.simulated(D, apps, units, deck_facts)
    ok = [i for i in range(len(units)) if all(s[i] is not None for s in sims.values())]
    units, sims = [units[i] for i in ok], {k: [s[i] for i in ok] for k, s in sims.items()}
    side = np.array([set_read.half(u) for u, _ in units])
    out = {"set": a.set, "smoke": a.smoke, "sampled": sampled, "read": len(units), "readings": {}, "deals": {}}
    each = {}
    for kind, deals in (("names", 5), ("facts", 10)):
        out["readings"][kind], each[kind], out["deals"][kind] = graded(D, kind, sims, side, deals)
    price_mulligans(os.path.join(a.prep, "mana.json"), a.set)
    got, out["deals"]["luck"], _ = three_read.luck_reading(units, a.prep, one_read.RATINGS)
    luck = {p: np.array([three_read.EACH[p][u] for u, _ in units]) for p in three_read.EACH}  # [points, of those for stranded spells]
    if a.smoke:
        got, luck = dict.fromkeys(got, [0.0, 1.0]), {p: np.zeros_like(x) for p, x in luck.items()}
    out["readings"]["luck"], out["prices"] = got, three_read.MANA
    each["luck"] = {p: x[:, 0] for p, x in luck.items()}
    of_sample = np.array([u.split(":")[1] for u, _ in units])
    out["pools"] = {s: int((of_sample == s).sum()) for s in ("app", "player")}
    out["changed"] = {}
    for x, y in PAIRS:
        name, diff = f"{x} - {y}", np.array([u[x]["cards"] != u[y]["cards"] for _, u in units])
        out["changed"][name] = {s: {"pools": int((diff & (of_sample == s)).sum()),
                                    **{g: float(each[g][name][of_sample == s].sum()) for g in ALL}} for s in ("app", "player")}
    rows = []
    for s in SPLASHES:
        name = f"{s} - two"
        for i, (u, arms) in enumerate(units):
            if arms[s]["cards"] != arms["two"]["cards"]:
                rows.append({"sample": of_sample[i], "size": int(s[-1]), **{g: round(float(each[g][name][i]), 4) for g in ALL},
                             "stranded": round(float(luck[name][i][1]), 4),
                             **describe(builders[side[i]], arms["two"]["cards"], arms[s]["cards"], sum(arms["two"]["pool"].values()))})
    out["splashes"] = rows
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"{a.set}: {len(units)} of {sampled} pools read, {len(rows)} splash decks")


if __name__ == "__main__":
    main()

"""What a set's own game results say of a third color, in two passes (PROTOCOL.md).

    python third_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-player-*.json.gz --out first/KTK-player.json
    python third_read.py ... --rules rules.json --out read/KTK-player.json

The first pass writes a row for each three-color deck: what it adds over Suggest Deck's deck, and how it grades. The second adds the arms
"design" and "others", Suggest Deck's deck or the three-color one that the rule picks, and reads them against the shipped one.
"""

import argparse
import gzip
import json
import os
import sys
from itertools import combinations

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
sys.path.insert(0, HERE)
import splash_read  # noqa: E402
import third_rule  # noqa: E402

three_read = splash_read.three_read
one_read, lean_read, set_read = three_read.one_read, three_read.lean_read, three_read.set_read
ORDER, FAMILIES, CHOSEN = "WUBRG", ("family-1", "family-2", "family-3"), ("design", "others")
# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
FIRST = (("weaker", "two"), *((f, "shipped") for f in FAMILIES), ("two", "shipped"))
SECOND = (("weaker", "two"), *((c, "shipped") for c in CHOSEN), ("design", "others"))
ALL = ("luck", "names", "facts")


def use(pairs):
    for module in (splash_read, three_read, one_read, lean_read, set_read):
        module.PAIRS = pairs


def look(app, cards):
    """(the two colors that cast most of a deck's spells, the fewest colors that cast them all, spells the two can't cast, its spells)."""
    from src.mana_cost import color_requirements

    of = {c["name"]: c for c in app.cards(sorted(cards))}
    spells = {n: k for n, k in cards.items() if n in of and "Land" not in of[n].get("types", [])}
    asks = [(k, [set(s) & set(ORDER) for s in color_requirements(of[n])]) for n, k in spells.items()]
    left = lambda colors: sum(k for k, r in asks if any(not s & set(colors) for s in r))  # noqa: E731
    off, pair = min((left(p), "".join(p)) for p in combinations(ORDER, 2))
    colors = next("".join(c) for n in (2, 3, 4, 5) for c in combinations(ORDER, n) if set(pair) <= set(c) and not left(c))
    return pair, colors, off, {n: of[n] for n in spells}


def describe(app, shipped, deck):
    """What a three-color deck has that the shipped one hasn't, or None if it isn't one of three colors. app: lab.App."""
    from src.advisor.mana_base import ManaSourceAnalyzer
    from src.card_utils import overall_win_rate

    pair, family, third, spells = look(app, deck)
    if len(family) != 3 or third < third_rule.REAL:
        return None
    old_pair, _, old_off, old = look(app, shipped)
    total = lambda of, cards: sum(overall_win_rate(of[n]) * cards[n] for n in of)  # noqa: E731
    size = [sum(c[n] for n in of) for of, c in ((spells, deck), (old, shipped))]
    rates = {"".join(c for c in ORDER if c in k): v for k, v in app.dataset.get_color_ratings().items()}
    a, b = rates.get(family) or 0, rates.get(old_pair) or 0
    lands = {c["name"]: c for c in app.cards(sorted(deck))}
    mine = ManaSourceAnalyzer([{**lands[n], "count": k} for n, k in deck.items() if n in lands and "Basic" not in lands[n].get("types", [])])
    gain = total(spells, deck) - total(old, shipped) * size[0] / max(1, size[1])   # a deck of 22 or 24 spells counts as one of 23
    return {"family": family, "pair": old_pair, "third": int(third), "shipped off": int(old_off), "gain": round(float(gain), 3),
            "fixers": int(mine.total_fixing_cards), "strength": round(a - b, 2) if a and b else None}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--src", "--set", "--prep", "--out"):
        ap.add_argument(k, required=True)
    ap.add_argument("--graded", nargs="+", required=True)
    ap.add_argument("--rules")
    ap.add_argument("--first", help="with --rules: the first pass's file for these pools")
    ap.add_argument("--smoke", action="store_true", help="Deal the results at random first: shows no real reading")
    a = ap.parse_args()
    os.environ["SET"] = a.set
    sys.path.insert(0, os.path.abspath(a.src))
    import features
    import lab
    from judges import deck_facts

    use(SECOND if a.rules else FIRST)
    splash_read.price_mulligans(os.path.join(a.prep, "mana.json"), a.set)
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
    files = [lab.read(p) for p in a.graded]
    units = [x for f in files for x in f["units"].items()]
    sampled = sum(f["sampled"] for f in files)
    if a.rules:
        with open(a.rules, encoding="utf-8") as f:
            rules = json.load(f)["rules"][a.set]
        with open(a.first, encoding="utf-8") as f:
            rows = json.load(f)["rows"]
        picks = {c: third_rule.choose(rules[c], rows) for c in CHOSEN}
        units = [(u, {**arms, **{c: arms[picks[c].get(u, "shipped")] for c in CHOSEN}}) for u, arms in units]
    need = {x for p in splash_read.PAIRS for x in p}
    units = [(u, {k: v for k, v in arms.items() if k in need}) for u, arms in units]
    sims = set_read.simulated(D, apps, units, deck_facts)
    ok = [i for i in range(len(units)) if all(s[i] is not None for s in sims.values())]
    units, sims = [units[i] for i in ok], {k: [s[i] for i in ok] for k, s in sims.items()}
    side = np.array([set_read.half(u) for u, _ in units])
    out = {"set": a.set, "smoke": a.smoke, "sampled": sampled, "read": len(units), "readings": {}, "deals": {}}
    each = {}
    for kind, deals in (("names", 5), ("facts", 10)):
        out["readings"][kind], each[kind], out["deals"][kind] = splash_read.graded(D, kind, sims, side, deals)
    got, out["deals"]["luck"], _ = three_read.luck_reading(units, a.prep, one_read.RATINGS)
    luck = {p: np.array([three_read.EACH[p][u] for u, _ in units]) for p in three_read.EACH}
    if a.smoke:
        got, luck = dict.fromkeys(got, [0.0, 1.0]), {p: np.random.default_rng(0).normal(0, 1, x.shape) for p, x in luck.items()}
    out["readings"]["luck"], out["prices"] = got, three_read.MANA
    each["luck"] = {p: x[:, 0] for p, x in luck.items()}
    out["changed"] = {}
    for x, y in splash_read.PAIRS:
        name, diff = f"{x} - {y}", np.array([u[x]["cards"] != u[y]["cards"] for _, u in units])
        out["changed"][name] = {"pools": int(diff.sum()), **{g: float(each[g][name].sum()) for g in ALL}}
    if not a.rules:
        builders = {h: lab.App(p) for h, p in paths.items()}
        out["rows"], out["already"] = [], []   # already: pools where Suggest Deck has three colors or more, and the two-color deck it passed over
        for i, (u, arms) in enumerate(units):
            if (off := look(builders[side[i]], arms["shipped"]["cards"])[2]) >= third_rule.REAL:
                out["already"].append({"unit": u, "off": int(off), **{g: round(float(each[g]["two - shipped"][i]), 4) for g in ALL}})
        for f in FAMILIES:
            for i, (u, arms) in enumerate(units):
                if arms[f]["cards"] != arms["shipped"]["cards"] and (d := describe(builders[side[i]], arms["shipped"]["cards"], arms[f]["cards"])):
                    out["rows"].append({"unit": u, "sample": u.split(":")[1], "arm": f, **d,
                                        **{g: round(float(each[g][f"{f} - shipped"][i]), 4) for g in ALL},
                                        "stranded": round(float(luck[f"{f} - shipped"][i][1]), 4)})
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"{a.set}: {len(units)} of {sampled} pools read" + ("" if a.rules else f", {len(out['rows'])} three-color decks"))


if __name__ == "__main__":
    main()

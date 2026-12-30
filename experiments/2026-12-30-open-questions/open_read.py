"""What a set's own game results say the arms' decks are worth (PROTOCOL.md).

Same arguments and method as ../2026-12-29-one-rating/one_read.py, with one change: luck counts the decks' nonbasic lands too, by
what each adds over a basic by the luck of the draw (land_values.json, from ../2026-12-29-land-regrade on fork branch
exp/land-regrade). Like the spells', a land's worth comes from the half of the drafts the advisor did NOT see.
"""

import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-one-rating"))
sys.path.insert(0, HERE)
import one_read  # noqa: E402
import pair_level  # noqa: E402
import value  # noqa: E402

lean_read, set_read, pair_fit = one_read.lean_read, one_read.set_read, one_read.pair_fit
PAIRS = (("shipped", "neither"), ("shipped", "no-fit"), ("shipped", "no-lands"), ("no-lands", "neither"), ("no-fit", "neither"),
         ("no-recency", "shipped"), ("no-pair-base", "shipped"), ("no-standout", "shipped"), ("simple", "shipped"),
         ("kinds-half", "shipped"), ("kinds-full", "shipped"), ("strength-extra", "shipped"), ("strength-learned", "shipped"),
         ("gihwr-only", "shipped"))
one_read.PAIRS = lean_read.PAIRS = set_read.PAIRS = PAIRS
SPELL_LUCK = one_read.luck_reading
# (points a copy, points for each point of IWD, average IWD) of a kind of land: ../2026-12-29-land-regrade/regrade.py
PRIOR = {"dual": (0.177, 0.114, 0.74), "fetch": (0.132, 0.0, 0.0), "one": (0.279, 0.215, 0.96), "none": (0.222, 0.251, 0.38)}
APART = 0.45  # how much lands differ from that beyond chance
LANDS, MORE = {}, {}


def expected(kind, iwd):
    points, slope, usual = PRIOR[kind]
    return points + (slope * (iwd - usual) if iwd is not None else 0.0)


def own_worths(rows):
    """{(land, kind): (points a copy, SE)}, each land's own reading pulled to what its kind and IWD say."""
    out = {}
    for land, kind, points, se, iwd in rows:
        k = APART**2 / (APART**2 + se**2)
        out[land, kind] = (expected(kind, iwd) + k * (points - expected(kind, iwd)), APART * (1 - k) ** 0.5)
    return out


def nonbasics(cards, of):
    """{(front face, kind): copies} of a deck of one or two colors. With more, a land's worth isn't known."""
    from src.advisor.builds import active_deck_colors
    from src.mana_cost import mana_color_demand

    deck = [{**of[n], "count": k} for n, k in cards.items() if n in of]
    colors = active_deck_colors(mana_color_demand([c for c in deck if "Land" not in c["types"]]))
    out = {}
    if 1 <= len(colors) <= 2:
        for c in deck:
            if "Land" in c["types"] and "Basic" not in c["types"] and c["name"] not in value.BASIC:
                kind = value.kinds([c["name"]], {c["name"]: c}, "".join(colors), "")[0]
                key = (c["name"].split(" // ")[0], kind)
                out[key] = out.get(key, 0) + c["count"]
    return out


def land_reading(units, ratings, rows):
    """{pair: [points, SE]} for the arms' nonbasic lands."""
    parts = {p: [] for p in PAIRS}
    for h in (1, 2):  # drafted on half h's ratings, worth from the other half's games
        of = {}
        for c in ratings[h]:
            of.setdefault(c["name"], c)
        own = own_worths(rows[str(3 - h)])
        us = [{arm: nonbasics(a[arm]["cards"], of) for arm in {x for p in PAIRS for x in p}} for u, a in units if set_read.half(u) == h]
        keys = sorted({k for a in us for d in a.values() for k in d})
        iwd = {n.split(" // ")[0]: s["iwd"] for n, c in of.items() for s in [(c.get("deck_colors") or {}).get("All Decks") or {}]
               if s.get("gihwr") and s.get("iwd") is not None}
        worth = [own.get(k, (expected(k[1], iwd.get(k[0])), APART)) for k in keys]
        v, se = np.array([x for x, _ in worth]), np.array([s for _, s in worth])
        for a, b in PAIRS:
            d = np.array([[u[a].get(k, 0) - u[b].get(k, 0) for k in keys] for u in us], float).reshape(len(us), len(keys))
            parts[a, b].append((len(us), d @ v, float(((d.mean(axis=0) * se) ** 2).sum()), float(d.sum(axis=1).mean())))
    out = {}
    for p, hs in parts.items():
        n, each = sum(x[0] for x in hs), np.concatenate([x[1] for x in hs])
        name = " - ".join(p)
        out[name] = [float(each.mean()), float(np.sqrt(sum((x[0] / n) ** 2 * x[2] for x in hs) + each.var(ddof=1) / n))]
        MORE[name] = float(sum(x[0] * x[3] for x in hs) / n)
    return out


def luck_reading(units, prep, ratings):
    """one_read.luck_reading's spells and fit, plus the lands. The SEs add as if the two were unrelated: spells given up for lands
    make the true one smaller."""
    spells, deals, slopes = SPELL_LUCK(units, prep, ratings)
    with open(os.path.join(HERE, "land_values.json"), encoding="utf-8") as f:
        lands = land_reading(units, ratings, json.load(f)[os.environ["SET"]])
    LANDS.update({p: {"spells": spells[p], "lands": lands[p], "nonbasics": MORE[p]} for p in spells})
    return {p: [m + lands[p][0], float(np.hypot(se, lands[p][1]))] for p, (m, se) in spells.items()}, deals, slopes


lean_read.luck_reading = luck_reading


def strengths(sims, units, ratings):
    """{arm: mean strength of its decks' pairs}, on the ratings the advisor didn't see."""
    by = {h: pair_level.levels(ratings[h]) for h in (1, 2)}
    return {arm: float(np.mean([by[3 - set_read.half(u)].get(pair_fit.in_order(d[1]), 0.0) for (u, _), d in zip(units, decks) if d]))
            for arm, decks in sims.items()}


STRENGTH, BASE_SIMULATED = {}, set_read.simulated


def simulated(D, apps, units, deck_facts):
    out = BASE_SIMULATED(D, apps, units, deck_facts)
    STRENGTH.update(strengths(out, units, one_read.RATINGS))
    return out


set_read.simulated = simulated


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--set", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--smoke", action="store_true")
    a, _ = ap.parse_known_args()
    os.environ["SET"] = a.set
    one_read.main()
    with open(a.out, encoding="utf-8") as f:
        out = json.load(f)
    out["luck parts"], out["pair strength"] = {} if a.smoke else LANDS, STRENGTH
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

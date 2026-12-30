"""A card's win rate corrected by what else the dataset knows about it. ratings.json says by how much.

- kinds: color and rarity, by the amounts of PR #345 (../2026-12-29-lean-and-rarity/correction.json, from the other 18 sets).
- gaps: color, rarity, the drawn gap and the opening gap, fit together on the other 18 sets.

The drawn gap (IWD) is GIH WR less the win rate of the same decks when the card wasn't drawn. The opening gap is the opening-hand win
rate less GIH WR. Each is measured from the average spell and pulled to it by few games: n / (n + GAMES).
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
LEAN = os.path.join(HERE, "..", "2026-12-29-lean-and-rarity")
sys.path.insert(0, LEAN)
from arms_kinds import kinds  # noqa: E402

GAMES = {"iwd": 500.0, "oh": 1500.0}  # noise over signal, from how well the two rating halves agree


def everywhere(card):
    return (card.get("deck_colors") or {}).get("All Decks") or {}


def seen(stats):
    n = stats.get("samples")
    return float((stats.get("gih") if n is None else n) or 0)


def rated(cards):
    """The spells with a win rate of their own."""
    return [c for c in cards if "Land" not in (c.get("types") or []) and everywhere(c).get("gihwr") and seen(everywhere(c))]


def average(spells, xs):
    n = [seen(everywhere(c)) for c in spells]
    return sum(x * k for x, k in zip(xs, n)) / sum(n)


def gaps(cards):
    """{name: (drawn gap, opening gap)} for the rated spells. A gap the dataset lacks is 0."""
    spells = rated(cards)
    out = {c["name"]: [] for c in spells}
    drawn = [everywhere(c).get("iwd") if everywhere(c).get("gnswr", 1) else None for c in spells]  # no rate when not drawn: no gap
    opening = [everywhere(c)["ohwr"] - everywhere(c)["gihwr"] if everywhere(c).get("ohwr") else None for c in spells]
    for xs, games in ((drawn, GAMES["iwd"]), (opening, GAMES["oh"])):
        have = [(c, float(x)) for c, x in zip(spells, xs) if x is not None]
        mean = average([c for c, _ in have], [x for _, x in have]) if have else 0.0
        of = {c["name"]: seen(everywhere(c)) / (seen(everywhere(c)) + games) * (x - mean) for c, x in have}
        for name, row in out.items():
            row.append(of.get(name, 0.0))
    return {n: tuple(r) for n, r in out.items()}


def moves(cards, amounts):
    """{name: points} to add to each rated spell's win rates. The average spell, by games in hand, doesn't move."""
    spells, gap = rated(cards), gaps(cards)
    mean = average(spells, [everywhere(c)["gihwr"] for c in spells])
    raw = [sum(k * p for k, p in zip(kinds(c), amounts["kinds"])) + (amounts["rate"] - 1) * (everywhere(c)["gihwr"] - mean)
           + amounts["drawn"] * gap[c["name"]][0] + amounts["opening"] * gap[c["name"]][1] for c in spells]
    level = average(spells, raw)
    return {c["name"]: x - level for c, x in zip(spells, raw)}


def correct(cards, amounts):
    """Move the rated spells' win rates, overall and in every color group, in place. Lands and estimated rates stay."""
    by = moves(cards, amounts)
    for c in cards:
        if c["name"] in by:
            for stats in c["deck_colors"].values():
                if stats.get("gihwr"):
                    stats["gihwr"] = round(stats["gihwr"] + by[c["name"]], 2)


def amounts(kind, set_name):
    if kind == "kinds":
        with open(os.path.join(LEAN, "correction.json"), encoding="utf-8") as f:
            return {"rate": 1.0, "kinds": json.load(f)["points"][set_name], "drawn": 0.0, "opening": 0.0}
    with open(os.path.join(HERE, "ratings.json"), encoding="utf-8") as f:
        return json.load(f)["sets"][set_name]

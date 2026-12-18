"""E3: the first deck changed four bad ways, rated by V and graded (PROTOCOL.md).

Each change keeps 40 cards and uses the deck's own castable sideboard spells,
rated on the builder's half:

    15 lands     2 basics out, the 2 best castable sideboard spells in
    19 lands     the 2 weakest spells out, 2 basics in
    weak filler  the 2 best spells out, the 2 weakest castable sideboard spells in
    top-heavy    the 2 cheapest spells out, the 2 most expensive castable sideboard spells in
"""

from collections import Counter

CHANGES = ("15 lands", "19 lands", "weak filler", "top-heavy")
BASIC_OF = {"W": "Plains", "U": "Island", "B": "Swamp", "R": "Mountain", "G": "Forest"}
COLOR_OF = {v: k for k, v in BASIC_OF.items()}


def _spells(cards):
    return [c for c in cards if "Land" not in c.get("types", [])]


def _expand(cards):
    """One dict per copy."""
    return [dict(c, count=1) for c in cards for _ in range(c.get("count", 1))]


def _stack(copies):
    out, order = {}, []
    for c in copies:
        if c["name"] not in out:
            out[c["name"]] = dict(c, count=0)
            order.append(c["name"])
        out[c["name"]]["count"] += 1
    return [out[n] for n in order]


def changes(deck, sideboard, colors, gihwr, cmc, castable, basic):
    """{change: card dicts} for the changes this deck allows."""
    copies = _expand(deck)
    spells = [c for c in copies if "Land" not in c.get("types", [])]
    basics = [c for c in copies if c["name"] in COLOR_OF]
    sb = [c for c in _expand(sideboard) if "Land" not in c.get("types", []) and castable(c, colors)]
    out = {}

    def without(cards, gone):
        left, drop = [], Counter(id(c) for c in gone)
        for c in cards:
            if drop[id(c)]:
                drop[id(c)] -= 1
            else:
                left.append(c)
        return left

    counts = Counter(c["name"] for c in basics)
    rated_sb = [c for c in sb if gihwr(c) > 0]
    if len(basics) >= 2 and len(rated_sb) >= 2:
        # The basics of the color with the fewest, then the next.
        order = sorted(basics, key=lambda c: (counts[c["name"]], c["name"]))
        best = sorted(rated_sb, key=lambda c: -gihwr(c))[:2]
        out["15 lands"] = without(copies, order[:2]) + best
    if len(spells) >= 2 and counts:
        weakest = sorted(spells, key=gihwr)[:2]
        main = max(counts, key=lambda n: (counts[n], n))
        out["19 lands"] = without(copies, weakest) + [basic(COLOR_OF[main]) for _ in range(2)]
    if len(spells) >= 2 and len(rated_sb) >= 2:
        best = sorted(spells, key=lambda c: -gihwr(c))[:2]
        weak = sorted(rated_sb, key=gihwr)[:2]
        out["weak filler"] = without(copies, best) + weak
    if len(spells) >= 2 and len(sb) >= 2:
        cheap = sorted(spells, key=lambda c: (cmc(c), -gihwr(c)))[:2]
        heavy = sorted(sb, key=lambda c: (-cmc(c), -gihwr(c)))[:2]
        if min(cmc(c) for c in heavy) > max(cmc(c) for c in cheap):
            out["top-heavy"] = without(copies, cheap) + heavy
    return {k: _stack(v) for k, v in out.items()}

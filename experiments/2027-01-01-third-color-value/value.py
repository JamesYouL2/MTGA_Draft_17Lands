"""What a card of a third color is worth against the best card of the drafter's two, in the cards held and the trio's win rate (PROTOCOL.md).

    worth of taking it = by[gap] * (gap - price)

gap is how much better its GIH WR is. The price, in points of GIH WR, rises and falls with the state of the draft. It is fitted on what real drafts
won (fit_value.py), not on what players did."""

import json
import os

NAMES = ("one", "gap", "edge", "cards", "fixers", "playables", "pack 3", "two pips")
LOADED = {}
MOST = 25.0   # the highest price, in points of GIH WR


def basis(gap, edge, cards, fixers, playables, third_pack, pips, clip=lambda x, lo, hi: min(hi, max(lo, x))):
    """The model's terms. edge: the trio's win rate on 17Lands less the pair's."""
    return [gap * 0 + 1.0, clip(gap, 0, 12), clip(edge, -8, 4), clip(cards, 0, 4), clip(fixers, 0, 3), clip(playables, 4, 16) - 10.0,
            1.0 * third_pack, 1.0 * (pips > 1)]


def price(terms, by):
    """The gap at which taking the card breaks even."""
    rest = sum(by[n] * x for n, x in zip(NAMES, terms) if n != "gap")
    return min(MOST, max(0.0, -rest / by["gap"]))


def load(which="by"):
    path = os.environ["VALUE"]
    if path not in LOADED:
        with open(path, encoding="utf-8") as f:
            LOADED[path] = json.load(f)
    return LOADED[path][which]


def playable(rate, metrics):
    from src import constants

    mean, sd = metrics.get_metrics("All Decks", constants.DATA_FIELD_GIHWR_ESTIMATE)
    return rate >= mean - 0.5 * sd


def is_land(card):
    return "Land" in card.get("types", [])


def family_rate(app, colors):
    """The win rate of decks of these colors on 17Lands. A family with too few games for one gets the mean of those of its size."""
    rates = {frozenset(k): float(v or 0) for k, v in (app.dataset.get_color_ratings() or {}).items() if k and set(k) <= set("WUBRG")}
    same = [v for k, v in rates.items() if len(k) == len(colors) and v > 0]
    return rates.get(frozenset(colors)) or (sum(same) / len(same) if same else 0.0)


def fixes(card, color, colors):
    """Does it help a deck of these colors to cast cards of this one?"""
    from src.mana_cost import off_color_requirements

    if is_land(card):
        own = card.get("colors") or []
        return color in own and len(own) > 1
    return "fixing_ramp" in card.get("tags", []) and not off_color_requirements(card, colors)


def prices(app, pack, pool, pack_no, main, by, trio=True):
    """(the pair's best card, {name: (gap, price)} of the cards that one more color casts)."""
    from src.card_utils import overall_win_rate as rate
    from src.mana_cost import off_color_requirements as off

    spells = [c for c in pack if not is_land(c)]
    own = [c for c in spells if not off(c, main)]
    if not own or max(map(rate, own)) <= 0:
        return None, {}
    best = max(own, key=rate)
    good = [c for c in pool if not is_land(c) and playable(rate(c), app.metrics)]
    n = sum(c.get("count", 1) for c in good if not off(c, main))
    out, pair = {}, family_rate(app, main)
    for color in "WUBRG":
        if color in main:
            continue
        colors = [*main, color]
        held = sum(c.get("count", 1) for c in good if off(c, main) and not off(c, colors))
        fixers = sum(c.get("count", 1) for c in pool if fixes(c, color, colors))
        edge = family_rate(app, colors) - pair if trio else 0.0
        for c in spells:
            pips = len(off(c, main))
            if not pips or off(c, colors) or rate(c) <= 0:
                continue
            gap = rate(c) - rate(best)
            p = price(basis(gap, edge, held, fixers, n, pack_no > 2, pips), by)
            if c["name"] not in out or p < out[c["name"]][1]:
                out[c["name"]] = (gap, p)
    return best["name"], out

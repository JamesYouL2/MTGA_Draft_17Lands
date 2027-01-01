"""How likely a card is to be castable in the deck a drafter ends with, from the scores of the decks the pool could become (PROTOCOL.md).

The decks are the ones value to the deck already tries, filled up with average cards: pairs of colors, pairs with a splash, three colors, and the best
cards of any colors. The chance that one of them is the final deck is a softmax of their scores. Its width is how far scores still move from here
to the end, fitted on real drafts (fit_lanes.py). Nothing else says how many colors a drafter may have, or from when."""

import json
import os
from math import exp

COLORS, PICKS = "WUBRG", 45


def colors_of(deck):
    """The colors a deck's spells need, each hybrid symbol paid as the deck score pays it."""
    from src.mana_cost import mana_color_demand

    spells = [c for c in deck if "Land" not in c.get("types", [])]
    return tuple(c for c, n in mana_color_demand(spells, list(COLORS)).items() if n > 0)


def futures(builds):
    """[(main colors, splash color or None, score)] of the scored builds of a pool. Strong lands count, as in value to the deck."""
    from src.advisor.deck_value import _strong_land_score

    out = []
    for b in builds:
        splash = next((c for c in b.context.splash if c), None)
        main = tuple(c for c in b.context.colors if c and c != splash)
        if b.kind == "soup":
            main = colors_of(b.main)
            if len(main) <= 3:
                continue  # a deck the others have too
        out.append((main, splash, b.score + _strong_land_score(b.main, b.context.colors)))
    return out


def casts(card, main, splash):
    """Can a deck of these colors play the card? A splash pays for one pip."""
    from src.mana_cost import off_color_requirements

    if "Land" in card.get("types", []):
        return True
    off = off_color_requirements(card, list(main))
    return not off or (splash is not None and len(off) == 1 and not off_color_requirements(card, [*main, splash]))


def left(have):
    return max(0.0, 1 - have / PICKS)


def fillers(have, fit):
    """How many average cards the picks still to come are worth to a deck, with this many cards in the pool."""
    from src.advisor.deck_value import DECK_SPELLS

    return min(DECK_SPELLS, round(fit["rate"] * max(0, PICKS - have)))


def kind(main, splash):
    return "more" if len(main) > 3 else "three" if len(main) == 3 else "splash" if splash else "two"


def chances(decks, have, fit):
    """The chance that each deck is the final one. More colors have more cards to choose from in the packs to come: fit says how much that is worth."""
    far = left(have)
    s = [score + far * fit["depth"].get(kind(main, splash), 0.0) for main, splash, score in decks]
    w = [exp((x - max(s)) / (fit["end"] + fit["start"] * far)) for x in s]
    return [x / sum(w) for x in w]


def castable(card, pool, metrics, fit):
    """The chance that the final deck can cast this card, once it is in the pool."""
    from src.advisor import deck_value as V

    have = [*pool, {**card, "count": 1}]
    n = sum(c.get("count", 1) for c in have)
    decks = futures(V.draft_builds([*have, *V.make_fillers(fillers(n, fit), metrics)], metrics))
    return sum(p for p, (main, splash, _) in zip(chances(decks, n, fit), decks) if casts(card, main, splash))


def load():
    with open(os.environ["LANES"], encoding="utf-8") as f:
        return json.load(f)

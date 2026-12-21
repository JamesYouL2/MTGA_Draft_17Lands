"""Auto-Optimize pressed several times, on drafters' decks and on the app's first
suggestion (PROTOCOL.md). Imported by drafters.py and suggested.py.

A press is the app's own `optimize_deck`, called as the Custom Deck window calls
it: the deck's colors from its spells' pips, the color pair's ratings, and the
suggested deck's own scoring context when there is one. Each press starts from
the last press's deck and sideboard, as pressing the button again does.
"""

import os

# Every press raises the deck score, so pressing stops by itself. This only
# guards against a bug; the report counts the decks that reach it.
MOST_PRESSES = 40
PRESSES = {"no press": 0, "one press": 1, "three presses": 3, "until no swap": MOST_PRESSES}
SWAPPED = "Optimized: Power Up"
BASICS = {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G", "Wastes": "C"}


def press(app, deck, sideboard, context, times):
    """(deck, sideboard, swaps made) after pressing Auto-Optimize up to `times`
    times; it stops at the first press that makes no swap."""
    from src.mana_cost import mana_color_demand
    from src.utils import normalize_color_string

    builder = app.deck_builder
    made = 0
    for _ in range(times):
        spells = [c for c in deck if "Land" not in c.get("types", [])]
        preferred = context.colors if context else ()
        colors = builder.active_deck_colors(mana_color_demand(spells, preferred))
        pair = normalize_color_string("".join(colors[:2])) if colors else "All Decks"
        new_deck, new_sb, _, note = builder.optimize_deck(deck, sideboard, pair, colors, app.metrics,
                                                          build_context=context)
        if not note.startswith(SWAPPED):
            break
        deck, sideboard, made = new_deck, new_sb, made + 1
    return deck, sideboard, made


def sideboard(app, pool, deck):
    """The pool's cards the deck doesn't use, as the app's get_sideboard gives
    them. The replay app stubs that function out (Suggest Deck doesn't rank by
    it), and Auto-Optimize draws its swaps from the sideboard."""
    import copy

    used = {}
    for c in deck:
        used[c["name"]] = used.get(c["name"], 0) + c.get("count", 1)
    out = []
    for c in app.deck_builder.stack_cards(pool):
        left = c.get("count", 1) - used.get(c["name"], 0)
        if left > 0:
            out.append({**copy.deepcopy(c), "count": left})
    return out


def first_suggestion(app, pool):
    """(deck, sideboard, scoring context) of the first deck Suggest Deck shows, or
    None if it shows none (then there is nothing to press on)."""
    app.deck_builder.clear_deck_cache()
    decks = app.suggest(pool)
    if not decks:
        return None
    data = next(iter(decks.values()))
    return data["deck_cards"], sideboard(app, pool, data["deck_cards"]), data["build_context"]


class Drafters:
    """The drafters' decks of the units file named by $OPTIMIZE_UNITS, found by
    their pool. units.py attach keeps only pools that belong to one draft."""

    def __init__(self):
        self.path, self.by_pool = None, None

    def load(self, app):
        import gzip
        import json

        path = os.environ["OPTIMIZE_UNITS"]
        if path != self.path:
            with gzip.open(path, "rt", encoding="utf-8") as f:
                units = json.load(f)
            self.by_pool = {}
            for u in units:
                key = self.key(app.cards([n for n, k in u["pool"].items() for _ in range(k)]))
                if key in self.by_pool:
                    raise SystemExit(f"two units have the pool of {u['id']}")
                self.by_pool[key] = u
            self.path = path
        return self.by_pool

    @staticmethod
    def key(cards):
        counts = {}
        for c in cards:
            counts[c["name"]] = counts.get(c["name"], 0) + c.get("count", 1)
        return tuple(sorted(counts.items()))

    def deck(self, app, pool):
        """(deck, sideboard) of the drafter's 40 cards, or None."""
        from src.advisor.mana_base import create_basic_lands

        unit = self.load(app).get(self.key(pool))
        if unit is None:
            return None
        spells = {n: k for n, k in unit["deck"].items() if n not in BASICS}
        cards = app.cards(list(spells))
        if len(cards) != len(spells):
            return None
        deck = [{**c, "count": spells[name]} for c, name in zip(cards, spells)]
        for name, k in unit["deck"].items():
            if name in BASICS:
                deck.append({**create_basic_lands(BASICS[name], 1)[0], "count": k})
        if sum(c["count"] for c in deck) != 40:
            return None
        return deck, sideboard(app, pool, deck)


DRAFTERS = Drafters()


def on_drafters(times):
    def call(app, pool):
        found = DRAFTERS.deck(app, pool)
        return press(app, *found, None, times)[0] if found else None

    call.__name__ = f"drafters_{times}"
    return call


def on_first(times):
    def call(app, pool):
        found = first_suggestion(app, pool)
        return press(app, *found, times)[0] if found else None

    call.__name__ = f"first_{times}"
    return call

"""The app's build functions, each remembering what it made of the same cards. Only speed: a build is a function of the cards it is given."""

MOST = 60_000
MADE = {}


def names(cards):
    return tuple((c["name"], c.get("count", 1)) for c in cards)


def kept(key, make):
    if key not in MADE:
        if len(MADE) > MOST:
            MADE.clear()
        MADE[key] = make()
    return MADE[key]


def settings(rules):
    """Overrides for lab.applied(). rules: a name for the deck score weights in force, so that no two sets of them share a score."""
    from src import mana_cost
    from src.advisor import builds as B

    consistent, greedy, soup, score, rating, symbols = (
        B.build_variant_consistency, B.build_variant_greedy, B.build_variant_soup, B.score_build, B.get_card_rating, mana_cost._colored_symbols)

    def fast_consistent(pool, colors, metrics, tier_data=None):
        mine = [c for c in pool if "Land" in c.get("types", []) or B.is_castable(c, colors, strict=True)]
        return kept(("pair", id(metrics), tuple(colors), names(mine)), lambda: consistent(mine, colors, metrics, tier_data))

    def fast_greedy(pool, colors, metrics, tier_data=None):
        return kept(("splash", id(metrics), tuple(colors), names(pool)), lambda: greedy(pool, colors, metrics, tier_data))

    def fast_soup(pool, metrics, tier_data=None):
        return kept(("soup", id(metrics), names(pool)), lambda: soup(pool, metrics, tier_data))

    def fast_score(deck, colors, pool_size, metrics, splash=(), tier_data=None):
        key = ("score", rules, id(metrics), names(deck), tuple(colors), pool_size, tuple(splash))
        return kept(key, lambda: score(deck, colors, pool_size, metrics, splash, tier_data))

    def fast_rating(card, colors, metrics=None, tier_data=None):
        return kept(("rating", id(metrics), card["name"], tuple(colors)), lambda: rating(card, colors, metrics, tier_data))

    def fast_symbols(card):
        return kept(("cost", card.get("mana_cost", ""), tuple(card.get("colors") or ())), lambda: symbols(card))

    at = "src.advisor.builds."
    return {at + "build_variant_consistency": fast_consistent, at + "build_variant_greedy": fast_greedy, at + "build_variant_soup": fast_soup,
            at + "score_build": fast_score, at + "get_card_rating": fast_rating, "src.mana_cost._colored_symbols": fast_symbols}

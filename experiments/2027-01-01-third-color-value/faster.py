"""More of what ../2027-01-01-three-color-picks/fast.py does: results of pure functions of the cards they are given, remembered. Only speed (tests)."""

import importlib.util
import os

_spec = importlib.util.spec_from_file_location("three_color_picks_fast", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2027-01-01-three-color-picks", "fast.py"))
fast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(fast)
kept, names = fast.kept, fast.names
SMALL = {}   # by a card's cost and colors: few keys, never dropped
COUNTS = ("any_color_land_sources", "any_color_spell_sources", "total_fixing_cards")
TABLES = ("sources", "any_color_enabler_pips")


def small(key, make):
    if key not in SMALL:
        SMALL[key] = make()
    return SMALL[key]


def cost(card):
    return card.get("mana_cost", ""), tuple(card.get("colors") or ())


def settings(rules):
    from src import mana_cost
    from src.advisor import deck_value, mana_base

    off, castable, demand, assign, lands = (mana_cost.off_color_requirements, mana_base.is_castable, mana_cost.mana_color_demand,
                                            mana_cost.assign_mana_colors, deck_value._strong_land_score)
    Analyzer = mana_base.ManaSourceAnalyzer
    evaluate = Analyzer._evaluate

    def fast_off(card, colors):
        return small(("off", cost(card), frozenset(colors)), lambda: off(card, colors))

    def fast_castable(card, colors, strict=True):
        return small(("castable", cost(card), frozenset(colors), strict), lambda: castable(card, colors, strict))

    def fast_assign(cards, preferred=()):
        return kept(("assign", names(cards), tuple(preferred)), lambda: assign(cards, preferred))

    def fast_demand(cards, preferred=()):
        return dict(kept(("demand", names(cards), tuple(preferred)), lambda: demand(cards, preferred)))

    def fast_lands(deck, colors):
        return kept(("lands", names(deck), tuple(colors)), lambda: lands(deck, colors))

    def one(card):
        """What a card adds to an analysis, as _evaluate has it."""
        blank = Analyzer([])
        evaluate(blank, card)
        return [(k, getattr(blank, k)) for k in COUNTS if getattr(blank, k)], [(k, c, n) for k in TABLES for c, n in getattr(blank, k).items() if n]

    def fast_evaluate(self, card):
        counts, tables = small(("sources", card.get("name"), card.get("count", 1), tuple(card.get("types") or ())), lambda: one(card))
        for k, n in counts:
            setattr(self, k, getattr(self, k) + n)
        for k, c, n in tables:
            getattr(self, k)[c] += n

    out = fast.settings(rules)
    for at, new in (("src.mana_cost", {"off_color_requirements": fast_off, "assign_mana_colors": fast_assign, "mana_color_demand": fast_demand}),
                    ("src.advisor.mana_base", {"off_color_requirements": fast_off, "assign_mana_colors": fast_assign, "mana_color_demand": fast_demand,
                                               "is_castable": fast_castable, "ManaSourceAnalyzer._evaluate": fast_evaluate}),
                    ("src.advisor.builds", {"off_color_requirements": fast_off, "is_castable": fast_castable, "mana_color_demand": fast_demand}),
                    ("src.advisor.deck_value", {"_strong_land_score": fast_lands, "mana_color_demand": fast_demand}),
                    ("src.advisor.engine", {"off_color_requirements": fast_off, "deepcopy": lambda key: key})):
        out |= {f"{at}.{k}": v for k, v in new.items()}
    return out

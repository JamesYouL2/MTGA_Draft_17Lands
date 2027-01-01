"""Suggest Deck with the lower splash charges, and with decks of three-color families among those it tries (PROTOCOL.md).

The environment's MANA is the set's mana.json, which the arm "builder" needs."""

import importlib.util
import os
import sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule, Variant, applied  # noqa: E402


def load(name, folder):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", folder, "arms.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


refit = load("splash_refit_arms", "2027-01-01-splash-refit")
third = load("third_color_arms", "2027-01-01-third-color")
FAMILIES = ["".join(c) for c in combinations("WUBRG", 3)]
OFTEN = 0.05      # of a set's games, by the cards seen in them
SHARES = {}


def share(app):
    """{family: its share of the set's games}, by the cards seen in hand, as the ratings have them."""
    if id(app) not in SHARES:
        cards = list(app.dataset.get_card_ratings().values())
        seen = lambda k: sum(float(((c.get("deck_colors") or {}).get(k) or {}).get("samples") or 0) for c in cards)  # noqa: E731
        total = seen("All Decks")
        SHARES[id(app)] = ({f: seen(f) / total if total else 0.0 for f in FAMILIES}, app)  # keep app: its id must stay its own
    return SHARES[id(app)][0]


def every(app, pool):
    return FAMILIES


def frequent(app, pool):
    return [f for f, x in share(app).items() if x >= OFTEN]


def simple(which):
    """The app's own any-color build, once for each family, of the cards that the family can cast."""
    def more(app, pool, metrics, tier_data):
        from src.advisor.builds import build_variant_soup, single_copies
        from src.advisor.mana_base import is_castable

        pool = single_copies(pool)
        for family in which(app, pool):
            colors = list(family)
            main, _ = build_variant_soup([c for c in pool if "Land" in c.get("types", []) or is_castable(c, colors, strict=True)], metrics, tier_data)
            yield colors, main

    return more


def careful(app, pool, metrics, tier_data):
    """The last test's decks of the pool's three best families, built with what the mana costs in mind."""
    for main in third.families(app, pool):
        spells = [c for c in main if "Land" not in c.get("types", [])]
        family = next(f for f in FAMILIES if all(fits(c, f) for c in spells))
        yield list(family), main


def fits(card, family):
    from src.advisor.mana_base import is_castable

    return is_castable(card, list(family), strict=True)


def suggesting(more=None):
    """Suggest Deck with the lower charges, and with the builds of more() after its own. Its deck score chooses."""
    def deck(app, pool):
        from src.advisor import builds, deck_scorer

        weights, own = deck_scorer.WEIGHTS, builds.draft_builds
        if any(weights[k] != v for k, v in refit.SHIPPED.items()):
            raise SystemExit("the deck score isn't as this experiment expects it")

        def tried(cards, metrics, tier_data=None):
            made = own(cards, metrics, tier_data)
            n = len(builds.single_copies(cards))
            for colors, main in more(app, cards, metrics, tier_data) if more else ():
                if main:
                    context = builds.BuildContext(tuple(colors), (), n)
                    score, notes = context.score(main, metrics, tier_data)
                    made.append(builds.Build(builds.SOUP, main, context, score, notes))
            return made

        with applied({"src.advisor.deck_scorer.WEIGHTS": {**weights, **refit.REFIT}, "src.advisor.deck_builder.draft_builds": tried}):
            return app.build(pool)

    return deck


EXPERIMENT = Experiment(
    on="pools",
    units=dict.fromkeys(third.build.SETS, 3000),
    arms=(
        Arm("shipped"),
        Arm("charges", deck=Variant(call=suggesting())),
        Arm("all", deck=Variant(call=suggesting(simple(every)))),
        Arm("frequent", deck=Variant(call=suggesting(simple(frequent)))),
        Arm("builder", deck=Variant(call=suggesting(careful))),
        Arm("two", deck=Variant(call=third.build.two)),
        Arm("weaker", deck=Variant(call=third.build.weaker)),
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in more_report.py
)

"""The decks compared, all built from the same pool (PROTOCOL.md)."""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
POOLS = 2000
SIZES = (1, 2, 3)   # splash cards
SPELLS = 23
SPLASH_WEIGHTS = {"splash": -1.5, "splash_spells": -0.4, "missing_fixing": -2.5}   # deck_scorer.WEIGHTS


def best_two(app, pool):
    """(pair, deck) of the app's best build of two colors with no splash."""
    from src.advisor.builds import build_variant_consistency, score_build, single_copies
    from src.advisor.deck_scorer import identify_top_pairs

    pool, best = single_copies(pool), None
    for pair in identify_top_pairs(pool, app.metrics):
        deck = build_variant_consistency(pool, pair, app.metrics)
        score = score_build(deck, pair, len(pool), app.metrics)[0]
        if best is None or score > best[0]:
            best = (score, pair, deck)
    return best[1:] if best else (None, None)


def splash_of(app, pool, pair, size):
    """(color, splash cards, the pair's own spells left) for the best splash of exactly this many cards, or None.

    A card may be splashed as builds.build_variant_greedy has it: one off-color symbol, and a source of its color in the pool. Each must be
    rated above the card it replaces."""
    from src import constants
    from src.advisor.builds import single_copies
    from src.advisor.deck_scorer import get_card_rating
    from src.advisor.mana_base import count_fixing, is_castable
    from src.mana_cost import off_color_requirements

    pool = [c for c in single_copies(pool)]
    sources = count_fixing(pool)
    spells = [c for c in pool if "Land" not in c.get("types", [])]
    own = sorted(((get_card_rating(c, pair, app.metrics), i) for i, c in enumerate(spells) if is_castable(c, pair, strict=True)),
                 key=lambda x: (-x[0], x[1]))
    if len(own) < SPELLS:
        return None  # a short pool: the splash would fill a hole, not replace a card
    worst, best = [r for r, _ in own[SPELLS - size : SPELLS]], None
    for color in constants.CARD_COLORS:
        if color in pair or sources.get(color, 0) < 1:
            continue
        could = sorted(((get_card_rating(c, ["All Decks"], app.metrics), i) for i, c in enumerate(spells)
                        if len(off := off_color_requirements(c, pair)) == 1 and color in off[0]), key=lambda x: (-x[0], x[1]))[:size]
        if len(could) < size or any(new <= old for (new, _), old in zip(could, worst)):
            continue
        gain = sum(r for r, _ in could) - sum(worst)
        if best is None or gain > best[0]:
            best = (gain, color, [spells[i] for _, i in could], [spells[i] for _, i in own[: SPELLS - size]])
    return best[1:] if best else None


def with_lands(app, pool, spells, colors):
    """The deck, with the lands that the app's own splash build would give it."""
    from src.advisor.builds import single_copies
    from src.advisor.mana_base import calculate_dynamic_mana_base, select_useful_lands
    from src.card_utils import overall_win_rate, stack_cards

    lands, room = select_useful_lands(single_copies(pool), colors, app.metrics), 40 - len(spells)
    if len(lands) > room:
        lands = sorted(lands, key=overall_win_rate, reverse=True)[:room]
    basics = calculate_dynamic_mana_base(spells, lands, colors, forced_count=room - len(lands))
    return stack_cards(spells + lands + basics)


def two(app, pool):
    return best_two(app, pool)[1]


def splashed(size):
    """The best two-color deck with its worst cards swapped for a splash, or as it is if the pool has no such splash."""
    def deck(app, pool):
        pair, plain = best_two(app, pool)
        got = splash_of(app, pool, pair, size) if pair else None
        if got is None:
            return plain
        color, cards, own = got
        return with_lands(app, pool, own + cards, [*pair, color])

    return deck


def weaker(app, pool):
    """The best two-color deck with its three best spells left out for the next three in line, or blanks: known worse, a check."""
    from src.advisor.builds import single_copies
    from src.advisor.deck_scorer import get_card_rating
    from src.advisor.mana_base import is_castable

    pair, plain = best_two(app, pool)
    if not pair:
        return plain
    own = sorted((c for c in single_copies(pool) if "Land" not in c.get("types", []) and is_castable(c, pair, strict=True)),
                 key=lambda c: -get_card_rating(c, pair, app.metrics))
    return with_lands(app, pool, own[3 : SPELLS + 3], pair) if len(own) >= SPELLS + 3 else plain


def penalty(share):
    """Suggest Deck with this share of what a splash costs in the deck score."""
    from_ = {**SPLASH_WEIGHTS}

    def deck(app, pool):
        from experiment import applied
        from src.advisor.deck_scorer import WEIGHTS

        if any(WEIGHTS[k] != v for k, v in from_.items()):
            raise SystemExit("the deck score isn't as this experiment expects it")
        with applied({"src.advisor.deck_scorer.WEIGHTS": {**WEIGHTS, **{k: share * v for k, v in from_.items()}}}):
            return app.build(pool)

    return deck


EXPERIMENT = Experiment(
    on="pools",
    units=dict.fromkeys(SETS, POOLS),
    arms=(
        Arm("shipped"),
        Arm("half", deck=Variant(call=penalty(0.5))),
        Arm("none", deck=Variant(call=penalty(0.0))),
        Arm("two", deck=Variant(call=two)),
        *(Arm(f"splash-{k}", deck=Variant(call=splashed(k))) for k in SIZES),
        Arm("weaker", deck=Variant(call=weaker)),
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in splash_report.py
)

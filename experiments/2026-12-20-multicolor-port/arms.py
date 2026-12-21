"""The arms of the multicolor ranking test (PROTOCOL.md), shared by its three
experiment files. Like every experiment file for Tools/Experiments, this must
not import src at the top: compare.py reads it without a copy of the app.
"""

import json
import os

from experiment import Arm, Variant

HERE = os.path.dirname(os.path.abspath(__file__))

# Pools a set, from the counts made before any build (PROTOCOL.md, Pools).
# CAST adds unused drafts from the judges' training to TDM's and SNC's: the
# simulator learned nothing from them.
with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
    _sizes = json.load(f)
SIZES, CAST = _sizes["pools"], _sizes["cast"]

# Fresh drafts, outside the judges' training, where real results sided with bestC+.
PRIMARY = ("TDM", "SNC")
# Drafts no earlier sample used, the judges' training allowed, as in 2B and the
# V3 confirmation: few of these sets have any other drafts left.
GUARD = tuple(sorted(s for s in SIZES if s not in PRIMARY))

# The deck score's weights in 4.37 (src/advisor/deck_scorer.py). The tests
# check that the app still has them.
SHIPPED_WEIGHTS = {
    "card_quality": 12.0,
    "splash": -1.5,
    "splash_spells": -0.4,
    "three_colors": -3.3,
    "four_colors": -5.0,
    "missing_fixing": -2.5,
    "missing_spells": -10.0,
}
# What the deck score charges for colors beyond two.
COLOR_TERMS = ("splash", "splash_spells", "three_colors", "four_colors")


def scaled(factor):
    """The shipped weights with the color terms times `factor`."""
    return {k: w * factor if k in COLOR_TERMS else w for k, w in SHIPPED_WEIGHTS.items()}


def supported_score(deck, colors, pool_size, metrics, tier_data=None, splash_colors=()):
    """
    calculate_holistic_score, with the color terms charged only for the share
    of fixing the deck lacks.

    The deck score already counts fixing cards short of one per color beyond
    the first (missing_fixing). Here a deck with all of them pays nothing for
    its extra colors, one with none pays the full price as now, and one in
    between pays its share. Decks of two colors or fewer are unchanged.
    """
    from src.advisor import deck_scorer as s

    score, notes = s.calculate_holistic_score(deck, colors, pool_size, metrics, tier_data, splash_colors)
    if not deck or len(colors) <= 2:
        return score, notes
    f = s.deck_features(deck, colors, pool_size, metrics, tier_data, splash_colors)
    if f is None:
        return score, notes
    share = min(1.0, f["missing_fixing"] / (len(colors) - 1))
    raw = s.BASE_SCORE + sum(w * f[k] * (share if k in COLOR_TERMS else 1.0) for k, w in s.WEIGHTS.items())
    return max(0.0, raw), notes


def best_by_c_plus(app, pool):
    """Of every deck Suggest Deck builds, the one judge C+ rates highest
    (Tools/Experiments/example.py)."""
    from judges import Judge

    builds = [b["deck_cards"] for b in app.builds(pool)]
    if not builds:
        return None
    wins = Judge("C+").win([app.facts(deck, len(pool)) for deck in builds])
    return builds[int(wins.argmax())]


# In order of simplicity: the first that passes is the one to port.
ARMS = (
    Arm("shipped"),
    Arm("no color terms", deck=Variant(settings={"src.advisor.deck_scorer.WEIGHTS": scaled(0.0)})),
    Arm("half color terms", deck=Variant(settings={"src.advisor.deck_scorer.WEIGHTS": scaled(0.5)})),
    # deck_builder imported calculate_holistic_score by name, so it is
    # replaced there, for Suggest Deck alone.
    Arm("supported", deck=Variant(settings={"src.advisor.deck_builder.calculate_holistic_score": supported_score})),
    Arm("bestC+", deck=Variant(call=best_by_c_plus)),
)

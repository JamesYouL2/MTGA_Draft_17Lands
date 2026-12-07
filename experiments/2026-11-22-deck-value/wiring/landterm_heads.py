"""Build the land-term head of wiring/LANDTERM.md from a copy of the wiring.

    python landterm_heads.py WIRING_COPY OUT_COPY CONSTS_JSON

WIRING_COPY holds src/ at the wiring (1a41b0d). OUT_COPY gets the same src/
with a land credit added to deck value (src/advisor/deck_value.py): each build's
deck score gains, for every nonbasic land copy in a deck of one or two colors,

    SEEN x (IWD of the land - BASIC_IWD) x points per win-rate point

with SEEN and BASIC_IWD from CONSTS_JSON (landterm_consts.py, half A). Nothing
else changes: Suggest Deck, the deck score and the advisor's blend are the
wiring's.
"""

import json
import os
import shutil
import sys

OLD_SCORE = """            score_build(deck, colors, len(full), metrics, splash, tier_data)[0]
            for deck, colors, splash in builds"""
NEW_SCORE = """            score_build(deck, colors, len(full), metrics, splash, tier_data)[0]
            + land_points(deck, colors)
            for deck, colors, splash in builds"""

OLD_IMPORT = "from src.advisor.deck_scorer import identify_top_pairs\n"
NEW_IMPORT = """import math

from src import constants
from src.advisor.deck_builder import active_deck_colors
from src.advisor.deck_scorer import (
    WIN_LOG_ODDS_AT_BASE,
    WIN_LOG_ODDS_PER_POINT,
    identify_top_pairs,
)
from src.mana_cost import mana_color_demand
from src.utils import normalize_color_string
"""

LAND_TERM = '''

# Land credit (experiments/2026-11-22-deck-value/wiring/LANDTERM.md). The deck
# score gives a nonbasic land nothing in a deck of one or two colors. A copy
# that takes a basic's slot changes the deck's game win rate by about
# p x (IWD of the land - IWD of a basic), p the share of copies seen in a game.
# 17Lands publishes no ratings for basics, so their IWD and p are constants,
# measured on two-color decks with no splash.
LAND_SEEN = {seen!r}
LAND_BASIC_IWD = {basic!r}
_W0 = 1.0 / (1.0 + math.exp(-WIN_LOG_ODDS_AT_BASE))
# Deck-score points per point of game win rate, at an average deck.
LAND_POINTS_PER_WIN_POINT = 1.0 / (100.0 * _W0 * (1.0 - _W0) * WIN_LOG_ODDS_PER_POINT)


def _land_iwd(card, key):
    """The land's IWD in decks of key's colors, else in all decks; None if unrated."""
    groups = card.get("deck_colors", {{}})
    for group in (key, "All Decks"):
        stats = groups.get(group) or {{}}
        if float(stats.get("gihwr") or 0.0) > 0.0 and float(stats.get("gnswr") or 0.0) > 0.0:
            return float(stats.get("iwd") or 0.0)
    return None


def land_points(deck, colors):
    """Deck-score points for the deck's nonbasic lands, in a deck of one or two colors."""
    spells = [c for c in deck if "Land" not in c.get("types", [])]
    active = active_deck_colors(mana_color_demand(spells, colors))
    if not 1 <= len(active) <= 2:
        return 0.0
    key = normalize_color_string("".join(active))
    total = 0.0
    for card in deck:
        types = card.get("types", [])
        if "Land" not in types or "Basic" in types or card.get("name") in constants.BASIC_LANDS:
            continue
        iwd = _land_iwd(card, key)
        if iwd is not None:
            total += card.get("count", 1) * LAND_SEEN * (iwd - LAND_BASIC_IWD)
    return total * LAND_POINTS_PER_WIN_POINT
'''


def build(src_root, out_root, consts):
    if os.path.exists(out_root):
        shutil.rmtree(out_root)
    shutil.copytree(src_root, out_root)
    path = os.path.join(out_root, "src", "advisor", "deck_value.py")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for old, new in ((OLD_SCORE, NEW_SCORE), (OLD_IMPORT, NEW_IMPORT)):
        assert text.count(old) == 1, f"expected once in deck_value.py: {old!r}"
        text = text.replace(old, new)
    text += LAND_TERM.format(seen=float(consts["seen"]), basic=float(consts["basic_iwd"]))
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        raise SystemExit(__doc__)
    with open(argv[2], encoding="utf-8") as f:
        consts = json.load(f)
    build(argv[0], argv[1], consts)


if __name__ == "__main__":
    main()

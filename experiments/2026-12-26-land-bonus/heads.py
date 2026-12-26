"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, VALUE, LANDS = "engine.py", "deck_value.py", "land_value.py"

# What a nonbasic land adds over a basic, from ../2026-12-26-land-value/credit.json.
LAND_CODE = '''
import re

from src.card_utils import overall_win_rate
from src.constants import BASIC_LANDS

# Win-rate points a copy adds to a deck of two colors in place of a basic:
# (the kind's mean, points for each point of IWD, the kind's mean IWD).
LAND_POINTS = {
    "dual": (0.177, 0.114, 0.74),
    "fetch": (0.132, 0.0, 0.0),
    "one": (0.279, 0.215, 0.96),
    "none": (0.222, 0.251, 0.38),
}
CARD_SD_POINTS = 0.65  # what one SD of one card's win rate adds to a deck
BASIC_NAMES = {"Plains": "W", "Island": "U", "Swamp": "B", "Mountain": "R", "Forest": "G"}


def land_makes(card):
    """(colors the land makes or fetches, is it a fetch)."""
    text = card.get("oracle_text") or ""
    out, fetch = set(), False
    for clause in re.split(r"[\\n.]", text):
        if re.search(r"\\badd\\b", clause, re.I):
            out |= set(re.findall(r"\\{([WUBRG])\\}", re.split(r"\\badd\\b", clause, maxsplit=1, flags=re.I)[1]))
            if re.search(r"any (one )?color|any type", clause, re.I) and "only" not in text:
                out |= set("WUBRG")
        if re.search(r"search your library", clause, re.I):
            named = {c for w, c in BASIC_NAMES.items() if re.search(rf"\\b{w}\\b", clause)}
            if named or re.search(r"basic land", clause, re.I):
                out |= named or set("WUBRG")
                fetch = True
    return out, fetch


def land_points(card, colors=()):
    """Win-rate points a copy adds in place of a basic, or None if not a nonbasic land.
    colors are the deck's; with fewer than two, or for a land outside them, its own count."""
    types = card.get("types", [])
    if "Land" not in types or "Basic" in types or card.get("name") in BASIC_LANDS or card.get("mana_cost"):
        return None
    made, fetch = land_makes(card)
    useful = made & set(colors)
    if len(colors) < 2 or not useful:
        useful = made
    kind = ("fetch" if fetch else "dual") if len(useful) >= 2 else "one" if useful else "none"
    mean, slope, usual = LAND_POINTS[kind]
    stats = card.get("deck_colors", {}).get("All Decks", {})
    rated = stats.get("gihwr") and stats.get("iwd") is not None
    return mean + (slope * (float(stats["iwd"]) - usual) if rated else 0.0)
'''
RATE = '''

def land_rate(card, colors, mean, std):
    """The win rate of the spell that would add as much to a deck as this land, or 0."""
    points = land_points(card, colors)
    return 0.0 if points is None else mean + points / CARD_SD_POINTS * std
'''

# Value to the deck counts what a build's lands add. A land worth less than a basic is left out.
BONUS = [
    (VALUE, "            score_build(deck, colors, len(full), metrics, splash, tier_data)[0]\n",
     "            score_build(deck, colors, len(full), metrics, splash, tier_data)[0]\n            + _land_score(deck, colors)\n"),
    (VALUE, "def _single_copies(cards):\n", '''def _land_score(deck, colors):
    """Deck score points for the nonbasic lands of a deck of one or two colors.
    The deck score prices the others' fixing."""
    spells = [c for c in deck if "Land" not in c.get("types", [])]
    active = active_deck_colors(mana_color_demand(spells, colors))
    if not 1 <= len(active) <= 2:
        return 0.0
    points = ((land_points(c, active), c.get("count", 1)) for c in deck)
    return 0.80 * sum(max(0.0, p) * n for p, n in points if p is not None)


def _single_copies(cards):
'''),
    (VALUE, "from src.advisor.deck_builder import (\n", "from src.advisor.deck_builder import (\n    active_deck_colors,\n"),
    (VALUE, "from src.advisor.deck_scorer import identify_top_pairs\n",
     "from src.advisor.deck_scorer import identify_top_pairs\nfrom src.advisor.land_value import land_points\nfrom src.mana_cost import mana_color_demand\n"),
]
# Only what a land adds beyond the user's bar: ordinary duals get nothing.
BAR = 0.20
STRONG = [(f, a, b.replace("max(0.0, p)", f"max(0.0, p - {BAR})")) for f, a, b in BONUS]
# A land's own rating: the spell that adds as much to a deck, not its win rate in hand.
RATING = [
    (ENGINE, "                raw_gihwr = overall_win_rate(card)\n",
     "                as_spell = land_rate(card, self.main_colors[:2], self.global_mean, self.global_std)\n"
     "                raw_gihwr = as_spell or overall_win_rate(card)\n"),
    (ENGINE, "                base_score = self._calculate_base_score(card)\n",
     "                base_score = self._score_from_wr(as_spell) if as_spell else self._calculate_base_score(card)\n"),
]
ALONE = [(ENGINE, "logger = logging.getLogger(__name__)\n", LAND_CODE + RATE + "\n\nlogger = logging.getLogger(__name__)\n")]
SHARED = [(ENGINE, "from src.advisor.deck_value import marginal_values\n",
           "from src.advisor.deck_value import marginal_values\nfrom src.advisor.land_value import land_rate\n")]


def weight(x):
    return [(ENGINE, "    DECK_VALUE_WEIGHT = 1.0\n", f"    DECK_VALUE_WEIGHT = {x}\n")]


WEIGHTS = {"w0.5": 0.5, "w1.5": 1.5, "w2": 2.0}
HEADS = {
    "bonus": BONUS,
    "strong": STRONG,
    "rating": RATING + ALONE,
    "both": BONUS + RATING + SHARED,
    **{h: weight(x) for h, x in WEIGHTS.items()},
    "both-w0.5": BONUS + RATING + SHARED + weight(0.5),
    "both-w1.5": BONUS + RATING + SHARED + weight(1.5),
}
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"
HEADS["gihwr-only"] = [(ENGINE, FINAL, FINAL + "                final_score = raw_gihwr\n")] + weight(0.0)


def edit(texts, head):
    """{file: text} with the head's edits made."""
    texts = dict(texts)
    for name, old, new in HEADS[head]:
        n = texts[name].count(old)
        if n != 1:
            raise SystemExit(f"{head}: {old!r} matches {n} times in {name}")
        texts[name] = texts[name].replace(old, new)
    if any("land_value" in new for _, _, new in HEADS[head]):
        texts[LANDS] = '"""What a nonbasic land adds over a basic."""\n' + LAND_CODE + RATE
    return texts


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    folder = os.path.join(out_parent, "src", "advisor")
    texts = {}
    for name in (ENGINE, VALUE):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            texts[name] = f.read()
    for name, text in edit(texts, head).items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])

"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, VALUE = "engine.py", "deck_value.py"

# An empty slot of the deck counts as a replacement-level card at every pick:
# always a full deck of fillers, each rated some SDs below the set's mean.
LEVELS = (0.0, 0.3, 0.6, 0.9, 1.2, 1.8)
MEASURED = 0.6  # the 23rd spell of drafters' decks
ALWAYS = (VALUE, "    return max(0, round(DECK_SPELLS * (PICKS - 1 - pool_size) / PICKS))\n",
          "    return DECK_SPELLS\n")


def replace(level):
    return [
        ALWAYS,
        (VALUE, "    mean = 0.0\n    if metrics:\n        mean, _ = metrics", "    mean = std = 0.0\n    if metrics:\n        mean, std = metrics"),
        (VALUE, "    gihwr = mean or FILLER_GIHWR_FALLBACK\n",
         f"    gihwr = (mean or FILLER_GIHWR_FALLBACK) - {level} * (std or 4.0)\n"),
    ]


# A card can't make the pool's best deck worse: values below zero count as zero.
FLOOR = (ENGINE, "            name: value for name, value in values.items()\n",
         "            name: max(0.0, value) for name, value in values.items()\n")
# Deck score points on the card score's own scale, not stretched to the pack's
# spread. One SD of one card's win rate is 15 points of card score and 12/23 of
# a deck score point.
POINTS = (ENGINE, "            shift = step * (values.get(rec.card_name, mean) - mean) / spread\n",
          "            shift = 15.0 * 23 / 12 * (values.get(rec.card_name, mean) - mean)\n")

# A nonbasic land takes a basic's slot, so a basic is its replacement: the land
# term of ../2026-11-22-deck-value/wiring/LANDTERM.md with its measured
# constants, times a weight.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "2026-11-22-deck-value", "wiring"))
import landterm_heads as land  # noqa: E402

LAND_CONSTS = {"seen": 0.428, "basic": -1.84}


def lands(weight):
    return [
        (VALUE, land.OLD_SCORE, land.NEW_SCORE.replace("+ land_points", f"+ {weight} * land_points")),
        (VALUE, "from src import constants\n", ""),
        (VALUE, land.OLD_IMPORT, land.NEW_IMPORT),
        (VALUE, "def make_fillers(", land.LAND_TERM.format(**LAND_CONSTS).lstrip() + "\n\ndef make_fillers("),
    ]


FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"

HEADS = {"floor": [FLOOR], "points": [POINTS]}
for x in LEVELS:
    HEADS[f"r{x}"] = replace(x)
    HEADS[f"r{x}-points"] = replace(x) + [POINTS]
    for w, name in ((1.0, "lands"), (0.5, "halflands")):
        HEADS[f"r{x}-{name}"] = replace(x) + lands(w)
        HEADS[f"r{x}-{name}-points"] = replace(x) + lands(w) + [POINTS]
# Stage 2 (STAGE2.md): the two that passed stage 1, together.
HEADS["r0.0-floor"] = replace(0.0) + [FLOOR]
# Known worse (power check): the card's overall win rate and nothing else.
HEADS["gihwr-only"] = [
    (ENGINE, FINAL, FINAL + "                final_score = raw_gihwr\n"),
    (ENGINE, "    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 0.0\n"),
]


def edit(texts, head):
    """{file: text} with the head's edits made."""
    texts = dict(texts)
    for name, old, new in HEADS[head]:
        n = texts[name].count(old)
        if n != 1:
            raise SystemExit(f"{head}: {old!r} matches {n} times in {name}")
        texts[name] = texts[name].replace(old, new)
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

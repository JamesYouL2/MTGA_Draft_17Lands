"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

The app's stand-in card for an empty slot is rated at the set's mean. Each head
rates it at the mean plus filler_level() standard deviations.
Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, VALUE = "engine.py", "deck_value.py"

FIXED = {"down15": -0.15, "up15": 0.15, "up30": 0.30, "up45": 0.45}

# What fills a slot still empty after t cards (fill_level.py): flat, then falling.
PICKS_LEFT = '''
    return min(0.18, 0.18 - 0.04 * (len(copies) - 27.5))
'''

# The same, moved by how many above-average cards the pool holds in its best color
# pair: (cards taken, usual number, SDs the level moves for each one more).
POOL = '''
    from src.card_utils import overall_win_rate

    taken = len(copies)
    level = min(0.18, 0.18 - 0.04 * (taken - 27.5))
    mean, _ = metrics.get_metrics("All Decks", constants.DATA_FIELD_GIHWR_ESTIMATE)
    good = [
        set(c.get("colors", []))
        for c in copies
        if "Land" not in c.get("types", []) and overall_win_rate(c) > (mean or FILLER_GIHWR_FALLBACK)
    ]
    held = max(
        sum(colors <= {a, b} for colors in good)
        for a in constants.CARD_COLORS for b in constants.CARD_COLORS if a < b
    )
    table = [(0, 0.0, 0.13), (7, 3.85, 0.101), (14, 5.24, 0.084), (21, 8.64, 0.071),
             (28, 10.11, 0.061), (35, 13.22, 0.058), (42, 13.5, 0.058)]
    for (t0, usual0, each0), (t1, usual1, each1) in zip(table, table[1:]):
        if taken <= t1 or t1 == table[-1][0]:
            at = min(1.0, (taken - t0) / (t1 - t0))
            return level + (each0 + at * (each1 - each0)) * (held - usual0 - at * (usual1 - usual0))
'''


def level(body):
    return [
        (VALUE, "def make_fillers(count, metrics):\n",
         f'def filler_level(copies, metrics):\n    """The stand-in card\'s rating, in SDs from the set\'s mean."""{body}\n\n'
         "def make_fillers(count, metrics, level=0.0):\n"),
        (VALUE, "    mean = 0.0\n    if metrics:\n        mean, _ = metrics", "    mean = std = 0.0\n    if metrics:\n        mean, std = metrics"),
        (VALUE, "    gihwr = mean or FILLER_GIHWR_FALLBACK\n", "    gihwr = (mean or FILLER_GIHWR_FALLBACK) + level * (std or 4.0)\n"),
        (VALUE, "make_fillers(DECK_SPELLS, metrics)", "make_fillers(DECK_SPELLS, metrics, filler_level(copies, metrics))"),
    ]


HEADS = {name: level(f"\n    return {x}\n") for name, x in FIXED.items()}
HEADS["picks-left"], HEADS["pool"] = level(PICKS_LEFT), level(POOL)
# Known worse (power check): the card's overall win rate and nothing else.
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"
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

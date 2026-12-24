"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once.
"""

import os
import shutil
import sys

ENGINE, SCORER = "engine.py", "deck_scorer.py"

LANE = (ENGINE, "        return main_colors[:3], color_counts\n",
        "        seen = [\n"
        "            color for c in self.pool if \"Land\" not in c.get(\"types\", [])\n"
        "            for color in c.get(\"colors\", []) if color in color_counts\n"
        "        ]\n"
        "        # dict.fromkeys keeps the order of the picks, and sorted keeps it on ties.\n"
        "        lane = sorted(dict.fromkeys(seen), key=lambda color: -color_counts[color])\n"
        "        return lane[:2], color_counts\n")
BLEND = (SCORER, "        return (arch_wr * 0.7) + (global_wr * 0.3)\n", "        return arch_wr\n")
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"

HEADS = {
    "count-lane": [LANE],
    "pair-only": [BLEND],
    "both": [LANE, BLEND],
    # Known worse (power check): the card's overall win rate and nothing else.
    "gihwr-only": [
        (ENGINE, FINAL, FINAL + "                final_score = raw_gihwr\n"),
        (ENGINE, "    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 0.0\n"),
    ],
}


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
    for name in (ENGINE, SCORER):
        with open(os.path.join(folder, name), encoding="utf-8") as f:
            texts[name] = f.read()
    for name, text in edit(texts, head).items():
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])

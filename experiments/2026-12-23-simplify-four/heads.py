"""Build this experiment's heads from a copy of the app (main at 4.38 with #309
and #320 merged).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit must match exactly once. Only scores change: the reasons shown with a
card stay as they are.
"""

import os
import shutil
import sys

ENGINE, VALUE = "engine.py", "deck_value.py"

RAMP = (ENGINE, "            arch_weight = (\n"
                "                self.ARCH_WEIGHT_START\n"
                "                + (ramp_pick / self.ARCH_RAMP_PICKS) * self.ARCH_WEIGHT_RAMP\n"
                "            )\n", "            arch_weight = 1.0\n")
IWD = (ENGINE, "power_bonus = max(0, z_score * 10 * iwd_mult) if", "power_bonus = max(0, z_score * 10) if")
ONLANE = (ENGINE, "                    base_score *= 1.1\n", "                    base_score *= 1.0\n")
CURVE = (VALUE, "        builds.append((build_variant_curve(full, pair, metrics, tier_data), pair, ()))\n", "")
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"

HEADS = {
    # The card's win rate in the lane's pair, at every pick, in place of a weight
    # that grows from 0.65 to 1.3 on how much better it does there.
    "no-ramp": [RAMP],
    # The x1.15 on the power bonus of a card with a high IWD, gone.
    "no-iwd": [IWD],
    # The x1.1 for a card castable in the lane, gone.
    "no-onlane": [ONLANE],
    # The 24-spell "curve" build, gone from value to the deck. Suggest Deck
    # keeps its own.
    "no-curve": [CURVE],
    "all-four": [RAMP, IWD, ONLANE, CURVE],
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


def read(parent):
    out = {}
    for name in (ENGINE, VALUE):
        with open(os.path.join(parent, "src", "advisor", name), encoding="utf-8") as f:
            out[name] = f.read()
    return out


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    for name, text in edit(read(src_parent), head).items():
        with open(os.path.join(out_parent, "src", "advisor", name), "w", encoding="utf-8") as f:
            f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])

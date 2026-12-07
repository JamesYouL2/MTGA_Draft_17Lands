"""Build the ablation heads of wiring/ABLATE.md and OFFCOLOR.md from a copy of the wiring's src/.

    python abl_heads.py SRC_PARENT OUT_PARENT HEAD

SRC_PARENT holds src/ at the wiring (1a41b0d); OUT_PARENT/src/ is written with
HEAD's edits to src/advisor/engine.py. Each edit must match exactly once.
"""

import os
import shutil
import sys

NO_OFFCOLOR = (
    "        top_2_lane = self.main_colors[:2]\n",
    "        return 1.0, \"\"  # ablation: no off-color multipliers\n"
    "        top_2_lane = self.main_colors[:2]\n",
)
WEIGHT_2 = ("    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 2.0\n")
NO_POWER = (
    "power_bonus = max(0, z_score * 10 * iwd_mult) if z_score > 0.5 else 0\n",
    "power_bonus = 0  # ablation: no power bonus or IWD premium\n",
)
ONLANE_OLD = "                    base_score *= 1.1\n"
ONLANE_NEW = "                    pass  # ablation: no on-lane bonus\n"

# OFFCOLOR.md: the off-color rules simplified. Packs 2-3 only (pack 1 returns
# before this); every off-color card gets one multiplier, or one by pip count.
OFF_ANCHOR = "        if not is_on_lane:\n"


def flat(x):
    return (OFF_ANCHOR, OFF_ANCHOR + f'            return {x}, "Off-Color"  # simplification: one multiplier\n')


PIPS = (OFF_ANCHOR, OFF_ANCHOR + '            return (0.3 if off_color_pips == 1 else 0.01), "Off-Color"'
        '  # simplification: by pips\n')

HEADS = {
    "flat-0.02": [flat(0.02)],
    "flat-0.10": [flat(0.10)],
    "flat-0.30": [flat(0.30)],
    "pips": [PIPS],
    "no-offcolor": [NO_OFFCOLOR],
    "no-offcolor-w2": [NO_OFFCOLOR, WEIGHT_2],
    "no-onlane": [(ONLANE_OLD, ONLANE_NEW)],
    "no-offcolor-onlane": [NO_OFFCOLOR, (ONLANE_OLD, ONLANE_NEW)],
    "no-power": [NO_POWER],
}


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    path = os.path.join(out_parent, "src", "advisor", "engine.py")
    with open(path, encoding="utf-8") as f:
        text = f.read()
    for old, new in HEADS[head]:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{head}: {old!r} matches {n} times")
        text = text.replace(old, new)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])

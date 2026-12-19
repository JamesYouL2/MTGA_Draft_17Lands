"""Build this experiment's heads from a copy of 4.36's src/ (bb9b8bf).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit to src/advisor/engine.py must match exactly once.
"""

import os
import shutil
import sys

ONE = '            return 0.3, "Off-Color"  # one multiplier from pack 2\n'
OFF_LANE = "        if not is_on_lane:\n"
DOUBLE_PIP = "                return 0.01, self.DOUBLE_PIP_REASON\n"
GUARD = "if not is_basic_land and cast_reason != self.DOUBLE_PIP_REASON:\n"
SCORE = "                    (base_score + power_bonus) * cast_mult * role_mult\n                )\n"

HEADS = {
    # Every off-color card from pack 2: 0.30, and deck value applies to it.
    "flat": [(OFF_LANE, OFF_LANE + ONE)],
    # The same, but 4.36's double-pip rule stays: 0.01 and no deck value.
    "flat-guard": [(DOUBLE_PIP, DOUBLE_PIP + ONE)],
    # 4.36's rules, with deck value applied to double-pip cards too (as in #294).
    "noguard": [(GUARD, "if not is_basic_land:\n")],
    # Known worse (power check): the card's overall win rate and nothing else.
    "gihwr-only": [
        (SCORE, SCORE + "                final_score = raw_gihwr\n"),
        ("    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 0.0\n"),
    ],
}


def edit(text, head):
    for old, new in HEADS[head]:
        n = text.count(old)
        if n != 1:
            raise SystemExit(f"{head}: {old!r} matches {n} times")
        text = text.replace(old, new)
    return text


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    path = os.path.join(out_parent, "src", "advisor", "engine.py")
    with open(path, encoding="utf-8") as f:
        text = edit(f.read(), head)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


if __name__ == "__main__":
    build(*sys.argv[1:4])

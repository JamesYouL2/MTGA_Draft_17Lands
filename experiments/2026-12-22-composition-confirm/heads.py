"""Build this experiment's heads from a copy of 4.37's src/ (71ef332).

    python heads.py SRC_PARENT OUT_PARENT HEAD

Each edit to src/advisor/engine.py must match exactly once. Only the score
changes: the reasons shown with a card stay as they are.
"""

import os
import shutil
import sys

POWER = "                power_bonus = max(0, z_score * 10 * iwd_mult) if z_score > 0.5 else 0\n"
ROLE = ("                role_mult, role_reason = self._calculate_composition_bonus(\n"
        "                    card, pack_number\n"
        "                )\n")
SCORE = "                    (base_score + power_bonus) * cast_mult * role_mult\n                )\n"

NO_POWER = (POWER, POWER + "                power_bonus = 0\n")
NO_ROLE = (ROLE, ROLE + "                role_mult = 1.0\n")

HEADS = {
    # Step 2's bonus for a card well above the pack's mean win rate, gone.
    "no-power": [NO_POWER],
    # Step 5's multipliers for creatures, fixing, removal and 2-drops, gone.
    "no-composition": [NO_ROLE],
    # Both gone.
    "neither": [NO_POWER, NO_ROLE],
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

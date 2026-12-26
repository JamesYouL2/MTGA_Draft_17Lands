"""Build this experiment's heads from a copy of the app (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_PARENT HEAD

The app already pays for what a land adds beyond 0.20 points. A head moves that bar.
"""

import os
import shutil
import sys

BARS = {"b0.05": 0.05, "b0.10": 0.10, "b0.15": 0.15, "b0.30": 0.30}
FINAL = "                final_score = (base_score + power_bonus) * cast_mult\n"
HEADS = {h: [("land_value.py", "ORDINARY_LAND_POINTS = 0.20\n", f"ORDINARY_LAND_POINTS = {x}\n")] for h, x in BARS.items()}
HEADS["gihwr-only"] = [
    ("engine.py", FINAL, FINAL + "                final_score = raw_gihwr\n"),
    ("engine.py", "    DECK_VALUE_WEIGHT = 1.0\n", "    DECK_VALUE_WEIGHT = 0.0\n"),
]


def build(src_parent, out_parent, head):
    shutil.copytree(os.path.join(src_parent, "src"), os.path.join(out_parent, "src"))
    for name, old, new in HEADS[head]:
        path = os.path.join(out_parent, "src", "advisor", name)
        with open(path, encoding="utf-8") as f:
            text = f.read()
        if text.count(old) != 1:
            raise SystemExit(f"{head}: {old!r} matches {text.count(old)} times in {name}")
        with open(path, "w", encoding="utf-8") as f:
            f.write(text.replace(old, new))


if __name__ == "__main__":
    build(*sys.argv[1:4])

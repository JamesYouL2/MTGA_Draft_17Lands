"""The three passing deck builder changes, one on top of the other (PROTOCOL.md).

    python heads.py SRC_PARENT OUT_FOLDER
"""

import importlib.util
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("first_heads", os.path.join(HERE, "..", "2026-12-25-deck-rules", "heads.py"))
first = importlib.util.module_from_spec(spec)
spec.loader.exec_module(first)

SPLASH = first.HEADS["splash-by-rating"]
BONUS = first.HEADS["no-soup-bonus"]
# rare-gone, with its spell count edit moved to the new splash code.
RARE = first.HEADS["rare-gone"][:3] + [(first.B, "len(deck_spells) < 20 or not any(", "not any(", 1)]
HEADS = {
    "splash": SPLASH,
    "splash+soup": SPLASH + BONUS,
    "splash+soup+rare": SPLASH + BONUS + RARE,
    "splash+rare": SPLASH + RARE,
    "best-card-out": first.HEADS["best-card-out"],
}
first.HEADS.update(HEADS)


def main(src, out):
    for head in HEADS:
        to = os.path.join(out, head)
        shutil.copytree(os.path.join(src, "src"), os.path.join(to, "src"))
        folder = os.path.join(to, "src", "advisor")
        texts = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in (first.B, first.C, first.M)}
        for name, text in first.edited(texts, head).items():
            with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
                f.write(text)
    print(f"{len(HEADS)} copies in {out}")


if __name__ == "__main__":
    main(*sys.argv[1:3])

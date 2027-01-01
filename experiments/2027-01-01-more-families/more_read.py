"""What a set's own game results say of trying more families: ../2027-01-01-splash-build/splash_read.py on this experiment's arms.

    python more_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-player-*.json.gz --out read/KTK-player.json

It adds what each arm's decks are: two colors, a splash (1 to 3 spells outside the top two colors), three colors, or four and more.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
import splash_read  # noqa: E402

# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
PAIRS = (("weaker", "two"), ("all", "charges"), ("frequent", "charges"), ("all", "frequent"), ("builder", "charges"), ("all", "builder"),
         ("charges", "shipped"), ("all", "shipped"), ("frequent", "shipped"))
MODULES = (splash_read, splash_read.three_read, splash_read.one_read, splash_read.lean_read, splash_read.set_read)
for module in MODULES:
    module.PAIRS = PAIRS
splash_read.SPLASHES = ()
KINDS = ("two", "splash", "three", "more")
WHAT = {}
plain = splash_read.set_read.simulated


def kind(off, colors):
    return "two" if off < 1 else "splash" if off <= 3 else "three" if colors <= 3 else "more"


def counted(D, *args):
    """set_read.simulated, and how many of each arm's decks are of each kind."""
    out, off, colors = plain(D, *args), D.names.index("off2_spells"), D.names.index("n_colors")
    for arm, decks in out.items():
        kinds = [kind(d[0][off], d[0][colors]) for d in decks if d is not None]
        WHAT[arm] = {k: kinds.count(k) for k in KINDS}
    return out


splash_read.set_read.simulated = counted


def main():
    splash_read.main()
    path = sys.argv[sys.argv.index("--out") + 1]
    with open(path, encoding="utf-8") as f:
        out = json.load(f)
    out["what"] = WHAT
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()

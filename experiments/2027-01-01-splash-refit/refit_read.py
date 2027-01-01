"""What a set's own game results say of the refitted charges: ../2027-01-01-splash-build/splash_read.py on this experiment's arms.

    python refit_read.py --src APP --set KTK --prep prep/KTK --graded graded/KTK-player-*.json.gz --out read/KTK-player.json

It adds how many of each arm's decks have a splash (1 to 3 spells outside the top two colors), how many have four or more such spells, and the
fixing cards a whole pool and a shipped deck have.
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2027-01-01-splash-build"))
import splash_read  # noqa: E402

# The first pair is the one read with dealt results, so it must be one that changes decks in every set.
PAIRS = (("weaker", "two"), ("refit", "shipped"), ("everywhere", "shipped"), ("everywhere", "refit"), ("fixers", "shipped"), ("refit", "fixers"))
MODULES = (splash_read, splash_read.three_read, splash_read.one_read, splash_read.lean_read, splash_read.set_read)
for module in MODULES:
    module.PAIRS = PAIRS
splash_read.SPLASHES = ()
OFF = {}
plain = splash_read.set_read.simulated


def counted(D, *args):
    """set_read.simulated, and each arm's share of decks by spells outside the top two colors."""
    out, j = plain(D, *args), D.names.index("off2_spells")
    for arm, decks in out.items():
        off = [d[0][j] for d in decks if d is not None]
        OFF[arm] = {"decks": len(off), "splash": sum(1 <= x <= 3 for x in off), "more": sum(x > 3 for x in off)}
    return out


splash_read.set_read.simulated = counted


def fixing(app, units):
    """Mean fixing cards of the whole pools and of the shipped decks. app: lab.App."""
    from src.advisor.mana_base import ManaSourceAnalyzer

    def count(cards):
        of = {c["name"]: c for c in app.cards(sorted(cards))}
        return ManaSourceAnalyzer([{**of[n], "count": k} for n, k in cards.items() if n in of and "Basic" not in of[n].get("types", [])]).total_fixing_cards

    return {k: sum(count(u["shipped"][k]) for u in units) / len(units) for k in ("pool", "cards")}


def main():
    splash_read.main()
    import lab

    at = lambda k: sys.argv[sys.argv.index(k) + 1]  # noqa: E731
    path, files = at("--out"), sys.argv[sys.argv.index("--graded") + 1 :]
    files = files[: next((i for i, x in enumerate(files) if x.startswith("--")), len(files))]
    with open(path, encoding="utf-8") as f:
        out = json.load(f)
    out["off"] = OFF
    out["fixing"] = fixing(lab.App(os.path.join(at("--prep"), "ratings_a.json.gz")), [u for p in files for u in lab.read(p)["units"].values()])
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()

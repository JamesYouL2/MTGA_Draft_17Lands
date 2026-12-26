"""Read an earlier run's saved drafts again with this experiment's land credit (PROTOCOL.md).

    python reread.py --run level|value --credit credit.json (the run's report options)

credit.json: {kind: {"mean": points a copy, "slope": per point of IWD or 0, "iwd": the kind's mean IWD}}.
As before, only decks of one or two colors get it; the deck score prices the others' fixing.
"""

import argparse
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import value as v  # noqa: E402


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def credit_of(card, colors, credit):
    """Win-rate points a copy of the land adds to a deck of these main colors."""
    name = card["name"]
    if "Basic" in card.get("types", []) or name.replace("Snow-Covered ", "") in v.BASIC:
        return 0.0
    c = credit.get(v.kinds([name], {name: card}, "".join(colors), "")[0])
    if not c:
        return 0.0
    s = card.get("deck_colors", {}).get("All Decks") or {}
    return c["mean"] + (c["slope"] * (float(s["iwd"]) - c["iwd"]) if c["slope"] and s.get("gihwr") else 0.0)


def land_credit(credit):
    def priced(lands, spells, colors):
        from src.advisor.deck_builder import active_deck_colors
        from src.mana_cost import mana_color_demand

        active = active_deck_colors(mana_color_demand(spells, colors))
        if not 1 <= len(active) <= 2:
            return 0.0
        return sum(card.get("count", 1) * credit_of(card, active, credit) for card in lands)

    return priced


def main():
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--run", choices=("level", "value"), required=True)
    ap.add_argument("--credit", required=True)
    args, rest = ap.parse_known_args()
    with open(args.credit, encoding="utf-8") as f:
        credit = json.load(f)
    level = load("level_report", "2026-12-25-replacement-level", "level_report.py")
    if args.run == "level":
        level.rr.land_credit = land_credit(credit)
        level.main(rest)
    else:
        level.rr.land_credit = land_credit(credit)
        level.rr.main(["--stage", "confirm"] + rest)


if __name__ == "__main__":
    main()

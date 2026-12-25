"""Auto-Optimize on drafters' own decks, trying 5 x 5 cards for a swap, 10 x 10 or all
(PROTOCOL.md)."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402
from presses import on_drafters  # noqa: E402

with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
    SIZES = json.load(f)["pools"]


def arm(name, n):
    return Arm(name, deck=Variant(settings={"src.advisor.deck_builder.OPTIMIZE_CANDIDATES": n}, call=on_drafters(1)))


EXPERIMENT = Experiment(on="pools", units=SIZES, each_set=False, rules=(Rule("C", above=0),),
                        arms=(arm("5 x 5", 5), arm("10 x 10", 10), arm("all", 99)))

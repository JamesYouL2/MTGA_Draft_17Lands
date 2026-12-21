"""The arms and the sizes, shared by drafters.py and suggested.py (PROTOCOL.md)."""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from experiment import Arm, Variant  # noqa: E402
from presses import PRESSES  # noqa: E402

with open(os.path.join(HERE, "sizes.json"), encoding="utf-8") as f:
    SIZES = json.load(f)["pools"]

BASE = "one press"
CANDIDATES = ("three presses", "until no swap")  # simplest first


def arms(on):
    """The base (one press) first, then the rest, each a deck builder on(times)."""
    order = [BASE, "no press", *CANDIDATES]
    return tuple(Arm(name, deck=Variant(call=on(PRESSES[name]))) for name in order)

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, "..", ".."))
sys.path[:0] = [
    EXP,
    os.path.join(ROOT, "experiments", "2026-12-17-deck-score-v2"),
    os.path.join(ROOT, "experiments", "2026-12-17-deck-score-v2", "tests"),
    os.path.join(ROOT, "experiments", "2026-12-17-same-pool"),
    os.path.join(ROOT, "experiments", "2026-12-17-same-pool", "tests"),
    os.path.join(ROOT, "experiments", "2026-12-17-measurement"),
    os.path.join(ROOT, "experiments", "2026-11-22-deck-value"),
    os.path.join(ROOT, "experiments", "2026-11-22-deck-value", "judge2"),
    os.path.join(ROOT, "Tools", "DeckScoreFit"),
    os.path.join(ROOT, "Tools", "AdvisorReplay"),
    ROOT,
]

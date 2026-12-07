"""The second judge (JUDGE2.md): the deck score plus what it leaves out.

The deck score has no term for creatures, removal, cheap plays or heavy
spells. The rule-target tests (experiments/2026-11-03-rule-targets) found
creatures, removal and 2-drops worth more than spells of the same rating on
17Lands decks. The second judge refits the deck score's win rate with those
counts, at the advisor's own thresholds, beside it:

    log-odds = c0 + b x (deck score - 75) + sum of g_k x term_k

The counts are the engine's (Tools/DeckScoreFit/features.App.rule_counts):
creatures, removal ("removal" tag), early (creature or removal of mana value
2 or less) and heavy (mana value 5 or more), over the deck's spell copies.
"""

import json
import math

TERMS = (
    "creatures", "creatures_short",
    "removal", "removal_short", "removal_past_6",
    "early", "early_short",
    "heavy", "heavy_past_4",
)


def terms(c):
    """{term: value} from rule counts {creatures, removal, early, heavy}."""
    return {
        "creatures": c["creatures"],
        "creatures_short": max(0.0, 13 - c["creatures"]),
        "removal": c["removal"],
        "removal_short": max(0.0, 3 - c["removal"]),
        "removal_past_6": max(0.0, c["removal"] - 6),
        "early": c["early"],
        "early_short": max(0.0, 7 - c["early"]),
        "heavy": c["heavy"],
        "heavy_past_4": max(0.0, c["heavy"] - 4),
    }


class Judge:
    """A fitted second judge, from judge2_fit.py's JSON."""

    def __init__(self, path):
        with open(path, encoding="utf-8") as f:
            self.fit = json.load(f)
        self.c0 = self.fit["c0"]
        self.b = self.fit["score"]
        self.g = self.fit["terms"]

    def log_odds(self, score, counts):
        t = terms(counts)
        return self.c0 + self.b * (score - 75.0) + sum(self.g[k] * t[k] for k in TERMS)

    def win(self, score, counts):
        """Game win rate in points."""
        return 100.0 / (1.0 + math.exp(-self.log_odds(score, counts)))

    def composition_points(self, counts):
        """The composition terms in deck-score points."""
        t = terms(counts)
        return sum(self.g[k] * t[k] for k in TERMS) / self.b

"""The advisors compared (PROTOCOL.md): value to the deck rates a pool's quick
builds by the deck score as shipped, by judge C, or by judge C+.

C reads a build's spells and C+ its lands too. The kit's frozen judges are used as
they are. The advisor uses only how the values in a pack compare, so the scale of
a judge doesn't matter.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-28-set-facts"))
import arms as set_facts  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
DRAFTS = 500
JUDGES = {}


def judge(name):
    """({fact: log odds a unit}, their sum at the judge's mean deck)."""
    if name not in JUDGES:
        from judges import Judge

        JUDGES[name] = set_facts.weights(Judge(name).spec)
    return JUDGES[name]


def facts(deck, score, metrics):
    """{fact: value} of a build: those C reads, and its lands for C+."""
    from judges import land_facts, split

    spells, lands = split([{**c, "count": c.get("count", 1)} for c in deck])
    return {**set_facts.facts(deck, score, metrics), **land_facts(set_facts.reader(metrics), spells, lands)}


def log_odds(name, deck, score, metrics):
    w, at_mean = judge(name)
    f = facts(deck, score, metrics)
    return sum(v * f[c] for c, v in w.items()) - at_mean


def rated_by(name):
    """score_build's stand-in inside value to the deck."""

    def score(deck, *args, **kwargs):
        from src.advisor.deck_builder import score_build

        got = score_build(deck, *args, **kwargs)
        metrics = args[2] if len(args) > 2 else kwargs["metrics"]
        try:
            value = log_odds(name, deck, got[0], metrics)
        except Exception as e:  # the advisor would go on without value to the deck
            raise SystemExit(f"judge {name} failed inside the advisor: {e!r}") from e
        return (75.0 + 40.0 * value, *got[1:])

    return Variant(settings={"src.advisor.deck_value.score_build": score})


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        Arm("draft-C", draft=rated_by("C")),
        Arm("draft-C+", draft=rated_by("C+")),
        Arm("gihwr-only", draft=Variant(call=set_facts.win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in judge_report.py
)

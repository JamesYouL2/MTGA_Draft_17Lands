"""The advisors compared (PROTOCOL.md): the bonus for standing out in the pack, as shipped, removed or doubled.

The bonus is one line inside evaluate_pack. An arm runs the app's own evaluate_pack with that line's 10 replaced.
"""

import contextlib
import inspect
import os
import sys
import textwrap

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
DRAFTS = 500
LINE = "power_bonus = z_score * 10 if z_score > 0.5 else 0"
MADE = {}


def with_points(points):
    """The app's evaluate_pack, giving this many points for each SD a card stands out by."""
    if points not in MADE:
        from src.advisor import engine

        source = textwrap.dedent(inspect.getsource(engine.DraftAdvisor.evaluate_pack))
        if source.count(LINE) != 1:
            raise SystemExit("the standout bonus isn't where this experiment expects it")
        made = {}
        exec(source.replace(LINE, LINE.replace("* 10", f"* {points}")), engine.__dict__, made)
        MADE[points] = made["evaluate_pack"]
    return MADE[points]


@contextlib.contextmanager
def standing_out(points):
    from src.advisor.engine import DraftAdvisor

    new, shipped = with_points(points), DraftAdvisor.evaluate_pack
    DraftAdvisor.evaluate_pack = new
    try:
        yield
    finally:
        DraftAdvisor.evaluate_pack = shipped


def advisor(points):
    def advise(app, pack, pool, pack_no, pick_no):
        with_points(points)
        with standing_out(points):
            return app.advise(pack, pool, pack_no, pick_no)

    return Variant(call=advise)


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        Arm("no-bonus", draft=advisor(0)),
        Arm("double-bonus", draft=advisor(20)),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in standout_report.py
)

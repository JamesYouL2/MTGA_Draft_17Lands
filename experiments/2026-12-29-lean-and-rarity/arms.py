"""The advisors compared (PROTOCOL.md). The environment's SET says which set is drafted.

- lean: a card outside the main colors is marked down in pack 1 too, by the same 0.30 as later.
- correct: every spell's win rate is moved by its color and rarity, for picks and for the final deck.
- the ladder: the shipped advisor with its parts taken off one at a time.
"""

import contextlib
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
sys.path.insert(0, HERE)
from arms_kinds import kinds  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
DRAFTS = 500


LEAN = 0.30  # calibrate.py: with the later packs' multiplier, the advisor leaves its colors about where leaving starts to pay
with open(os.path.join(HERE, "correction.json"), encoding="utf-8") as _f:
    CORRECTION = json.load(_f)["points"]
TWINS = {}


def correct(cards, points):
    """Move the cards' win rates by their kinds (in place). The mean spell, by copies seen, doesn't
    move, and lands never do. An unrated card stays unrated."""
    spells = [c for c in cards if "Land" not in (c.get("types") or [])]
    move = [sum(k * p for k, p in zip(kinds(c), points)) for c in spells]
    seen = [float(c["deck_colors"].get("All Decks", {}).get("samples") or c["deck_colors"].get("All Decks", {}).get("gih") or 0) for c in spells]
    if not sum(seen):
        raise SystemExit("no counts of copies seen in these ratings")
    mean = sum(m * n for m, n in zip(move, seen)) / sum(seen)
    for c, m in zip(spells, move):
        for stats in c["deck_colors"].values():
            for field in ("gihwr", "gihwr_estimate"):
                if stats.get(field):
                    stats[field] = round(stats[field] + m - mean, 2)


def twin(app):
    """The app on corrected win rates."""
    if id(app) not in TWINS:
        from src.set_metrics import SetMetrics

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "dataset.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(app.dataset._dataset, f)
            t = type(app)(path)
        correct(list(t.dataset.get_card_ratings().values()), CORRECTION[os.environ["SET"]])
        t.metrics = SetMetrics(t.dataset)
        TWINS[id(app)] = (t, app)  # keep app: its id must stay its own
    return TWINS[id(app)][0]


@contextlib.contextmanager
def leaning(multiplier):
    """The advisor with an off-color multiplier in pack 1. From pack 2 on it is as shipped."""
    from src.advisor.engine import DraftAdvisor
    from src.mana_cost import off_color_requirements

    shipped = DraftAdvisor._calculate_castability_v5

    def castability(self, card, pack):
        if pack != 1 or not self.main_colors or not off_color_requirements(card, self.main_colors[:2]):
            return shipped(self, card, pack)
        return multiplier(len(self.pool) + 1), "Off-Color"

    DraftAdvisor._calculate_castability_v5 = castability
    try:
        yield
    finally:
        DraftAdvisor._calculate_castability_v5 = shipped


def advisor(lean=False, corrected=False):
    def advise(app, pack, pool, pack_no, pick_no):
        if corrected:
            app = twin(app)
            pack, pool = (app.cards([c["name"] for c in cards]) for cards in (pack, pool))
        with leaning(lambda pick: LEAN) if lean else contextlib.nullcontext():
            return app.advise(pack, pool, pack_no, pick_no)

    return Variant(call=advise)


def corrected_deck(app, pool):
    t = twin(app)
    return t.build(t.cards([c["name"] for c in pool]))


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


NO_DECK_VALUE = {"src.advisor.engine.DraftAdvisor.DECK_VALUE_WEIGHT": 0.0}
NO_PAIR_RATE = {"src.advisor.engine.pair_win_rate": lambda card, colors: 0.0}

EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        Arm("lean", draft=advisor(lean=True)),
        Arm("correct", draft=advisor(corrected=True), deck=Variant(call=corrected_deck)),
        Arm("both", draft=advisor(lean=True, corrected=True), deck=Variant(call=corrected_deck)),
        # The ladder, from the top down:
        Arm("no-deck-value", draft=Variant(settings=NO_DECK_VALUE)),
        Arm("no-pair-rate", draft=Variant(settings={**NO_DECK_VALUE, **NO_PAIR_RATE})),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in report.py
)

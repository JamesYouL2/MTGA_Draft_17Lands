"""The advisors compared (PROTOCOL.md): the deck score rates a card overall, as shipped, or by its fit to the build's pair too.

The deck score's rating() is one line. An arm runs the app's own deck_features with the card's fit (pair_fit.py) added in
that line, only while value to the deck is worked out, or while Suggest Deck builds the deck as well.
"""

import contextlib
import inspect
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
sys.path.insert(0, HERE)
import pair_fit  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
DRAFTS = 500
LINE = "return overall\n"
FITS = {}


def with_fit(fits):
    """The app's deck_features, rating a card by its fit to the build's pair too."""
    from src.advisor import deck_scorer

    source = inspect.getsource(deck_scorer.deck_features)
    if source.count(LINE) != 1:
        raise SystemExit("the deck score's rating isn't where this experiment expects it")
    made = {}
    names = dict(vars(deck_scorer), PAIR_FIT=lambda card, pair: fits.get(card.get("name"), {}).get(pair, 0.0))
    exec(source.replace(LINE, "return overall + PAIR_FIT(card, arch_key)\n"), names, made)
    return made["deck_features"]


def fits_of(app):
    """pair_fit.fit on the ratings this app drafts with."""
    if id(app) not in FITS:
        FITS[id(app)] = (pair_fit.fit(app.dataset.get_card_ratings().values()), app)  # keep app: its id must stay its own
    return FITS[id(app)][0]


@contextlib.contextmanager
def scoring(features):
    """The deck score with this deck_features."""
    from src.advisor import deck_scorer

    shipped = deck_scorer.deck_features
    deck_scorer.deck_features = features
    try:
        yield
    finally:
        deck_scorer.deck_features = shipped


@contextlib.contextmanager
def valuing(fits):
    """Value to the deck with these fits. The rest of the advisor is as shipped."""
    from src.advisor import engine

    shipped, features = engine.marginal_values, with_fit(fits)

    def values(*args, **kwargs):
        try:
            with scoring(features):
                return shipped(*args, **kwargs)
        except Exception as e:  # the advisor would go on without value to the deck
            raise SystemExit(f"value to the deck failed: {e!r}") from e

    engine.marginal_values = values
    try:
        yield
    finally:
        engine.marginal_values = shipped


def by_fit(app, pack, pool, pack_no, pick_no):
    with valuing(fits_of(app)):
        return app.advise(pack, pool, pack_no, pick_no)


def deck_by_fit(app, pool):
    with scoring(with_fit(fits_of(app))):
        return app.build(pool)


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


FIT = Variant(call=by_fit)
EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        Arm("pair-picks", draft=FIT),
        Arm("pair-picks-and-deck", draft=FIT, deck=Variant(call=deck_by_fit)),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rule is in pair_report.py
)

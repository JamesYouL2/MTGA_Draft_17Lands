"""4.42 with three-color decks among those it tries and the lower splash charges, and with a third color priced by what real drafts won (PROTOCOL.md)."""

import gc
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import faster  # noqa: E402
import value  # noqa: E402

_spec = importlib.util.spec_from_file_location("three_color_picks_arms", os.path.join(HERE, "..", "2027-01-01-three-color-picks", "arms.py"))
picks = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(picks)
Arm, Experiment, Rule, Variant, applied = picks.Arm, picks.Experiment, picks.Rule, picks.Variant, picks.applied
DRAFTS, FAST, EVERY = 2000, picks.FAST, 3000
CALLS = [0]


def breathe():
    """Python's garbage collector goes through every build the run remembers, again and again: about 5 times the work. Do it now and then."""
    if CALLS[0] == 0:
        gc.disable()
    CALLS[0] += 1
    if CALLS[0] % EVERY == 0:
        gc.collect()


def scores_of(app, families, *pick):
    """The advisor's own scores. Versions that share their decks share their picks for as long as they hold the same cards."""
    breathe()
    pack, pool, pack_no, pick_no = pick

    def own():
        with applied(picks.settings(app, picks.WHICH) if families else {}):
            return app.advise(*pick)

    if not FAST:
        return own()
    key = ("pick", families, id(app.metrics), faster.names(pool), faster.names(pack), pack_no, pick_no)
    return dict(faster.kept(key, own))


def quick(call):
    """The same picks, with the builds remembered."""
    def advise(app, *pick):
        with applied(faster.settings((call is not shipped, None)) if FAST else {}):
            return call(app, *pick)

    return advise


def shipped(app, *pick):
    return scores_of(app, False, *pick)


def builds(app, *pick):
    return scores_of(app, True, *pick)


def priced(trio):
    """From pack 2 on, a card that one more color casts scores as the pair's best card does, moved by how much better it is than its price."""
    def advise(app, pack, pool, pack_no, pick_no):
        scores = scores_of(app, True, pack, pool, pack_no, pick_no)
        adv = app.DraftAdvisor(app.metrics, pool)
        main = adv.main_colors[:2]
        if pack_no < 2 or len(main) < 2:
            return scores
        best, cards = value.prices(app, pack, pool, pack_no, main, value.load("by" if trio else "without the trio's rate"), trio)
        per = 15.0 / max(0.1, adv.global_std)   # engine._score_from_wr
        return {**scores, **{n: max(0.0, scores[best] + per * (gap - price)) for n, (gap, price) in cards.items() if n in scores}}

    return advise


def arm(name, call):
    def deck(app, pool):
        with applied(picks.settings(app, picks.WHICH)):
            return app.build(pool)

    return Arm(name, draft=Variant(call=quick(call)), deck=Variant(call=deck))


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(picks.more.third.build.SETS, DRAFTS),
    arms=(
        Arm("shipped", draft=Variant(call=quick(shipped))),
        arm("builds", builds),
        arm("priced", priced(True)),
        arm("no-trio", priced(False)),
        Arm("gihwr-only", draft=Variant(call=picks.win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in value_report.py
)

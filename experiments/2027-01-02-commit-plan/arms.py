"""4.42 with the off-color multiplier at 0.4 and 0.5, and with a card outside the advisor's two colors priced by the deck it leads to (PROTOCOL.md)."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan  # noqa: E402

_spec = importlib.util.spec_from_file_location("third_color_value_arms", os.path.join(HERE, "..", "2027-01-01-third-color-value", "arms.py"))
before = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(before)
picks, faster = before.picks, before.faster
Arm, Experiment, Rule, Variant, applied = picks.Arm, picks.Experiment, picks.Rule, picks.Variant, picks.applied
DRAFTS, PLANS, MULTIPLIER = 2000, {}, "src.advisor.engine.DraftAdvisor.OFF_COLOR_MULTIPLIER"


def multiplier(x):
    """The shipped advisor with another multiplier. In pack 1 there is none, so the scores are the shipped ones."""
    def advise(app, pack, pool, pack_no, pick_no):
        if pack_no < 2:
            return before.scores_of(app, False, pack, pool, pack_no, pick_no)
        before.breathe()

        def own():
            with applied({MULTIPLIER: x}):
                return app.advise(pack, pool, pack_no, pick_no)

        if not before.FAST:
            return own()
        return dict(faster.kept(("pick", x, id(app.metrics), faster.names(pool), faster.names(pack), pack_no, pick_no), own))

    return Variant(call=lambda app, *pick: run(app, False, advise, *pick))


def run(app, families, call, *pick):
    with applied(faster.settings((families, None)) if before.FAST else {}):
        return call(app, *pick)


def the_plan(app):
    if id(app.metrics) not in PLANS:
        from src.advisor import deck_scorer

        PLANS[id(app.metrics)] = plan.Plan(app, *plan.load(os.environ["PACKS"]), {**deck_scorer.WEIGHTS, **picks.more.refit.REFIT})
    return PLANS[id(app.metrics)]


def commit(settled, app, pack, pool, pack_no, pick_no):
    """From pack 2 on, a card outside the two colors scores as the best card of the two does, moved by how much more it adds to the deck ahead."""
    from src.mana_cost import off_color_requirements as off

    scores = before.scores_of(app, True, pack, pool, pack_no, pick_no)
    main = app.DraftAdvisor(app.metrics, pool).main_colors[:2]
    if pack_no < 2 or len(main) < 2:
        return scores
    spells = [c for c in pack if not plan.value.is_land(c) and c["name"] in scores]
    own = [c["name"] for c in spells if not off(c, main)]
    others = [c["name"] for c in spells if off(c, main)]
    if not own or not others:
        return scores
    worth = the_plan(app).worth(spells, pool, 15 * (pack_no - 1) + pick_no - 1, settled)[0]
    best = max(own, key=lambda n: scores[n])
    return {**scores, **{n: max(0.0, scores[best] + 15.0 * (worth[n] - worth[best]) - 0.1) for n in others}}   # a tie goes to the two colors


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(picks.more.third.build.SETS, DRAFTS),
    arms=(
        Arm("shipped", draft=Variant(call=before.quick(before.shipped))),
        Arm("x0.4", draft=multiplier(0.4)),
        Arm("x0.5", draft=multiplier(0.5)),
        before.arm("builds", before.builds),
        before.arm("open", lambda app, *pick: commit(False, app, *pick)),
        before.arm("settled", lambda app, *pick: commit(True, app, *pick)),
        Arm("gihwr-only", draft=Variant(call=picks.win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in plan_report.py
)

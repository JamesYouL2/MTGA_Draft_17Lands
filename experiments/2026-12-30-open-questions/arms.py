"""The advisors compared (PROTOCOL.md). The environment's SET says which set is drafted.

Each arm takes one thing out of the app or adds one to it, by replacing a line or a function while it drafts and builds. "simple"
takes out three at once, and "neither" both the fit to the pair and the strong lands.
"""

import ast
import inspect
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
for path in (("..", "..", "Tools", "Experiments"), ("..", "2026-12-28-set-facts"), ("..", "2026-12-29-pair-value"),
             ("..", "2026-12-29-combined-rating")):
    sys.path.insert(0, os.path.join(HERE, *path))
sys.path.insert(0, HERE)
import pair_level  # noqa: E402
import rates  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant, applied  # noqa: E402

SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
DRAFTS = 500
LIKE_FIT = 0.55  # deck_scorer.PAIR_FIT_WEIGHT
RECENCY = "recency_mult = 1.0 + (2.0 * (idx / max(1, total_pool_size)))"
STANDOUT = "power_bonus = z_score * 10 if z_score > 0.5 else 0"
with open(os.path.join(HERE, "amounts.json"), encoding="utf-8") as _f:
    AMOUNTS = json.load(_f)
TWINS, STRENGTHS = {}, {}


def edited(method, line, new):
    """The advisor's own method with one line replaced. Made when first used, because src can't be imported here yet."""
    made = {}

    def run(self, *args, **kwargs):
        if not made:
            from src.advisor import engine

            text = inspect.getsource(engine)  # the file's text, whatever is patched in now
            own = next(f for c in ast.parse(text).body if isinstance(c, ast.ClassDef) and c.name == "DraftAdvisor"
                       for f in c.body if isinstance(f, ast.FunctionDef) and f.name == method)
            source = inspect.cleandoc("\n" + ast.get_source_segment(text, own, padded=True))
            if source.count(line) != 1:
                raise SystemExit(f"{method} isn't as this experiment expects it")
            exec(source.replace(line, new), engine.__dict__, made)
        return made[method](self, *args, **kwargs)

    return run


NO_RECENCY = {"src.advisor.engine.DraftAdvisor._identify_main_colors": edited("_identify_main_colors", RECENCY, "recency_mult = 1.0")}
NO_PAIR_BASE = {"src.advisor.engine.pair_win_rate": lambda card, colors: 0.0}
NO_STANDOUT = {"src.advisor.engine.DraftAdvisor.evaluate_pack": edited("evaluate_pack", STANDOUT, "power_bonus = 0")}
NO_FIT = {"src.advisor.deck_scorer.PAIR_FIT_WEIGHT": 0.0}
NO_LANDS = {"src.advisor.deck_value._strong_land_score": lambda deck, colors: 0.0}


def without(name, *parts):
    v = Variant(settings={k: x for p in parts for k, x in p.items()})
    return Arm(name, draft=v, deck=v)


def twin(app, share):
    """The app on win rates corrected for color and rarity, at this share of the amounts."""
    if (id(app), share) not in TWINS:
        from src.set_metrics import SetMetrics

        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "dataset.json")
            with open(path, "w", encoding="utf-8") as f:
                json.dump(app.dataset._dataset, f)
            t = type(app)(path)
        kinds = [share * x for x in AMOUNTS["kinds"][os.environ["SET"]]]
        rates.correct(list(t.dataset.get_card_ratings().values()), {"rate": 1.0, "kinds": kinds, "drawn": 0.0, "opening": 0.0})
        t.metrics = SetMetrics(t.dataset)
        TWINS[id(app), share] = (t, app)  # keep app: its id must stay its own
    return TWINS[id(app), share][0]


def corrected(name, share):
    def advise(app, pack, pool, pack_no, pick_no):
        t = twin(app, share)
        return t.advise(*(t.cards([c["name"] for c in cards]) for cards in (pack, pool)), pack_no, pick_no)

    def deck(app, pool):
        t = twin(app, share)
        return t.build(t.cards([c["name"] for c in pool]))

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


def with_strength(name, weight):
    """The deck score, counting the strength of the build's pair at weight() points of card rating a point."""
    def counting(app):
        from src import card_utils
        from src.advisor.deck_scorer import PAIR_FIT_WEIGHT

        if id(app) not in STRENGTHS:
            STRENGTHS[id(app)] = (pair_level.levels(app.dataset.get_card_ratings().values()), app)
        by = {pair: weight() / PAIR_FIT_WEIGHT * x for pair, x in STRENGTHS[id(app)][0].items()}
        return applied({"src.advisor.deck_scorer.pair_fit": lambda card, pair: card_utils.pair_fit(card, pair) + by.get(pair, 0.0)})

    def advise(app, pack, pool, pack_no, pick_no):
        with counting(app):
            return app.advise(pack, pool, pack_no, pick_no)

    def deck(app, pool):
        with counting(app):
            return app.build(pool)

    return Arm(name, draft=Variant(call=advise), deck=Variant(call=deck))


def win_rate_only(app, pack, pool, pack_no, pick_no):
    from src.card_utils import overall_win_rate

    return {c["name"]: overall_win_rate(c) for c in pack}


EXPERIMENT = Experiment(
    on="drafts",
    units=dict.fromkeys(SETS, DRAFTS),
    arms=(
        Arm("shipped"),
        without("no-recency", NO_RECENCY),
        without("no-pair-base", NO_PAIR_BASE),
        without("no-standout", NO_STANDOUT),
        without("simple", NO_RECENCY, NO_PAIR_BASE, NO_STANDOUT),
        without("no-fit", NO_FIT),
        without("no-lands", NO_LANDS),
        without("neither", NO_FIT, NO_LANDS),
        corrected("kinds-half", 0.5),
        corrected("kinds-full", 1.0),
        with_strength("strength-extra", lambda: LIKE_FIT),
        with_strength("strength-learned", lambda: AMOUNTS["level"][os.environ["SET"]]),
        Arm("gihwr-only", draft=Variant(call=win_rate_only)),  # known worse
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in open_report.py
)

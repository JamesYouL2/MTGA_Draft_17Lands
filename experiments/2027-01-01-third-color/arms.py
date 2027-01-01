"""The decks compared, all built from the same pool (PROTOCOL.md). The environment's MANA is the set's mana.json."""

import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
for path in (("..", "..", "Tools", "Experiments"), ("..", "2026-12-30-open-questions"), ("..", "2027-01-01-three-colors")):
    sys.path.insert(0, os.path.join(HERE, *path))
import drafter  # noqa: E402
from experiment import Arm, Experiment, Rule, Variant  # noqa: E402

_spec = importlib.util.spec_from_file_location("splash_build_arms", os.path.join(HERE, "..", "2027-01-01-splash-build", "arms.py"))
build = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(build)
RANKS = (1, 2, 3)
LAST = {}


def families(app, pool):
    """[deck] of the pool's best three-color deck in each family, best family first: by GIH WR less what the mana costs, and nothing else."""
    from src.advisor.mana_base import create_basic_lands
    from src.card_utils import stack_cards

    key = (id(app), tuple(sorted((c["name"], c.get("count", 1)) for c in pool)))
    if LAST.get("key") != key:
        k = drafter.know(app)
        made = drafter.Builds(k, drafter.own(k, pool), "three", finished=True)
        best = {}
        for i in sorted(range(len(made.what)), key=lambda i: -made.worth[i]):
            if made.worth[i] > -float("inf"):
                pair, third, *_ = made.what[i]
                best.setdefault(tuple(sorted((*pair, third))), i)
        name, decks = {r: n for n, r in k.row.items()}, []
        for i in list(best.values())[: len(RANKS)]:
            pair, _, main, off, lands = made.what[i]
            spells, duals = app.cards([name[r] for r in (*main, *off)]), app.cards([name[r] for r in lands])
            if len(spells) < build.SPELLS:
                continue  # a short pool: nothing to compare
            plain = [c for j, n in enumerate(made.basics[i]) for c in create_basic_lands(drafter.COLORS[j], int(n))]
            short = 40 - len(spells) - len(duals) - len(plain)
            decks.append(stack_cards(spells + duals + plain + create_basic_lands(drafter.COLORS[pair[0]], short)))
        LAST.update(key=key, decks=decks)
    return LAST["decks"]


def family(rank):
    """The three-color deck of the pool's best, second or third family, or Suggest Deck's if there is none."""
    def deck(app, pool):
        made = families(app, pool)
        return made[rank - 1] if len(made) >= rank else app.build(pool)

    return deck


EXPERIMENT = Experiment(
    on="pools",
    units=dict.fromkeys(build.SETS, 2500),
    arms=(
        Arm("shipped"),
        *(Arm(f"family-{r}", deck=Variant(call=family(r))) for r in RANKS),
        Arm("two", deck=Variant(call=build.two)),
        Arm("weaker", deck=Variant(call=build.weaker)),
    ),
    rules=(Rule("C", at_least=0.0),),  # not used: the rules are in third_report.py
)

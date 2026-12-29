import json
import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
import arms as A  # noqa: E402
import lean_read as R  # noqa: E402
import lean_report as P  # noqa: E402
from arms_kinds import KINDS, kinds  # noqa: E402


def card(name, colors, cost, wr, rarity="common", types=("Creature",), samples=5000):
    return {"name": name, "colors": colors, "mana_cost": cost, "cmc": 2, "rarity": rarity, "types": list(types), "tags": [],
            "deck_colors": {"All Decks": {"gihwr": wr, "samples": samples}, "RG": {"gihwr": wr + 1, "samples": 900}}}


class Metrics:
    def get_metrics(self, *_):
        return 55.0, 4.0


def scores(pool, pack, pack_no, lean):
    from src.advisor.engine import DraftAdvisor

    with A.leaning(lambda pick: A.LEAN) if lean else A.contextlib.nullcontext():
        got = DraftAdvisor(Metrics(), pool)
        return {c["name"]: got._calculate_castability_v5(c, pack_no) for c in pack}


def test_lean_only_changes_off_color_cards_in_pack_1():
    pool = [card("Bear", ["G"], "{1}{G}", 62), card("Ape", ["R"], "{R}", 61)]
    pack = [card("Elf", ["G"], "{G}", 56), card("Imp", ["B"], "{B}", 60), card("Lich", ["B"], "{B}{B}", 60), card("Orb", [], "{2}", 55)]
    assert set(scores(pool, pack, 1, False).values()) == {(1.0, "")}
    assert scores(pool, pack, 1, True) == {"Elf": (1.0, ""), "Orb": (1.0, ""), "Imp": (0.3, "Off-Color"), "Lich": (0.3, "Off-Color")}
    assert scores(pool, pack, 2, True) == scores(pool, pack, 2, False)
    assert scores([], pack, 1, True) == scores([], pack, 1, False)  # no colors yet: stay open


def test_lean_uses_the_shipped_multiplier():
    from src.advisor.engine import DraftAdvisor

    assert A.LEAN == DraftAdvisor.OFF_COLOR_MULTIPLIER


def test_correct_moves_spells_by_kind_and_leaves_lands_and_the_mean():
    cards = [card("Bolt", ["R"], "{R}", 60), card("Wurm", ["G"], "{G}", 50, "mythic"), card("Gate", ["R", "G"], "", 53, types=("Land",)),
             card("Blank", ["U"], "{U}", 0.0)]
    A.correct(cards, [0, 0, 0, 1.0, 0.5, 0, 0, 2.0])
    wr = lambda c: c["deck_colors"]["All Decks"]["gihwr"]  # noqa: E731
    assert wr(cards[0]) - 60 == pytest.approx(wr(cards[1]) - 50 - 1.5)
    assert cards[1]["deck_colors"]["RG"]["gihwr"] - 51 == pytest.approx(wr(cards[1]) - 50)
    assert wr(cards[2]) == 53 and wr(cards[3]) == 0.0


def test_kinds():
    assert dict(zip(KINDS, kinds(card("Bolt", ["R"], "{R}", 60, "rare")))) == dict.fromkeys(KINDS, 0) | {"R": 1, "rare": 1}
    assert sum(kinds(card("Gate", ["R", "G"], "", 53, types=("Land",)))) == 0
    assert set(A.CORRECTION) == set(A.SETS)


def test_every_pair_read_is_an_arm():
    assert {a.name for a in A.EXPERIMENT.arms} == {x for p in R.PAIRS for x in p}


def test_predicted_worth_follows_the_kinds_and_shrinks_noise():
    rng = np.random.default_rng(1)
    X = np.column_stack([np.ones(300), rng.normal(size=300), rng.integers(0, 2, 300)])
    own = rng.normal(0, 0.3, 300)
    truth = X @ [0.1, 0.4, 0.8] + own
    at = np.arange(250)  # 50 spells are too thin to read
    C = np.diag(rng.uniform(0.05, 0.4, 250))
    z = []
    for _ in range(40):
        v = truth[at] + rng.normal(size=250) * np.sqrt(np.diag(C))
        worth, V, g = R.predicted(None, v, C, X, at)
        z.append((worth - truth)[:50].sum() / np.sqrt(V[:50, :50].sum()))
    assert np.allclose(g[1:], [0.4, 0.8], atol=0.25)
    assert np.abs(worth - truth)[:250].mean() < np.abs(v - truth[at]).mean()
    assert 0.5 < np.std(z) < 1.4


def test_a_kind_with_no_spell_read_gets_no_credit():
    rng = np.random.default_rng(2)
    X = np.column_stack([np.ones(60), rng.normal(size=60), np.r_[np.zeros(50), np.ones(10)]])
    v, C = 0.4 * X[:50, 1] + rng.normal(0, 0.1, 50), np.diag(np.full(50, 0.01))
    worth, V, g = R.predicted(None, v, C, X, np.arange(50))
    assert g[2] == pytest.approx(0, abs=1e-9) and np.isfinite(V).all()
    assert worth[50:] == pytest.approx(g[0] + g[1] * X[50:, 1])


@pytest.mark.parametrize("first,names,want", [
    ((0.5, 0.1), (0.35, 0.1), "WORKS"), ((0.5, 0.1), (0.28, 0.1), "NOT SETTLED"), ((0.5, 0.1), (0.35, 0.2), "NOT SETTLED"),
    ((0.5, 0.1), (0.0, 0.1), "DROP IT"), ((0.1, 0.05), (0.5, 0.1), "DROP IT")])
def test_verdict(first, names, want):
    assert P.verdict([list(first), list(names)]) == want

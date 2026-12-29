import os
import sys

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import judge_arms as A  # noqa: E402
import judge_read  # noqa: E402
import judge_report as P  # noqa: E402
from judges import Judge  # noqa: E402

LAND = {"types": ["Land"], "mana_cost": "", "cmc": 0, "tags": []}
DECK = [
    {"name": "Bear", "types": ["Creature"], "mana_cost": "{1}{G}", "cmc": 2, "tags": [], "colors": ["G"], "count": 12},
    {"name": "Bolt", "types": ["Instant"], "mana_cost": "{R}", "cmc": 1, "tags": ["removal"], "colors": ["R"], "count": 11},
    {**LAND, "name": "Forest", "types": ["Basic", "Land"], "colors": ["G"], "count": 8},
    {**LAND, "name": "Mountain", "types": ["Basic", "Land"], "colors": ["R"], "count": 7},
    {**LAND, "name": "Gate", "colors": ["R", "G"], "count": 2},
]


class Metrics:
    def get_metrics(self, *_):
        return 55.0, 4.0


@pytest.mark.parametrize("name", ["C", "C+"])
def test_the_advisor_reads_a_deck_as_the_judge_does(name):
    f = A.facts(DECK, 80.0, Metrics())
    p = Judge(name).win([f])[0] / 100
    assert A.log_odds(name, DECK, 80.0, Metrics()) + Judge(name).spec["c0"] == pytest.approx(np.log(p / (1 - p)))


def test_only_c_plus_sees_lands():
    more = [dict(c, count=c["count"] + (c["name"] == "Forest")) for c in DECK]
    m = Metrics()
    assert A.log_odds("C", DECK, 80.0, m) == pytest.approx(A.log_odds("C", more, 80.0, m))
    assert A.log_odds("C+", DECK, 80.0, m) != pytest.approx(A.log_odds("C+", more, 80.0, m))
    assert A.facts(DECK, 80.0, m)["duals"] == 2 and A.facts(DECK, 80.0, m)["lands"] == 17


def test_arms_are_the_ones_read():
    names = {a.name for a in A.EXPERIMENT.arms}
    assert names == {x for p in judge_read.PAIRS for x in p} and set(P.ARMS) < names
    assert judge_read.set_read.PAIRS is judge_read.PAIRS


@pytest.mark.parametrize("facts,names,want", [
    ((0.5, 0.1), (0.35, 0.1), "WORKS"),
    ((0.5, 0.1), (0.28, 0.1), "NOT SETTLED"),
    ((0.5, 0.1), (0.35, 0.2), "NOT SETTLED"),
    ((0.5, 0.1), (0.0, 0.1), "DROP IT"),
    ((0.1, 0.05), (0.5, 0.1), "DROP IT"),
])
def test_verdict(facts, names, want):
    assert P.verdict({"facts": list(facts), "names": list(names)}) == want


def test_pooled_takes_the_larger_error():
    assert P.pooled([[1.0, 0.3], [1.0, 0.4]]) == pytest.approx([1.0, 0.25])
    assert P.pooled([[0.0, 0.01], [2.0, 0.01]]) == pytest.approx([1.0, 1.0])

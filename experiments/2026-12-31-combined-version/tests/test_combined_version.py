import os
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.dirname(HERE))
import arms as A  # noqa: E402
import combined_version_read as R  # noqa: E402
import combined_version_report as P  # noqa: E402
from experiment import applied  # noqa: E402

ARMS = {a.name: a for a in A.EXPERIMENT.arms}


def test_the_arms_are_the_ones_read_everywhere():
    assert set(ARMS) == {x for p in R.PAIRS for x in p}
    o = R.open_read
    assert all(m.PAIRS is R.PAIRS for m in (o, o.one_read, o.lean_read, o.set_read))


def test_combined_is_half_plus_lean():
    lean, half, both = (ARMS[n] for n in ("lean", "half", "combined"))
    assert set(lean.draft.settings) == set(A.last.NO_RECENCY) | set(A.last.NO_STANDOUT) and len(lean.draft.settings) == 2
    assert not half.draft.settings
    for step in ("draft", "deck"):
        assert getattr(both, step).settings == getattr(lean, step).settings and getattr(both, step).call is getattr(half, step).call


def test_lean_changes_the_advisor_and_goes_away():
    from src.advisor.engine import DraftAdvisor

    names = ("_identify_main_colors", "evaluate_pack")
    old = [getattr(DraftAdvisor, n) for n in names]
    with applied(ARMS["combined"].draft.settings):
        assert all(getattr(DraftAdvisor, n) is not f for n, f in zip(names, old))
    assert [getattr(DraftAdvisor, n) for n in names] == old


UP, FLAT, DOWN = [[0.3, 0.05]] * 2, [[0.0, 0.03]] * 2, [[-0.2, 0.05]] * 2


@pytest.mark.parametrize("combined, on_top, alone, half, offer", [
    (UP, FLAT, FLAT, UP, "all three changes"),
    (UP, FLAT, DOWN, UP, "all three changes, the removals only together with the correction"),
    (UP, DOWN, FLAT, UP, "the correction alone"),
    (FLAT, FLAT, FLAT, UP, "the correction alone"),
    (FLAT, FLAT, FLAT, FLAT, "the removals alone"),
    (UP, DOWN, DOWN, FLAT, "nothing"),
    ([UP[0], FLAT[0]], FLAT, DOWN, [[0.1, 0.048]] * 2, "nothing"),  # one grader isn't enough, nor is 1.96 SEs for half
])
def test_the_rules(combined, on_top, alone, half, offer):
    of = {"combined - shipped": combined, "combined - half": on_top, "lean - shipped": alone, "half - shipped": half}
    assert P.verdicts(of.get)["offer"] == offer

import os
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "Experiments")]
import heads as H  # noqa: E402
import verdict as V  # noqa: E402


def test_every_edit_fits_the_app():
    folder = os.path.join(HERE, "..", "..", "src", "advisor")
    texts = {n: open(os.path.join(folder, n), encoding="utf-8").read() for n in (H.B, H.C, H.M)}
    for head in H.HEADS:
        new = H.edited(texts, head)
        assert new != texts
        for name, text in new.items():
            compile(text, name, "exec")


def reading(c, cp=None, d=(0.0, 0.005), screw=(0.0, 0.1, 9), sets=None):
    sets = sets or {"AAA": c, "BBB": c}
    return {"C": c, "C+": cp or c, "D": d, "color_screw_t3": screw, "sets": {"C": sets, "C+": sets}}


@pytest.mark.parametrize("r, text", [
    (reading((0.0, 0.005)), "**remove**"),
    (reading((-0.015, 0.002)), "keep the rule: decks are worse"),          # small, but clearly worse
    (reading((0.0, 0.02)), "keep the rule: not shown"),                    # too noisy
    (reading((0.01, 0.005), d=(-0.05, 0.005)), "keep the rule: not shown"),
    (reading((0.01, 0.005), screw=(2.5, 0.1, 9)), "keep the rule: not shown"),
    (reading((0.01, 0.005), sets={"AAA": (-0.2, 0.02), "BBB": (0.2, 0.02)}), "keep the rule: not shown"),
])
def test_removals(r, text):
    assert V.removal(r).startswith(text)


def test_changes_must_gain():
    assert V.change(reading((0.05, 0.01))) == "**change**"
    assert V.change(reading((0.05, 0.01), cp=(0.05, 0.03))) == "no change"
    assert V.change(reading((0.01, 0.001))) == "no change"                 # sure, but too small


def test_the_error_grows_when_sets_disagree():
    m, s = V.over([(0.1, 0.01), (-0.1, 0.01), (0.3, 0.01)])
    assert m == pytest.approx(0.1) and s == pytest.approx(0.2 / 3 ** 0.5)

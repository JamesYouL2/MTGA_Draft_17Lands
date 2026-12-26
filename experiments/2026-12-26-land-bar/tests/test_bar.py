import importlib.util
import os
import subprocess
import sys

import pytest

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(name):
    spec = importlib.util.spec_from_file_location("bar_" + name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


heads, report = load("heads"), load("bar_report")
APP = os.environ.get("APP_COPY")


def test_the_rule():
    value = {"b0.05": 0.01, "b0.10": 0.03, "b0.15": 0.02, "b0.30": 0.05}.get
    ok = dict.fromkeys(heads.BARS, False)
    assert report.choose(ok, value, None) == "keep the bar at 0.20"
    assert report.choose({**ok, "b0.10": True, "b0.15": True}, value, None) == "move the bar to 0.10"


@pytest.mark.skipif(not APP, reason="APP_COPY not set")
def test_heads_change_only_the_bar(tmp_path):
    code = """
from src.advisor.land_value import strong_land_points as p
def land(text, iwd): return {"name": "X", "types": ["Land"], "oracle_text": text, "deck_colors": {"All Decks": {"gihwr": 55.0, "iwd": iwd}}}
print(p(land("{T}: Add {W} or {U}.", 0.74), ["W", "U"]), p(land("{T}: Add {W}.", 6.0), ["W", "U"]))
"""
    def points(folder):
        return [float(x) for x in subprocess.run([sys.executable, "-c", code], cwd=folder, capture_output=True, text=True, check=True).stdout.split()]

    dual, strong = points(APP)
    assert dual == 0
    for head, bar in heads.BARS.items():
        heads.build(APP, str(tmp_path / head), head)
        got = points(tmp_path / head)
        assert got[0] == pytest.approx(max(0.0, 0.177 - bar)) and got[1] == pytest.approx(strong + 0.20 - bar)
    heads.build(APP, str(tmp_path / "g"), "gihwr-only")

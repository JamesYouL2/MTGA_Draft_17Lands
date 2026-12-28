import filecmp
import os
import subprocess
import sys

import pytest

BASE, FIX = os.environ.get("APP_COPY"), os.environ.get("FIX_COPY")
CODE = """
from src.advisor.land_value import strong_land_points as p
def land(text): return {"name": "X", "types": ["Land"], "oracle_text": text, "deck_colors": {"All Decks": {"gihwr": 58.0, "iwd": 4.0}}}
blue, fetch = land("{T}: Add {U}."), land("{1}, {T}: Search your library for a Plains or Island card.")
dual, plain = land("{T}: Add {W} or {U}."), land("{T}: Add {C}.")
print(p(blue, ["W"]), p(blue, ["W", "B"]), p(fetch, ["W", "B"]), p(dual, ["W"]), p(dual, ["W", "B"]), p(plain, ["W"]), p(blue, ["U"]))
"""


@pytest.mark.skipif(not (BASE and FIX), reason="APP_COPY and FIX_COPY not set")
def test_the_copies_differ_only_in_the_two_cases():
    def files(folder):
        return sorted(os.path.relpath(os.path.join(d, n), folder) for d, _, names in os.walk(os.path.join(folder, "src")) for n in names if n.endswith(".py"))

    assert files(BASE) == files(FIX)
    assert [f for f in files(BASE) if not filecmp.cmp(os.path.join(BASE, f), os.path.join(FIX, f), shallow=False)] == ["src/advisor/land_value.py"]

    def points(folder):
        return [float(x) for x in subprocess.run([sys.executable, "-c", CODE], cwd=folder, capture_output=True, text=True, check=True).stdout.split()]

    before, after = points(BASE), points(FIX)
    assert min(before) > 0
    assert after == [0, 0, 0] + before[3:]

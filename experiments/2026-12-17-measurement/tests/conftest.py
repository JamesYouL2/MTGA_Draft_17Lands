import gzip
import os
import shutil
import sys

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, "..", ".."))
DATASET = os.path.join(ROOT, "tests", "data", "MKM_PremierDraft_Data_2024_5_3.json")

# The experiment's scripts, the tools they import, and the app (src/) at the root.
sys.path[:0] = [
    EXP,
    os.path.join(ROOT, "experiments", "2026-11-22-deck-value"),
    os.path.join(ROOT, "experiments", "2026-11-22-deck-value", "judge2"),
    os.path.join(ROOT, "Tools", "DeckScoreFit"),
    os.path.join(ROOT, "Tools", "AdvisorReplay"),
    ROOT,
]


@pytest.fixture(scope="session")
def app():
    from features import App

    return App(DATASET)


@pytest.fixture
def prep(tmp_path):
    """A prep folder whose two rating halves are both the test dataset."""
    d = tmp_path / "prep" / "MKM"
    d.mkdir(parents=True)
    for half in ("a", "b"):
        with open(DATASET, "rb") as src, gzip.open(d / f"ratings_{half}.json.gz", "wb") as dst:
            shutil.copyfileobj(src, dst)
    return str(tmp_path / "prep")

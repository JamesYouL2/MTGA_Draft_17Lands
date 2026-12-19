import gzip
import json

import pytest

import reread_check


def output(path, firsts, charge=None, builds=("a", "b"), pool_n=38, win=0.5):
    recs = []
    for i, first in enumerate(firsts):
        decks = [{"cards": {c: 40}, "win": {"rule": {"C": win}}} for c in builds]
        recs.append({"id": f"d{i}", "decks": decks, "generated": [0, 1],
                     "roles": {"first": builds.index(first), "top": 0}, "shown": [0, 1],
                     "pool": {"A": pool_n}})
    d = {"set": "MKM", "records": recs, **({"charge": charge} if charge else {})}
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(d, f)


def run(tmp_path, labels):
    return reread_check.main(["--old", str(tmp_path / "old"), "--new", str(tmp_path / "new"),
                              "--sets", "MKM", "--labels", *labels])


def test_passes_when_only_a_candidates_first_deck_moves(tmp_path, capsys):
    output(tmp_path / "old/sp/sp-V0-MKM.json.gz", ["a", "a"])
    output(tmp_path / "new/sp/sp-V0-MKM.json.gz", ["a", "a"], "pool")
    output(tmp_path / "old/sp/sp-V3-MKM.json.gz", ["a", "a"])
    output(tmp_path / "new/sp/sp-V3-MKM.json.gz", ["a", "b"], "pool")
    run(tmp_path, ["V0", "V3"])
    out = capsys.readouterr().out
    assert "R0 passed" in out and "| MKM | V3 | 2 | 50.00% |" in out


@pytest.mark.parametrize("label", ["", "V0"])
def test_fails_when_the_apps_first_deck_moves(tmp_path, label):
    name = f"sp-{label + '-' if label else ''}MKM.json.gz"
    output(tmp_path / "old/sp" / name, ["a", "a"])
    output(tmp_path / "new/sp" / name, ["a", "b"], "pool")
    with pytest.raises(SystemExit):
        run(tmp_path, [label] if label else [])


def test_fails_on_different_builds_or_the_old_charge(tmp_path):
    output(tmp_path / "old/sp/sp-V3-MKM.json.gz", ["a"])
    output(tmp_path / "new/sp/sp-V3-MKM.json.gz", ["a"], "pool", builds=("a", "c"))
    with pytest.raises(SystemExit):
        run(tmp_path, ["V3"])
    output(tmp_path / "new/sp/sp-V3-MKM.json.gz", ["a"])  # re-run without --charge pool
    with pytest.raises(SystemExit):
        run(tmp_path, ["V3"])


def test_grades_may_change_on_short_pools_only(tmp_path):
    output(tmp_path / "old/sp/sp-V0-MKM.json.gz", ["a"], win=0.5)
    output(tmp_path / "new/sp/sp-V0-MKM.json.gz", ["a"], "pool", win=0.6)
    run(tmp_path, ["V0"])
    output(tmp_path / "old/sp/sp-V0-MKM.json.gz", ["a"], pool_n=42, win=0.5)
    output(tmp_path / "new/sp/sp-V0-MKM.json.gz", ["a"], "pool", pool_n=42, win=0.6)
    with pytest.raises(SystemExit):
        run(tmp_path, ["V0"])

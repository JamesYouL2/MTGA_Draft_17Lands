"""The presses, the sideboards and the units are as PROTOCOL.md says."""

import csv
import gzip
import io
import json
import os
import sys
from types import SimpleNamespace

HERE = os.path.dirname(os.path.abspath(__file__))
EXP = os.path.dirname(HERE)
ROOT = os.path.abspath(os.path.join(EXP, "..", ".."))
sys.path[:0] = [EXP, os.path.join(ROOT, "Tools", "Experiments"), ROOT]

import pytest  # noqa: E402

import arms  # noqa: E402
import presses  # noqa: E402
import units  # noqa: E402
import verdict  # noqa: E402
from src.advisor import deck_builder  # noqa: E402


def card(name, count=None):
    c = {"name": name, "types": ["Creature"], "colors": ["W"], "mana_cost": "{W}", "cmc": 1}
    return c if count is None else {**c, "count": count}


def test_sideboard_is_what_the_app_gives():
    pool = [card("A"), card("A"), card("B"), card("C"), card("C"), card("C")]
    deck = [card("A", 1), card("C", 2), {**card("Plains"), "count": 17}]
    app = SimpleNamespace(deck_builder=deck_builder)
    assert presses.sideboard(app, pool, deck) == deck_builder.get_sideboard(pool, deck)
    assert {c["name"]: c["count"] for c in presses.sideboard(app, pool, deck)} == {"A": 1, "B": 1, "C": 1}


class Builder:
    """optimize_deck that swaps `swaps` times, then finds nothing."""

    def __init__(self, swaps):
        self.left, self.calls = swaps, 0
        self.active_deck_colors = deck_builder.active_deck_colors

    def optimize_deck(self, deck, sb, pair, colors, metrics, build_context=None):
        self.calls += 1
        if self.left:
            self.left -= 1
            return deck + [card(f"swap {self.calls}", 1)], sb, {}, "Optimized: Power Up (-X, +Y)"
        return deck, sb, {}, "None of the swaps checked improved the deck score."


@pytest.mark.parametrize("swaps, times, made, calls", [(5, 0, 0, 0), (5, 1, 1, 1), (5, 3, 3, 3), (2, 3, 2, 3),
                                                       (2, presses.MOST_PRESSES, 2, 3), (0, 3, 0, 1)])
def test_presses_stop_at_the_first_press_without_a_swap(swaps, times, made, calls):
    app = SimpleNamespace(deck_builder=Builder(swaps), metrics=None)
    deck, _, n = presses.press(app, [card("A", 1)], [], None, times)
    assert (n, app.deck_builder.calls, len(deck)) == (made, calls, 1 + made)


def test_arms_start_with_one_press_and_name_their_presses():
    built = arms.arms(lambda times: (lambda app, pool, times=times: times))
    assert [a.name for a in built] == ["one press", "no press", "three presses", "until no swap"]
    assert [a.deck.call(None, None) for a in built] == [1, 0, 3, presses.MOST_PRESSES]


def dump(path, rows):
    """A game dump: draft_id, build_index, then deck_ and sideboard_ columns."""
    names = sorted({n for r in rows for part in ("deck", "sideboard") for n in r[part]})
    header = ["draft_id", "build_index"] + [f"deck_{n}" for n in names] + [f"sideboard_{n}" for n in names]
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(header)
    for r in rows:
        w.writerow([r["id"], r["build"]] + [r["deck"].get(n, 0) for n in names]
                   + [r["sideboard"].get(n, 0) for n in names])
    with gzip.open(path, "wt", encoding="utf-8", newline="") as f:
        f.write(out.getvalue())


def test_attach_keeps_40_card_decks_of_the_first_build(tmp_path):
    forty = {"Plains": 17, "A": 23}
    rows = [
        {"id": "d1", "build": 0, "deck": forty, "sideboard": {"B": 2}},
        {"id": "d1", "build": 1, "deck": {"Plains": 16, "A": 23, "B": 1}, "sideboard": {"B": 1}},
        {"id": "d2", "build": 0, "deck": {"Plains": 17, "A": 24}, "sideboard": {}},
        {"id": "d3", "build": 0, "deck": forty, "sideboard": {"B": 2}},
        {"id": "d4", "build": 0, "deck": {"Plains": 17, "C": 23}, "sideboard": {}},
    ]
    games = str(tmp_path / "games.csv.gz")
    dump(games, rows)
    sampled = [{"id": d, "pool": p} for d, p in
               [("d1", {"A": 23, "B": 2}), ("d2", {"A": 24}), ("d3", {"A": 23, "B": 2}), ("d4", {"C": 23})]]
    units.write(str(tmp_path / "sampled.json.gz"), sampled)
    units.write(str(tmp_path / "none.json.gz"), [])
    args = SimpleNamespace(games=games, pools=str(tmp_path / "sampled.json.gz"), used=[str(tmp_path / "none.json.gz")],
                           n=2, out=str(tmp_path / "units.json.gz"))
    units.attach(args)
    kept = units.read(args.out)
    # d2's deck has 41 cards; d3 has d1's pool.
    assert [u["id"] for u in kept] == ["d1", "d4"]
    assert kept[0]["deck"] == forty
    args.n = 3
    with pytest.raises(SystemExit):
        units.attach(args)
    units.write(str(tmp_path / "old.json.gz"), {"set": "X", "pools": [{"id": "d4:0"}]})
    args.n, args.used = 2, [str(tmp_path / "old.json.gz")]
    with pytest.raises(SystemExit, match="used before"):
        units.attach(args)


def report(c_three, c_until, three_ok=True, until_ok=True):
    def arm(c, ok):
        return {"measures": {"mean of sets": {"C": [c, 0.01, 1], "C+": [c, 0.01, 1]}}, "passes": ok}

    return {"three presses": arm(c_three, three_ok), "until no swap": arm(c_until, until_ok)}


@pytest.mark.parametrize("drafters, suggested, port", [
    (report(0.10, 0.11), report(0, 0), "three presses"),
    (report(0.10, 0.12), report(0, 0), "until no swap"),
    (report(0.10, 0.20, three_ok=False), report(0, 0), "until no swap"),
    (report(0.10, 0.20), report(0, 0, until_ok=False), "three presses"),
    (report(0.10, 0.20, three_ok=False, until_ok=False), report(0, 0), None),
])
def test_the_simplest_passing_arm_wins_unless_the_wider_one_gains_more(drafters, suggested, port):
    assert verdict.choose({"drafters": drafters, "suggested": suggested})[1] == port


def test_sizes_are_the_registered_ones():
    with open(os.path.join(EXP, "sizes.json"), encoding="utf-8") as f:
        sizes = json.load(f)
    assert sizes["pools"] == {s: 5000 for s in ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "LTR",
                                                 "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA")}

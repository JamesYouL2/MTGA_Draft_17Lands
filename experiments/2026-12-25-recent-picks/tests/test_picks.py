import copy
import gzip
import json
import os

import pytest

import pick_report as rep

ratings = rep.ratings


def gz(path, text):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(text)
    return str(path)


def test_win_rates_stay_and_only_shown_recent_picks_replace_the_whole_sets(tmp_path):
    games = ["expansion,event_type,draft_id,draft_time,game_time,build_index,main_colors,won,deck_A,opening_hand_A,drawn_A,tutored_A"]
    picks = ["expansion,event_type,draft_id,draft_time,rank,pack_number,pick_number,pick,pack_card_A"]
    for week, (day, n) in enumerate(((1, 1100), (8, 600), (15, 600), (22, 600), (29, 600), (36, 600))):
        when = f"2026-01-{day:02d}" if day < 32 else f"2026-02-{day - 31:02d}"
        games += [f"X,P,d{i % 50},{when} 01:00:00,{when} 02:00:00,0,WU,{week % 2 == 0},1,1,0,0" for i in range(n)]
        # A is taken 300 times a week at pick week + 1, B 150 times, Plains always; d0 is held out.
        for name, k in (("A", 300), ("B", 150), ("Plains", 300)):
            picks += [f"X,P,a,{when} 01:00:00,gold,0,{week},{name},1"] * k
        picks += [f"X,P,d0,{when} 01:00:00,gold,0,14,A,1"] * 300 if week == 3 else []
    stats = lambda: {"All Decks": {"gihwr": 1.0, "ata": 9.0, "samples": 9}}
    data = {"card_ratings": {str(i): {"name": n, "types": ["Creature"], "deck_colors": stats()} for i, n in enumerate(("A // Z", "B", "Plains"))}}
    out = tmp_path / "out"
    ratings.main(["--games", gz(tmp_path / "g", "\n".join(games) + "\n"), "--dump", gz(tmp_path / "p", "\n".join(picks) + "\n"),
                  "--drafts", gz(tmp_path / "d", json.dumps([{"id": "d0"}])), "--template", gz(tmp_path / "t", json.dumps(data)),
                  "--set", "DMU", "--out", str(out)])
    read = lambda n: [c["deck_colors"]["All Decks"] for c in json.load(gzip.open(out / f"{n}.json.gz", "rt"))["card_ratings"].values()]
    assert {f[:-8] for f in os.listdir(out) if f.endswith(".gz")} == set(rep.cells("DMU")) | {"late21", "late28", "late35"}
    ata = lambda n: [c["ata"] for c in read(n)]
    # B has 150 picks in the last week: below 200, it keeps its whole-set 2.5. Two weeks show it. Plains never.
    assert (ata("d28-all"), ata("d28-p7"), ata("d28-p14")) == ([2.5, 2.5, 0.0], [4.0, 2.5, 0.0], [3.5, 3.5, 0.0])
    assert ata("late28") == [5.5, 5.5, 0.0]
    assert [c["gihwr"] for c in read("d28-p7")] == [c["gihwr"] for c in read("d28-all")] and read("d28-all")[0]["gihwr"] > 0
    assert json.load(open(out / "days.json")) == {"d0": 22}
    p = json.load(open(out / "predict.json"))
    assert p["d28-p7"]["all cards"] == {"cards": 2, "rms": pytest.approx(((1.5**2 + 3**2) / 2) ** 0.5)} and p["d28-p7"]["kept from the whole set"] == 1

    # The report's own check that nothing but average picks differs.
    prep = tmp_path / "prep"
    prep.mkdir()
    out.rename(prep / "DMU")
    assert rep.rates_differ(str(prep), "DMU") == []
    path = prep / "DMU" / "d28-p7.json.gz"
    bad = json.load(gzip.open(path, "rt"))
    bad["card_ratings"]["0"]["deck_colors"]["All Decks"]["gihwr"] += 1
    gz(path, json.dumps(bad))
    assert len(rep.rates_differ(str(prep), "DMU")) == 1


def a_set(code, gain=0.0):
    rec = lambda win: {"sim": True, "win": dict.fromkeys(rep.JUDGES, win), "facts": {}}
    lab = {c: {i: rec(50.0 + (0 if c.endswith("all") else gain)) for i in range(4)} for c in rep.cells(code)}
    return {**lab, f"check-{rep.AGAIN}": {0: copy.deepcopy(lab[rep.AGAIN][0])}}


def test_checks_catch_each_fault():
    assert rep.check({"DMU": a_set("DMU"), "NEO": a_set("NEO")}, ["DMU", "NEO"], 4) == [] and rep.check({}, ["DMU"], 4)
    for fault in (lambda s: s["d28-p7"].pop(1), lambda s: s.pop("d35-p14"), lambda s: s["d21-all"].pop(0),
                  lambda s: s["check-d28-p14"][0]["win"].update(C=1.0), lambda s: s["d35-all"][2].update(win=None)):
        bad = a_set("DMU")
        fault(bad)
        assert rep.check({"DMU": bad}, ["DMU"], 4)


def test_the_panel_reads_pack_1_and_the_truth_pack_3_from_the_same_side():
    class Calc:
        def calculate_pack_signals(self, cards, pick):
            return {c: float(pick) for c in cards}

        def _add_card_quality(self, card, bucket):
            bucket[card] += 1.0

    app = type("App", (), {"cards": staticmethod(list)})
    draft = {"picks": [[1, 2, "W", ["W"], []], [1, 5, "U", ["U", "W"], []], [2, 4, "G", ["G"], []],
                       [3, 1, "R", ["R"], []], [3, 2, "B", ["B"], []], [3, 8, "B", ["B"], []], [3, 9, "G", ["G"], []]]}
    assert rep.panel(Calc(), app, draft) == [7.0, 5.0, 0.0, 0.0, 0.0]
    assert rep.flow(Calc(), app, draft) == [0.0, 0.0, 2.0, 0.0, 0.0]


def test_agreement_uses_the_same_drafts_for_every_option():
    truth = [[1, 2, 3, 4, 5], [5, 4, 3, 2, 1], [1, 2, 3, 4, 5]]
    a = rep.agreement({"all": [[1, 2, 3, 4, 5], [1, 2, 3, 4, 5], [1, 2, 3, 4, 5]],
                       "p7": [[2, 4, 6, 8, 10], [5, 4, 3, 2, 1], [0, 0, 0, 0, 0]]}, truth)
    assert a["raw drafts"] == 2 and a["raw"] == pytest.approx({"all": 0.0, "p7": 1.0})
    # With each color's average off, an option that always says the same says nothing.
    assert a["own drafts"] == 0


def test_readings_average_days_then_sets():
    found = {("DMU", 21): {"raw": {"all": 0.1, "p7": 0.2}}, ("DMU", 28): {"raw": {"all": 0.1, "p7": 0.4}}, ("NEO", 21): {"raw": {"all": 0.1, "p7": 0.1}}}
    assert rep.panel_reading(found, "raw", "p7", "all")["sets"] == pytest.approx({"DMU": 0.2, "NEO": 0.0})
    assert rep.panel_reading(found, "raw", "p7", "all", 28)["sets"] == pytest.approx({"DMU": 0.3})
    assert rep.pairs("1 week", "NEO") == [("d21-p7", "d21-all"), ("d28-p7", "d28-all")]


def test_rules_and_choice():
    r = lambda low, high=1.0: {"mean": 0.0, "low": low, "high": high}
    decks = dict.fromkeys(rep.JUDGES, r(-0.04))
    assert rep.may(decks, r(-0.004))[1] and not rep.may(decks, r(-0.006))[1]
    assert not rep.may({**decks, "D": r(-0.06)}, r(0.0))[1]
    both, clear, unclear = {"1 week": True, "2 weeks": True}, r(-0.2, -0.1), r(-0.2, 0.1)
    assert rep.choose(both, clear).endswith("2 weeks") and rep.choose(both, unclear).endswith("1 week")
    assert rep.choose({**both, "1 week": False}, unclear).endswith("2 weeks")
    assert rep.choose({"1 week": False, "2 weeks": False}, clear).startswith("no change")

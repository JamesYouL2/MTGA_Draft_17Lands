import copy
import gzip
import json
import os

import pytest

import window_report as rep

ratings = rep.windows
STATS = lambda: {"All Decks": {"gihwr": 1.0, "ata": 9.0, "samples": 9, "gihwr_estimate": 77.0}, "WU": {"gihwr": 1.0, "samples": 9}}


def gz(path, text):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        f.write(text)
    return str(path)


def prep(tmp_path, code):
    """1,100 games on day 1, then 600 in each later week: won in weeks 1, 3 and 5 and after."""
    games = ["expansion,event_type,draft_id,draft_time,game_time,build_index,main_colors,won,deck_A,opening_hand_A,drawn_A,tutored_A"]
    picks = ["expansion,event_type,draft_id,draft_time,rank,pack_number,pick_number,pick,pack_card_A"]
    for week, (day, n) in enumerate(((1, 1100), (8, 600), (15, 600), (22, 600), (29, 600), (36, 600))):
        when = f"2026-01-{day:02d}" if day < 32 else f"2026-02-{day - 31:02d}"
        games += [f"X,P,d{i % 50},{when} 01:00:00,{when} 02:00:00,0,WU,{week % 2 == 0},1,1,0,0" for i in range(n)]
        picks += [f"X,P,{who},{when} 01:00:00,gold,0,{week if who != 'd0' else 14},A,1" for who in ("a", "d0")]
    data = {"card_ratings": {"1": {"name": "A // B", "types": ["Creature"], "deck_colors": STATS()},
                             "2": {"name": "Nobody", "types": ["Creature"], "deck_colors": STATS()}}}
    out = tmp_path / "out"
    ratings.main(["--games", gz(tmp_path / "g", "\n".join(games) + "\n"), "--dump", gz(tmp_path / "p", "\n".join(picks) + "\n"),
                  "--drafts", gz(tmp_path / "d", json.dumps([{"id": "d0"}])), "--template", gz(tmp_path / "t", json.dumps(data)),
                  "--set", code, "--out", str(out)])
    read = lambda n: json.load(gzip.open(out / f"{n}.json.gz", "rt"))["card_ratings"]
    return {n[:-8]: read(n[:-8]) for n in os.listdir(out) if n.endswith(".gz")}


def test_each_window_has_its_own_days_and_no_later_or_held_game(tmp_path):
    made = prep(tmp_path, "DMU")
    assert set(made) == set(rep.cells("DMU")) | {"late21", "late28", "late35"}
    a = lambda n: made[n]["1"]["deck_colors"]["All Decks"]
    week, first = 588, 1078  # 1 of 50 drafts is held out
    assert a("d21-all")["samples"] == first + 2 * week and a("d21-w14")["samples"] == 2 * week
    assert (a("d28-w7")["gihwr"], a("d35-w7")["gihwr"], a("d35-w7")["samples"]) == (0.0, 100.0, week)
    assert a("d28-w14")["gihwr"] == 50.0 and a("d28-w21")["gihwr"] == pytest.approx(33.33)
    assert a("d35-w28")["samples"] == 4 * week and a("d35-all")["samples"] == first + 4 * week
    assert [a(f"late{d}")["gihwr"] for d in (21, 28, 35)] == [33.33, 50.0, 0.0]
    # Average picks: week k's is k, and the held draft's 15 never counts.
    assert (a("d21-all")["ata"], a("d28-w14")["ata"], a("late28")["ata"]) == (2.0, 3.5, 5.5)
    assert made["d28-w14"]["2"]["deck_colors"]["All Decks"]["ata"] == 0.0
    assert not any("gihwr_estimate" in c["deck_colors"]["All Decks"] for d in made.values() for c in d.values())


def test_short_sets_have_no_day_35():
    assert set(rep.cells("NEO")) == {"d21-all", "d21-w7", "d21-w14", "d28-all", "d28-w7", "d28-w14", "d28-w21"}
    assert rep.option_pairs("4 weeks", "NEO") == [] and rep.option_pairs("4 weeks", "DMU") == [("d35-w28", "d35-all")]
    # Without week 1 is days 8 on, whatever the day.
    for code in ("NEO", "DMU"):
        assert all(rep.cells(code)[a][0] == 8 for a, _ in rep.option_pairs("no week 1", code))


def rec(win):
    return {"sim": True, "win": dict.fromkeys(("deck score", "C", "C+", "D"), win), "facts": {}}


def a_set(code, gain):
    lab = {c: {i: rec(50.0 + gain.get(c, 0.0)) for i in range(4)} for c in [*rep.cells(code), rep.POWER]}
    return {**lab, f"check-{rep.AGAIN}": {0: copy.deepcopy(lab[rep.AGAIN][0])}}


def test_checks_catch_each_fault():
    assert rep.check({"DMU": a_set("DMU", {}), "NEO": a_set("NEO", {})}, ["DMU", "NEO"], 4) == []
    assert rep.check({}, ["DMU"], 4)
    for fault in (lambda s: s["d28-w21"].pop(1), lambda s: s.pop("d35-w28"), lambda s: s.pop(rep.POWER), lambda s: s["d21-all"].pop(0),
                  lambda s: s["check-d28-w14"].update({0: rec(1.0)}), lambda s: s["d35-all"][2].update(win=None)):
        bad = a_set("DMU", {})
        fault(bad)
        assert rep.check({"DMU": bad}, ["DMU"], 4)


def test_a_reading_averages_a_sets_days_then_the_sets_that_have_them():
    sets = {"DMU": a_set("DMU", {"d28-w21": 0.1, "d35-w21": 0.3, "d35-w28": 0.4}), "NEO": a_set("NEO", {"d28-w21": 0.4})}
    r = rep.reading(sets, lambda c: rep.option_pairs("3 weeks", c), rep.er.win("C"))
    assert r["sets"] == pytest.approx({"DMU": 0.2, "NEO": 0.4}) and r["mean"] == pytest.approx(0.3) and r["se"] == pytest.approx(0.1)
    assert rep.reading(sets, lambda c: rep.option_pairs("4 weeks", c), rep.er.win("C"))["sets"] == pytest.approx({"DMU": 0.4})


def test_rules_and_choice():
    r = lambda m, half=0.03: {"mean": m, "se": half / 2, "low": m - half, "high": m + half}
    e = lambda m, **k: {"all": dict.fromkeys(("deck score", "C", "C+", "D"), r(m, **k)), "days": {21: dict.fromkeys(("deck score", "C"), r(m))}}
    assert rep.verdict(e(0.06))[1] and not rep.verdict(e(0.04))[1] and not rep.verdict(e(0.06, half=0.07))[1]
    worse = e(0.06)
    worse["days"][28] = {"deck score": r(0.1), "C": r(-0.04)}
    assert not rep.verdict(worse)[1]
    c = {"1 week": 0.05, "2 weeks": 0.1, "3 weeks": 0.3, "4 weeks": 0.2, "no week 1": 0.15}
    none = dict.fromkeys(rep.OPTIONS, False)
    assert rep.choose(none, c).startswith("no change")
    assert rep.choose({**none, "3 weeks": True, "2 weeks": True}, c) == "port 2 weeks, as 17Lands' preset"
    assert rep.choose({**none, "3 weeks": True, "4 weeks": True}, c) == "port 3 weeks, from stored daily snapshots"


def test_average_picks_pass_on_most_sets_and_a_clear_fall():
    assert rep.picks_pass({i: -0.3 if i < 12 else 0.1 for i in range(15)})
    assert not rep.picks_pass({i: -0.5 if i < 11 else 0.1 for i in range(15)})
    assert not rep.picks_pass({i: -0.1 for i in range(15)})


def test_prediction_errors_leave_out_the_shift_and_the_later_noise():
    from random import Random

    rng, names = Random(1), [f"c{i}" for i in range(400)]
    count = lambda p, n: [n, sum(rng.random() < p for _ in range(n)), 0, 0]
    true = {n: 0.5 + rng.gauss(0, 0.03) for n in names}
    now = {"All Decks": {n: count(true[n] + 0.02, 1000) for n in names}}  # everyone 2 points better: no card gains
    later = {"All Decks": {n: count(true[n], 1000) for n in names}}
    r = ratings.predicts(now, {n: (3.0, 60) for n in names}, later, {n: (4.0, 60) for n in names}, names)
    assert r["own_noise"] == pytest.approx(2.5, abs=0.1) and r["error2"] == pytest.approx(r["own_noise"], abs=0.6)
    assert r["pick_rms"] == 1.0 and r["cards"] == r["pick_cards"] == 400

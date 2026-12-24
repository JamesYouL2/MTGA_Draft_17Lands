import copy
import gzip
from datetime import date

import pytest

import early_report as rep
import ratings


def card(name, overall, n, pair=None, types=("Creature",)):
    groups = {"All Decks": {"gihwr": overall, "samples": n}}
    if pair:
        groups["WU"] = {"gihwr": pair[0], "samples": pair[1]}
    return {"name": name, "types": list(types), "deck_colors": groups}


def data():
    return {"card_ratings": {"1": card("A", 60.0, 5000, (64.0, 1000)), "2": card("B", 50.0, 5000, (0.0, 300)),
                             "3": card("New // Back", 0.0, 200), "4": card("Plains", 0.0, 0, types=("Basic", "Land")),
                             "5": card("Never picked", 0.0, 10)}}


def rate(d, key, group="All Decks"):
    return d["card_ratings"][key]["deck_colors"][group]["gihwr"]


def test_shrink_moves_only_rated_pairs_halfway_at_the_constant():
    before = data()
    out = ratings.shrink(before)
    assert rate(out, "1", "WU") == 62.0 and rate(out, "2", "WU") == 0.0
    assert [rate(out, k) for k in "12345"] == [rate(before, k) for k in "12345"] and before == data()


def test_fill_rates_only_unrated_cards_that_were_picked():
    # Mean 55, SD 5: a card taken 2.5th on average is half an SD above the mean.
    out = ratings.fill(data(), {"A": 1.0, "New": 2.5, "Plains": 13.0})
    assert rate(out, "3") == 57.5
    assert [rate(out, k) for k in "1245"] == [60.0, 50.0, 0.0, 0.0]


def test_both_is_fill_then_shrink():
    v = ratings.versions(data(), {"New": 2.5})
    assert rate(v["both"], "3") == 57.5 and rate(v["both"], "1", "WU") == 62.0
    assert v["base"] == data()


def games(path):
    rows = ["expansion,event_type,draft_id,draft_time,game_time,build_index,main_colors,won,"
            "deck_A,opening_hand_A,drawn_A,tutored_A"]
    for when, n, won in (("2026-01-01", 3, True), ("2026-01-02", 1100, True), ("2026-01-05", 40, False),
                         ("2026-01-16", 7, True)):
        rows += [f"X,P,d{i % 50},{when} 01:00:00,{when} 02:00:00,0,WU,{won},1,1,0,0" for i in range(n)]
    with gzip.open(path, "wt") as f:
        f.write("\n".join(rows) + "\n")


def test_games_fall_in_their_day_and_held_drafts_are_left_out(tmp_path):
    path = str(tmp_path / "g.csv.gz")
    games(path)
    start, _ = ratings.first_day(path)
    assert start == date(2026, 1, 2)
    seen = {b: ratings.bucket((path, set(), start, b))[1].get("All Decks", {}).get("A", [0])[0] for b in ratings.BUCKETS}
    # The three games before day 1 belong to no bucket; the 16th is day 15.
    assert seen == {1: 1100, 2: 0, 3: 0, 7: 40, 14: 0, "late": 7}
    assert ratings.bucket((path, {"d0"}, start, 1))[1]["WU"]["A"] == [1078, 1078, 0, 0]


def test_average_picks_add_up_by_day(tmp_path):
    path = str(tmp_path / "d.csv.gz")
    rows = ["expansion,event_type,draft_id,draft_time,rank,pack_number,pick_number,pick,pack_card_A"]
    rows += [f"X,P,{who},{when} 01:00:00,gold,0,{n},{name},1" for who, when, n, name in (
        ("a", "2026-01-02", 0, "A"), ("b", "2026-01-03", 4, "A"), ("held", "2026-01-02", 9, "A"),
        ("a", "2026-01-02", 1, '"B, the C"'), ("c", "2026-02-20", 13, "A"))]
    with gzip.open(path, "wt") as f:
        f.write("\n".join(rows) + "\n")
    out = ratings.average_picks(path, {"held"}, date(2026, 1, 2))
    assert out[1] == {"A": 1.0, "B, the C": 2.0} and out[2]["A"] == out[14]["A"] == 3.0


def rec(win):
    return {"sim": True, "win": dict.fromkeys(("deck score", "C", "C+", "D"), win), "facts": {}}


def a_set(gain=0.0):
    lab = {c: {i: rec(50.0 + (0 if "base" in c else gain)) for i in range(4)} for c in rep.CELLS + [rep.POWER]}
    return {**lab, "check-" + rep.AGAIN: {0: rec(50.0 + gain)}}


def test_checks_catch_each_fault():
    assert rep.check({"MKM": a_set()}, ["MKM"], 4) == []
    assert rep.check({}, ["MKM"], 4)
    for fault in (lambda s: s["d3-fill"].pop(1), lambda s: s["d1-base"].pop(0), lambda s: s.pop(rep.POWER),
                  lambda s: s["check-d1-both"].update({0: rec(1.0)}), lambda s: s.pop("check-d1-both"),
                  lambda s: s["d7-both"][2].update(win=None)):
        bad = copy.deepcopy(a_set())
        fault(bad)
        assert rep.check({"MKM": bad}, ["MKM"], 4)


def test_a_reading_weighs_sets_equally_and_takes_its_error_between_them():
    sets = {"A": a_set(0.1), "B": a_set(0.3)}
    r = rep.reading(sets, [("d1-both", "d1-base"), ("d2-both", "d2-base")], rep.win("C"))
    assert r["mean"] == pytest.approx(0.2) and r["se"] == pytest.approx(0.1)
    assert r["low"] == pytest.approx(0.2 - 12.71 * 0.1) and r["sets"]["B"] == pytest.approx(0.3)


def readings(early=0.2, late=0.0, half=0.03):
    r = lambda m: {"mean": m, "se": half / 2, "low": m - half, "high": m + half}
    judges = ("deck score", "C", "C+", "D")
    return {"early": {j: r(early) for j in judges}, "days": {d: {j: r(late if d == 14 else early) for j in judges}
                                                              for d in rep.DAYS}}


def test_rules():
    assert rep.verdict(readings())[1]
    assert not rep.verdict(readings(early=0.04))[1]
    assert not rep.verdict(readings(early=0.06, half=0.07))[1]
    assert not rep.verdict(readings(late=-0.03))[1]
    for judge, key in (("D", "2. C+ and D early"), ("C", "1. early gain")):
        e = readings()
        e["early"][judge] = {"mean": -0.1, "se": 0.01, "low": -0.12, "high": -0.08}
        assert not rep.verdict(e)[0][key]
    e = readings()
    e["days"][7]["C"] = {"mean": -0.04, "se": 0.01, "low": -0.06, "high": -0.02}
    assert not rep.verdict(e)[0]["4. no day worse"]


def test_what_is_ported():
    c = {"shrink": 0.2, "fill": 0.1, "both": 0.3}
    f = lambda *ok: rep.choose({h: h in ok for h in rep.HEADS}, c)
    assert f("shrink", "fill", "both") == "port shrink and fill"
    assert f("shrink", "fill") == f("shrink", "both") == "port shrink alone"
    assert f("fill") == "port fill alone" and f().startswith("no change") and f("both").startswith("no change (both")

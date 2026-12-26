"""Recent average picks with whole-set win rates: checks, decks, the open-colors panel, rules (PROTOCOL.md).

    python pick_report.py --results RESULTS --prep PREP --src APP_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 400 --json out.json
"""

import argparse
import glob
import gzip
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-25-recent-window"))
import window_report as wr  # noqa: E402

sys.path.insert(0, HERE)
import pick_ratings as ratings  # noqa: E402

er, days_of, cells = wr.er, wr.days_of, ratings.cells
OPTIONS = {"1 week": "p7", "2 weeks": "p14"}
AGAIN = "d28-p14"
JUDGES = ("deck score", "C", "C+", "D")
DECK_MARGIN, PANEL_MARGIN, PANEL_DRAFTS = 0.05, 0.005, 100
COLORS = "WUBRG"
MOVED = 0.005  # points; less is the same deck with the set's mean a hair off


def pairs(option, code, day=None):
    return [(f"d{d}-{OPTIONS[option]}", f"d{d}-all") for d in days_of(code) if day in (None, d)]


def check(sets, expected, drafts):
    fails = [f"{c}: no results" for c in expected if c not in sets]
    for code, lab in sorted(sets.items()):
        want = set(cells(code)) | {f"check-{AGAIN}"}
        if set(lab) != want:
            fails.append(f"{code}: cells {sorted(set(lab) ^ want)} missing or not expected")
        base = lab.get("d21-all", {})
        if len(base) != drafts:
            fails.append(f"{code}: {len(base)} drafts, not {drafts}")
        for cell in cells(code):
            c = lab.get(cell, {})
            if set(c) != set(base) or any(c[i]["sim"] != base[i]["sim"] for i in c):
                fails.append(f"{code} {cell}: not the same drafts as d21-all")
                continue
            sims = [r for r in c.values() if r["sim"]]
            lost = sum(r["win"] is None for r in sims)
            if lost > er.LEFT_OUT * len(sims):
                fails.append(f"{code} {cell}: {lost} of {len(sims)} decks not graded")
        again = lab.get(f"check-{AGAIN}", {})
        if not again or any(again[i] != lab.get(AGAIN, {}).get(i) for i in again):
            fails.append(f"{code} {AGAIN}: missing or different when repeated")
    return fails


def rates_differ(prep, code):
    """Days on which an option's ratings differ from the base in more than the average pick."""
    def read(name):
        with gzip.open(os.path.join(prep, code, f"{name}.json.gz"), "rt", encoding="utf-8") as f:
            data = json.load(f)
        for card in data["card_ratings"].values():
            card.get("deck_colors", {}).get(ratings.ALL, {}).pop("ata", None)
        return data
    return [f"{code} d{d}-{o}: more than the average picks differ" for d in days_of(code)
            for base in [read(f"d{d}-all")] for o in OPTIONS.values() if read(f"d{d}-{o}") != base]


# --- the open-colors panel

def panel(calc, app, draft):
    """The app's color scores after pack 1 (app_controller.refresh_ui_data)."""
    scores = dict.fromkeys(COLORS, 0.0)
    for pack, pick, _, seen, *_ in draft["picks"]:
        if pack == 1:
            for c, v in calc.calculate_pack_signals(app.cards(seen), pick).items():
                scores[c] += v
    return [scores[c] for c in COLORS]


def flow(calc, app, draft):
    """Each color's quality above the mean in pack 3, picks 2 to 8."""
    bucket = dict.fromkeys(COLORS, 0.0)
    for pack, pick, _, seen, *_ in draft["picks"]:
        if pack == 3 and 2 <= pick <= 8:
            for card in app.cards(seen):
                calc._add_card_quality(card, bucket)
    return [bucket[c] for c in COLORS]


def agreement(scores, truth):
    """{"raw", "own": mean correlation over the colors} for {option: drafts x 5} against
    drafts x 5, on the drafts no option leaves out; "own" takes each color's average off."""
    out = {}
    for name, change in (("raw", lambda m: m), ("own", lambda m: m - m.mean(axis=0))):
        s, t = {o: change(np.asarray(m, float)) for o, m in scores.items()}, change(np.asarray(truth, float))
        ok = np.all([m.std(axis=1) > 1e-9 for m in (*s.values(), t)], axis=0)
        z = lambda m: (m[ok] - m[ok].mean(axis=1, keepdims=True)) / m[ok].std(axis=1, keepdims=True)
        out[name] = {o: float((z(m) * z(t)).mean(axis=1).mean()) for o, m in s.items()}
        out[f"{name} drafts"] = int(ok.sum())
    return out


def panel_job(job):
    prep, code, day, src, limit = job
    if os.path.abspath(src) not in sys.path:
        sys.path.insert(0, os.path.abspath(src))
    import replay
    from src.signals import SignalCalculator

    app = lambda n: replay.App(os.path.join(prep, code, f"{n}.json.gz"))
    with open(os.path.join(prep, code, "days.json")) as f:
        when = json.load(f)
    with gzip.open(os.path.join(prep, code, "drafts.json.gz"), "rt", encoding="utf-8") as f:
        drafts = [d for d in json.load(f) if when.get(d["id"], 0) > day][:limit]
    late = app(f"late{day}")
    calc = SignalCalculator(late.metrics)
    truth, scores = [flow(calc, late, d) for d in drafts], {}
    for o in ("all", *OPTIONS.values()):
        a = app(f"d{day}-{o}")
        calc = SignalCalculator(a.metrics)
        scores[o] = [panel(calc, a, d) for d in drafts]
    return code, day, agreement(scores, truth)


def panel_reading(found, kind, head, base, day=None):
    """head minus base in correlation, averaged over a set's days, then over sets."""
    per = {}
    for (code, d), a in found.items():
        if day in (None, d):
            per.setdefault(code, []).append(a[kind][head] - (a[kind][base] if base else 0.0))
    return wr.spread({c: sum(x) / len(x) for c, x in per.items()})


# --- rules

def may(decks, seen):
    rules = {"1. decks no worse": all(decks[j]["low"] > -DECK_MARGIN for j in JUDGES),
             "2. panel no worse": seen["low"] > -PANEL_MARGIN}
    return rules, all(rules.values())


def choose(passes, between):
    """between: 1 week's panel minus 2 weeks'."""
    ok = [o for o in OPTIONS if passes[o]]
    if not ok:
        return "no change: average picks stay on every day so far"
    if len(ok) == 1:
        return f"may be ported: {ok[0]}"
    return "may be ported: " + ("2 weeks" if between["high"] < 0 else "1 week")


def cell(r):
    return f"{r['mean']:+.4f} ({r['low']:+.4f} to {r['high']:+.4f})"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--results", "--prep", "--src", "--json"):
        ap.add_argument(name, required=True)
    ap.add_argument("--judges", nargs="+", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--panel-limit", type=int, default=None, help="Smoke runs only")
    ap.add_argument("--smoke", action="store_true", help="Say that no number is a result")
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    from features import App

    with Pool(4, maxtasksperchild=4) as pool:
        found = {(c, d): a for c, d, a in pool.imap_unordered(
            panel_job, [(args.prep, c, d, args.src, args.panel_limit) for c in args.sets for d in days_of(c)], chunksize=1)}
    judges = [er.grade.Judge(p) for p in args.judges]
    sets, seconds, notes, predict, fails = {}, 0, {}, {}, []
    for code in args.sets:
        lab, s, n = wr.load_set(args.results, args.prep, code, App, judges)
        if lab:
            sets[code] = lab
        seconds += sum(s.values())
        if n:
            notes[code] = n
        with open(os.path.join(args.prep, code, "predict.json")) as f:
            predict[code] = json.load(f)
        fails += rates_differ(args.prep, code)
    fails += check(sets, args.sets, args.drafts)
    few = {} if args.smoke else {k: a for k, a in found.items() if a["raw drafts"] < PANEL_DRAFTS}
    found = {k: a for k, a in found.items() if k not in few}
    fails += [f"{c}: no day with {PANEL_DRAFTS} panel drafts" for c in args.sets if not any(k[0] == c for k in found)]
    rep = {"failures": fails, "notes": notes, "predict": predict, "panel": {f"{c}-d{d}": a for (c, d), a in found.items()}}

    def save():
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)

    print("# Recent average picks, whole-set win rates\n")
    if args.smoke:
        print("**Smoke run: no number here is a result.**\n")
    print(f"Process hours: {seconds / 3600:.1f}. Decks left out or noted: {notes or 'none'}.\n\n## R0, checks\n")
    if fails:
        print(f"**FAILED** ({len(fails)}):\n\n" + "\n".join(f"- {x}" for x in fails[:60]))
        save()
        raise SystemExit(1)
    print("Passed.\n")

    print("## Decks: recent average picks minus every day's\n\nWin-rate points (95% interval over sets).\n")
    print("| option | day | " + " | ".join(JUDGES) + " | decks changed |\n|" + "---|" * (len(JUDGES) + 3))
    rep["decks"], rep["panel readings"], passes, rules = {}, {}, {}, {}
    all_days = sorted({d for c in sets for d in days_of(c)})
    for o in OPTIONS:
        row = rep["decks"][o] = {}
        for day in (None, *all_days):
            r = row[day or "all"] = {j: wr.reading(sets, lambda c: pairs(o, c, day), er.win(j)) for j in JUDGES}
            moved = [any(abs(sets[c][a][i]["win"][j] - sets[c][b][i]["win"][j]) > MOVED for j in JUDGES)
                     for c in sets for a, b in pairs(o, c, day) for i in sets[c][a] if sets[c][a][i]["win"] and sets[c][b][i]["win"]]
            r["changed"] = sum(moved) / len(moved)
            print(f"| {o} | {day or '**all**'} | " + " | ".join(cell(r[j]) for j in JUDGES) + f" | {100 * r['changed']:.1f}% |")

    print("\n## Open-colors panel: correlation with what pack 3 brings\n\nRecent minus every day's (95% interval over sets).\n")
    level = {k: panel_reading(found, k, "all", None) for k in ("raw", "own")}
    rep["panel level"] = level
    print(f"With every day's average picks: {level['raw']['mean']:.3f}; with each color's average taken off {level['own']['mean']:.3f}. "
          f"Drafts: {sum(a['raw drafts'] for a in found.values())} over {len(found)} set-days. "
          f"Left out for few drafts: {', '.join(f'{c} day {d}' for c, d in sorted(few)) or 'none'}.\n")
    print("| option | day | correlation | each color's average off |\n|---|---|---|---|")
    for o, name in OPTIONS.items():
        rep["panel readings"][o] = {}
        for day in (None, *all_days):
            r = rep["panel readings"][o][day or "all"] = {k: panel_reading(found, k, name, "all", day) for k in ("raw", "own")}
            print(f"| {o} | {day or '**all**'} | {cell(r['raw'])} | {cell(r['own'])} |")
        rules[o], passes[o] = may(rep["decks"][o]["all"], rep["panel readings"][o]["all"]["raw"])
    between = rep["1 week minus 2 weeks"] = panel_reading(found, "raw", "p7", "p14")
    print(f"\n1 week minus 2 weeks: {cell(between)}.\n\n## Rules\n")
    keys = list(rules["1 week"])
    print("| option | " + " | ".join(keys) + " | may be ported |\n|" + "---|" * (len(keys) + 2))
    for o in OPTIONS:
        print(f"| {o} | " + " | ".join("yes" if rules[o][k] else "no" for k in keys) + f" | {'**yes**' if passes[o] else 'no'} |")
    rep["rules"], rep["verdict"] = rules, "smoke" if args.smoke else choose(passes, between)
    print(f"\n**Verdict:** {rep['verdict']}\n")

    print("## Average picks: typical miss against the picks after the day\n\nIn picks, mean over sets and days.\n")
    print("| option | all cards | unrated cards | cards kept on the whole set |\n|---|---|---|---|")
    for o in ("all", *OPTIONS.values()):
        rows = [p[f"d{d}-{o}"] for c, p in predict.items() for d in days_of(c)]
        avg = lambda k: np.mean([r[k]["rms"] for r in rows if r[k]["rms"] is not None])
        print(f"| {o} | {avg('all cards'):.2f} | {avg('unrated'):.2f} | {np.mean([r['kept from the whole set'] for r in rows]):.0f} |")
    print("\n## By set\n\n| set | " + " | ".join(f"{o}: deck score; C; panel" for o in OPTIONS) + " |\n|" + "---|" * (len(OPTIONS) + 1))
    for c in sorted(sets):
        print(f"| {c} | " + " | ".join(
            f"{rep['decks'][o]['all']['deck score']['sets'][c]:+.3f}; {rep['decks'][o]['all']['C']['sets'][c]:+.3f}; "
            f"{rep['panel readings'][o]['all']['raw']['sets'][c]:+.4f}" for o in OPTIONS) + " |")
    save()


if __name__ == "__main__":
    main()

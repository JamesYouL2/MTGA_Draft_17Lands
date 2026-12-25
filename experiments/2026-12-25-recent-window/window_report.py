"""Recent weeks against every day so far: checks, readings, rules (PROTOCOL.md).

    python window_report.py --results RESULTS --prep PREP --src APP_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 400 --json out.json

A window minus all days so far, on the same day of the set, paired by draft, in win-rate
points. All drafts of a set share its ratings, so errors come from the spread between sets.
"""

import argparse
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-24-early-ratings"))
import early_report as er  # noqa: E402  (puts 2026-12-17-measurement on the path)

sys.path.insert(0, HERE)
import window_ratings as windows  # noqa: E402

days_of, cells = windows.days_of, windows.cells

# Each option's cell on each day. "no week 1" is 17Lands' ALL_EXCEPT_FIRST_WEEK, which on
# these days is the same as the last two, three and four weeks.
OPTIONS = {
    "1 week": {21: "w7", 28: "w7", 35: "w7"},
    "2 weeks": {21: "w14", 28: "w14", 35: "w14"},
    "3 weeks": {28: "w21", 35: "w21"},
    "4 weeks": {35: "w28"},
    "no week 1": {21: "w14", 28: "w21", 35: "w28"},
}
PRESETS = ("1 week", "2 weeks", "no week 1")  # 17Lands serves these; the others need stored snapshots
POWER, POWER_BASE, AGAIN = "d28-gihwr-only", "d28-all", "d28-w14"
RULE_JUDGES, GUARD_JUDGES = er.RULE_JUDGES, er.GUARD_JUDGES
GAIN, MARGIN = 0.05, 0.05
PICKS_SETS, PICKS_FALL = 12, 0.20  # of 15 sets; and by how much the error falls


def option_pairs(option, code):
    return [(f"d{d}-{c}", f"d{d}-all") for d, c in OPTIONS[option].items() if d in days_of(code)]


def load_set(results, prep, code, app_cls, judges):
    """{label: {draft id: {"sim", "win", "facts"}}}, seconds, notes. A cell's decks are
    graded on the games after its day."""
    out, seconds, notes, late, graders = {}, {}, {}, {}, {}
    for path in sorted(glob.glob(os.path.join(results, "**", f"{code}-*", "*.json"), recursive=True)):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        label = data["label"]
        name = POWER_BASE if label == POWER else label.removeprefix("check-")
        day = name[1:3]
        if name not in graders:
            if day not in late:
                late[day] = app_cls(os.path.join(prep, code, f"late{day}.json.gz"))
            g = graders[name] = er.grade.Grader(prep, app_cls)
            g.apps = {(code, "a"): app_cls(os.path.join(prep, code, f"{name}.json.gz")), (code, "b"): late[day]}
        grader = graders[name]
        seconds[label] = seconds.get(label, 0) + data["seconds"]
        rows = [(d["id"], bool(d["sim"]), grader.facts(code, d) if d["sim"] else None) for d in data["drafts"]]
        facts = [g[0] for _, _, g in rows if g]
        wins = {j.name: iter(j.win(facts)) for j in judges} if facts else {}
        lab = out.setdefault(label, {})
        for i, sim, g in rows:
            if i in lab:
                raise SystemExit(f"{code} {label}: draft {i} twice")
            rec = {"sim": sim, "win": None}
            if g:
                rec["win"] = {"deck score": round(g[1], 9), **{k: round(float(next(v)), 9) for k, v in wins.items()}}
                rec["facts"] = {k: float(g[0][k]) for k in er.FACTS}
            lab[i] = rec
        if grader.counts.get(code):
            notes[name] = grader.counts[code]
    return out, seconds, notes


def check(sets, expected, drafts):
    fails = [f"{c}: no results" for c in expected if c not in sets]
    for code, lab in sorted(sets.items()):
        base = lab.get("d21-all", {})
        if len(base) != drafts:
            fails.append(f"{code}: {len(base)} drafts, not {drafts}")
        want = set(cells(code)) | {POWER, f"check-{AGAIN}"}
        if set(lab) != want:
            fails.append(f"{code}: cells {sorted(set(lab) ^ want)} missing or not expected")
        for cell in sorted(set(cells(code)) | {POWER}):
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


def reading(sets, pairs_of, get):
    """er.reading, where the (cell, base) pairs depend on the set. Sets with none are left out."""
    per = {}
    for code, lab in sorted(sets.items()):
        if pairs := pairs_of(code):
            per[code] = er.reading({code: lab}, pairs, get)["mean"]
    return spread(per)


def spread(per):
    n, xs = len(per), list(per.values())
    if not n:  # only in a smoke run without a long set
        return {**dict.fromkeys(("mean", "se", "low", "high"), float("nan")), "sets": per}
    mean = sum(xs) / n
    se = (sum((x - mean) ** 2 for x in xs) / (n - 1) / n) ** 0.5 if n > 1 else float("inf")
    half = er.T95.get(n - 1, 1.96) * se
    return {"mean": mean, "se": se, "low": mean - half, "high": mean + half, "sets": per}


def on_day(option, day):
    return lambda code: [p for p in option_pairs(option, code) if p[0].startswith(f"d{day}-")]


def verdict(e):
    rules = {
        "1. gain": all(e["all"][j]["mean"] >= GAIN and e["all"][j]["low"] > 0 for j in RULE_JUDGES),
        "2. C+ and D": all(e["all"][j]["low"] > -MARGIN for j in GUARD_JUDGES),
        "3. no day worse": not any(e["days"][d][j]["high"] < 0 for d in e["days"] for j in RULE_JUDGES),
    }
    return rules, all(rules.values())


def choose(passes, c):
    for group, how in ((PRESETS, "as 17Lands' preset"), (OPTIONS, "from stored daily snapshots")):
        ok = [o for o in group if passes[o]]
        if ok:
            return f"port {max(ok, key=lambda o: c[o])}, {how}"
    return "no change: the app keeps reading every day so far"


def predictions(predict):
    """{option: {what: {set: change}}} of the prediction errors, window minus all, as a
    share of all's for average picks and in points^2 for win rates."""
    out = {}
    for option in OPTIONS:
        row = out[option] = {"picks": {}, "rates": {}, "rates at twice the games": {}}
        for code, p in predict.items():
            pairs = option_pairs(option, code)
            if not pairs:
                continue
            avg = lambda f: sum(f(p[a], p[b]) for a, b in pairs) / len(pairs)
            row["picks"][code] = avg(lambda a, b: a["pick_rms"] / b["pick_rms"] - 1)
            row["rates"][code] = avg(lambda a, b: a["error2"] - b["error2"])
            row["rates at twice the games"][code] = avg(
                lambda a, b: a["error2"] - a["own_noise"] / 2 - b["error2"] + b["own_noise"] / 2)
    return out


def picks_pass(per):
    n = len(per)
    better = sum(x < 0 for x in per.values())
    return better >= PICKS_SETS / 15 * n and sum(per.values()) / n <= -PICKS_FALL


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--results", "--prep", "--src", "--json"):
        ap.add_argument(name, required=True)
    ap.add_argument("--judges", nargs="+", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--drafts", type=int, required=True)
    ap.add_argument("--smoke", action="store_true", help="Say that no number is a result")
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    from features import App

    judges = [er.grade.Judge(p) for p in args.judges]
    names = ["deck score"] + [j.name for j in judges]
    sets, seconds, notes, predict = {}, 0, {}, {}
    for code in args.sets:
        lab, s, n = load_set(args.results, args.prep, code, App, judges)
        if lab:
            sets[code] = lab
        seconds += sum(s.values())
        if n:
            notes[code] = n
        with open(os.path.join(args.prep, code, "predict.json")) as f:
            predict[code] = json.load(f)
    fails = check(sets, args.sets, args.drafts)
    rep = {"failures": fails, "notes": notes, "predict": predict}

    def save():
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)

    print("# Only the last weeks of data?\n")
    if args.smoke:
        print("**Smoke run: no number here is a result.**\n")
    print(f"Process hours: {seconds / 3600:.1f}. Decks left out or noted: {notes or 'none'}.\n\n## R0, checks\n")
    if fails:
        print(f"**FAILED** ({len(fails)}):\n\n" + "\n".join(f"- {x}" for x in fails[:60]))
        save()
        raise SystemExit(1)
    print("Passed.\n")

    power = {j: reading(sets, lambda code: [(POWER, POWER_BASE)], er.win(j)) for j in names}
    has_power = all(power[j]["high"] < 0 and power[j]["mean"] <= -3 * power[j]["se"] for j in RULE_JUDGES)
    rep["power"] = {"readings": power, "has power": has_power}
    print("## Power (win rate alone, known worse)\n")
    print("; ".join(f"{j} {er.cell(power[j])}" for j in names) + f": {'has power' if has_power else '**no power**'}.\n")

    print("## Decks: the window minus every day so far\n\nWin-rate points (SE between sets).\n")
    print("| option | day | sets | " + " | ".join(names) + " |\n|" + "---|" * (len(names) + 3))
    rep["options"], passes = {}, {}
    for o, by_day in OPTIONS.items():
        days = [d for d in by_day if any(d in days_of(c) for c in sets)]
        e = {"all": {j: reading(sets, lambda code: option_pairs(o, code), er.win(j)) for j in names},
             "days": {d: {j: reading(sets, on_day(o, d), er.win(j)) for j in names} for d in days}}
        e["rules"], passes[o] = verdict(e)
        rep["options"][o] = e
        for title, row in (("**all**", e["all"]), *((d, e["days"][d]) for d in days)):
            print(f"| {o} | {title} | {len(row['C']['sets'])} | " + " | ".join(er.cell(row[j]) for j in names) + " |")
    print("\n## Rules\n")
    rules = list(rep["options"]["2 weeks"]["rules"])
    print("| option | " + " | ".join(rules) + " | passes |\n|" + "---|" * (len(rules) + 2))
    for o in OPTIONS:
        r = rep["options"][o]["rules"]
        print(f"| {o} | " + " | ".join("yes" if r[k] else "no" for k in rules) + f" | {'**yes**' if passes[o] else 'no'} |")
    rep["verdict"] = ("smoke" if args.smoke else "void: no power" if not has_power
                      else choose(passes, {o: rep["options"][o]["all"]["C"]["mean"] for o in OPTIONS}))
    print(f"\n**Verdict:** {rep['verdict']}\n")

    print("## Average picks: error against the picks after the day, window against every day so far\n")
    print("| option | sets better | error changes by | passes |\n|---|---|---|---|")
    rep["predictions"] = predictions(predict)
    rep["picks pass"] = {}
    for o, row in rep["predictions"].items():
        per = row["picks"]
        if not per:
            continue
        ok = rep["picks pass"][o] = picks_pass(per)
        print(f"| {o} | {sum(x < 0 for x in per.values())} of {len(per)} | {100 * sum(per.values()) / len(per):+.0f}% | {'**yes**' if ok else 'no'} |")
    print("\n## Win rates: squared error against later games, window minus every day so far (descriptive)\n")
    print("Points², SE between sets; below zero, the window predicts better.\n\n| option | the dump's games | twice the games |\n|---|---|---|")
    for o, row in rep["predictions"].items():
        print(f"| {o} | " + " | ".join(er.cell(spread(row[k])) for k in ("rates", "rates at twice the games")) + " |")

    print("\n## By set (deck score; C)\n\n| set | " + " | ".join(OPTIONS) + " |\n|" + "---|" * (len(OPTIONS) + 1))
    for code in sorted(sets):
        print(f"| {code} | " + " | ".join("; ".join(f"{rep['options'][o]['all'][j]['sets'][code]:+.3f}" for j in RULE_JUDGES)
                                          if option_pairs(o, code) else "-" for o in OPTIONS) + " |")
    print("\n## Cards rated\n\n| set | cell | rated |\n|---|---|---|")
    for code, p in predict.items():
        print("\n".join(f"| {code} | {k} | {v['rated'][0]} of {v['rated'][1]} |" for k, v in p.items()))
    save()


if __name__ == "__main__":
    main()

"""The app's ratings from every day so far or only the last weeks, and later games' ratings (PROTOCOL.md).

    python window_ratings.py --games games.csv.gz --dump draft.csv.gz --drafts drafts.json.gz \
        --template ratings_a.json.gz --set DMU --out prep/DMU

Writes d{21,28,35}-{all,w7,w14,w21,w28}.json.gz, late{21,28,35}.json.gz with the games after
that day, and predict.json: how close each window's rates and average picks come to the
later ones. Day 1 is the first day with 1,000 games. A window rates a card, overall or in a
pair, from 500 copies in hand in its own days, as 17Lands does. The drafts in --drafts are
left out of everything. All win rates and average picks of --template are replaced.
"""

import argparse
import copy
import csv
import gzip
import importlib.util
import json
import os
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))


# By path: both of these files are called ratings.py.
def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, "..", *path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


early = load("early_2026_12_24", "2026-12-24-early-ratings", "ratings.py")
kit = load("kit_ratings", "..", "Tools", "Experiments", "ratings.py")
holdout, ALL, read_games = early.holdout, early.ALL, early.read_games

END = 10**6
WEEKS = ((1, 7), (8, 14), (15, 21), (22, 28), (29, 35), (36, END))
WINDOWS = {21: (7, 14), 28: (7, 14, 21), 35: (7, 14, 21, 28)}
# Sets with 10,000 games or more after day 35.
LONG = ("BLB", "DFT", "DMU", "LTR", "OTJ", "SNC", "TDM", "TLA")


def days_of(code):
    return (21, 28, 35) if code in LONG else (21, 28)


def cells(code):
    """{cell: (first day, last day)}"""
    out = {}
    for s in days_of(code):
        out[f"d{s}-all"] = (1, s)
        for w in WINDOWS[s]:
            out[f"d{s}-w{w}"] = (s - w + 1, s)
    return out


def week_counts(job):
    path, held, start, week = job
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        _, folds = read_games(early.lines_of(f, start, *week), set(), copies=True,
                              fold_of=lambda key: 0 if key.rsplit(":", 1)[0] in held else 1)
    return week, folds[1]


def week_picks(path, held, start):
    """{week: {card: [picks, sum of pick numbers from 1]}} of the draft dump."""
    out = {w: {} for w in WEEKS}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        header = f.readline().split(",")[:12]
        when, who, number, pick = (header.index(k) for k in ("draft_time", "draft_id", "pick_number", "pick"))
        for line in f:
            a = line.split(",", 12)
            n = early.day(a[when], start)
            if n < 1 or a[who] in held:
                continue
            if '"' in line:
                a = next(csv.reader([line]))
            s = out[next(w for w in WEEKS if n <= w[1])].setdefault(a[pick], [0, 0])
            s[0] += 1
            s[1] += int(a[number]) + 1
    return out


def within(weeks, first, last):
    return [weeks[w] for w in WEEKS if first <= w[0] and w[1] <= last]


def add_counts(parts):
    out = {}
    for p in parts:
        out = holdout.merged(out, p)
    return out


def add_picks(parts):
    """{card: (average pick, picks)}"""
    out = {}
    for p in parts:
        for name, (n, total) in p.items():
            s = out.setdefault(name, [0, 0])
            s[0] += n
            s[1] += total
    return {name: (total / n, n) for name, (n, total) in out.items()}


def dataset(template, counts, rated_by, picks):
    """The template with win rates from counts and average picks from picks."""
    data = holdout.rebuilt(template, counts, rated_by)
    for card in data["card_ratings"].values():
        s = card.get("deck_colors", {}).get(ALL)
        if s is not None:
            s["ata"] = round(picks.get(early.front(card), (0.0, 0))[0], 2)
            s.pop("gihwr_estimate", None)  # the app makes its own from ata
    return data


def predicts(counts, picks, later, later_picks, among):
    """How far a window's numbers are from the later ones, for the cards in among.

    Win rates: squared error in points^2, after taking out the mean difference (only cards
    against each other matter) and the later rates' own noise; and how much of it is the
    window's own noise. Average picks: root mean square error."""
    names = [n for n in among if counts[ALL].get(n, [0])[0] and later[ALL].get(n, [0])[0] >= 300]
    n1, n2 = [counts[ALL][n][0] for n in names], [later[ALL][n][0] for n in names]
    p1, p2 = [counts[ALL][n][1] / k for n, k in zip(names, n1)], [later[ALL][n][1] / k for n, k in zip(names, n2)]
    mean = lambda xs: sum(x * k for x, k in zip(xs, n2)) / sum(n2)
    noise = lambda ps, ns: [p * (1 - p) / k for p, k in zip(ps, ns)]
    shift = mean([a - b for a, b in zip(p1, p2)])
    both = [n for n in among if min(picks.get(n, (0, 0))[1], later_picks.get(n, (0, 0))[1]) >= 50]
    miss = [(picks[n][0] - later_picks[n][0]) ** 2 for n in both]
    return {"cards": len(names), "error2": 1e4 * (mean([(a - b - shift) ** 2 for a, b in zip(p1, p2)]) - mean(noise(p2, n2))),
            "own_noise": 1e4 * mean(noise(p1, n1)), "pick_cards": len(both), "pick_rms": (sum(miss) / len(miss)) ** 0.5 if miss else float("nan")}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--games", "--dump", "--drafts", "--template", "--set", "--out"):
        ap.add_argument(name, required=True)
    args = ap.parse_args(argv)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        held = {d["id"] for d in json.load(f)}
    with gzip.open(args.template, "rt", encoding="utf-8") as f:
        template = json.load(f)
    start, _ = early.first_day(args.games)
    os.makedirs(args.out, exist_ok=True)
    with Pool(4) as pool:
        picks = pool.apply_async(week_picks, (args.dump, held, start))
        counts = dict(pool.imap_unordered(week_counts, [(args.games, held, start, w) for w in WEEKS]))
        picks = picks.get()
    # Some dumps lose accented letters. Names as the dataset has them, front faces only.
    for c in counts.values():
        kit.dataset_names(c, template)
    fronts = kit.DumpNames((n, n) for n in {early.front(c) for c in template["card_ratings"].values()})
    picks = {w: {fronts.get(n, n): v for n, v in p.items()} for w, p in picks.items()}
    whole, report = add_counts(counts.values()), {}
    print(f"{args.set}: day 1 is {start}")
    for s in days_of(args.set):
        later, later_picks = add_counts(within(counts, s + 1, END)), add_picks(within(picks, s + 1, END))
        early.write(os.path.join(args.out, f"late{s}.json.gz"), dataset(template, later, whole, later_picks))
        shortest = add_counts(within(counts, s - 6, s))
        among = sorted(n for n, c in shortest[ALL].items() if c[0] >= holdout.MIN_SAMPLES)
        for name, (first, last) in cells(args.set).items():
            if last != s:
                continue
            c, p = add_counts(within(counts, first, last)), add_picks(within(picks, first, last))
            data = dataset(template, c, c, p)
            early.write(os.path.join(args.out, f"{name}.json.gz"), data)
            report[name] = {**predicts(c, p, later, later_picks, among), "rated": early.rated(data)}
            print(name, report[name])
    with open(os.path.join(args.out, "predict.json"), "w") as f:
        json.dump(report, f, indent=1)


if __name__ == "__main__":
    main()

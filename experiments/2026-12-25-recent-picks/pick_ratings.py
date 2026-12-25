"""Whole-set win rates with average picks from every day so far, or the last one or two weeks (PROTOCOL.md).

    python pick_ratings.py --games games.csv.gz --dump draft.csv.gz --drafts drafts.json.gz \
        --template ratings_a.json.gz --set DMU --out prep/DMU

Writes d{21,28,35}-{all,p7,p14}.json.gz, late{21,28,35}.json.gz with the games after that
day, days.json (each draft's day of the set) and predict.json (how far the average picks
are from the later ones).
"""

import argparse
import copy
import gzip
import json
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-25-recent-window"))
import window_ratings as w  # noqa: E402

early, holdout, ALL, END = w.early, w.holdout, w.ALL, w.END
SHOWN = 200  # 17Lands shows an average pick from this many picks on
BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}
OPTIONS = {"p7": 7, "p14": 14}


def cells(code):
    return [f"d{s}-{o}" for s in w.days_of(code) for o in ("all", *OPTIONS)]


def shown(picks):
    return {n: v for n, v in picks.items() if v[1] >= SHOWN and n not in BASICS}


def with_picks(data, picks):
    """data with other average picks; the win rates stay."""
    data = copy.deepcopy(data)
    for card in data["card_ratings"].values():
        s = card.get("deck_colors", {}).get(ALL)
        if s is not None:
            s["ata"] = round(picks.get(early.front(card), (0.0, 0))[0], 2)
    return data


def draft_days(path, held, start):
    out = {}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        header = f.readline().split(",")[:12]
        when, who = header.index("draft_time"), header.index("draft_id")
        for line in f:
            a = line.split(",", 12)
            if a[who] in held and a[who] not in out:
                out[a[who]] = early.day(a[when], start)
    return out


def miss(picks, later, names):
    """Root mean square distance in picks, and the number of cards."""
    d = [(picks[n][0] - later[n][0]) ** 2 for n in names if n in picks and n in later]
    return {"cards": len(d), "rms": (sum(d) / len(d)) ** 0.5 if d else None}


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
        picks = pool.apply_async(w.week_picks, (args.dump, held, start))
        days = pool.apply_async(draft_days, (args.dump, held, start))
        counts = dict(pool.imap_unordered(w.week_counts, [(args.games, held, start, k) for k in w.WEEKS]))
        picks, days = picks.get(), days.get()
    for c in counts.values():
        w.kit.dataset_names(c, template)
    fronts = w.kit.DumpNames((n, n) for n in {early.front(c) for c in template["card_ratings"].values()})
    picks = {k: {fronts.get(n, n): v for n, v in p.items()} for k, p in picks.items()}
    whole, report = w.add_counts(counts.values()), {}
    print(f"{args.set}: day 1 is {start}; {len(days)} of {len(held)} drafts dated")
    for s in w.days_of(args.set):
        now = w.add_counts(w.within(counts, 1, s))
        later_picks = shown(w.add_picks(w.within(picks, s + 1, END)))
        early.write(os.path.join(args.out, f"late{s}.json.gz"),
                    w.dataset(template, w.add_counts(w.within(counts, s + 1, END)), whole, later_picks))
        every = shown(w.add_picks(w.within(picks, 1, s)))
        base = w.dataset(template, now, now, every)
        rated = {early.front(c) for c in base["card_ratings"].values() if c.get("deck_colors", {}).get(ALL, {}).get("gihwr")}
        for option, days_back in (("all", s), *OPTIONS.items()):
            window = shown(w.add_picks(w.within(picks, s - days_back + 1, s)))
            use = {**every, **window}
            early.write(os.path.join(args.out, f"d{s}-{option}.json.gz"), with_picks(base, use))
            report[f"d{s}-{option}"] = {
                "all cards": miss(use, later_picks, every), "unrated": miss(use, later_picks, set(every) - rated),
                "kept from the whole set": len(set(every) - set(window))}
            print(f"d{s}-{option}", report[f"d{s}-{option}"])
    for name, value in (("predict", report), ("days", days)):
        with open(os.path.join(args.out, f"{name}.json"), "w") as f:
            json.dump(value, f, indent=1)


if __name__ == "__main__":
    main()

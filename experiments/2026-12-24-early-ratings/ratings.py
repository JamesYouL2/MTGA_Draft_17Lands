"""The app's ratings as they stood early in a set, two ways to correct them, and
later games' ratings for the judges (PROTOCOL.md).

    python ratings.py --games games.csv.gz --dump draft.csv.gz --drafts drafts.json.gz \
        --template ratings_a.json.gz --out prep/FDN

Writes d{1,2,3,7,14}-{base,shrink,fill,both}.json.gz and late.json.gz. Day 1 is
the first day with 1,000 games in the dump. As 17Lands does, a snapshot rates a
card, overall or in a pair, from 500 copies in hand so far. The drafts in
--drafts, which the advisor drafts, are left out of everything. --template is
the app's dataset with any win rates; all of them are replaced.
"""

import argparse
import copy
import csv
import gzip
import json
import os
import statistics
import sys
from collections import Counter
from datetime import date
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "AdvisorReplay"))
import holdout  # noqa: E402  (puts Tools/DeckScoreFit on the path)
from games import ALL, read_games  # noqa: E402

DAYS = (1, 2, 3, 7, 14)
LATE = "late"
BUCKETS = {1: (1, 1), 2: (2, 2), 3: (3, 3), 7: (4, 7), 14: (8, 14), LATE: (15, 10**6)}
START_GAMES = 1000
HEADS = ("base", "shrink", "fill", "both")
# Set on DSK, FIN, HOB and SOS (sizing/), which the test leaves out.
SHRINK = 1000.0            # a pair rate from n copies counts n / (n + SHRINK)
ATA_SLOPE, ATA_MEAN = 0.25, 4.5  # an unrated card: SLOPE x (MEAN - average pick) SDs


def date_column(header):
    # DMU, NEO and SNC have no game time: a game counts on its draft's day.
    return header.index("game_time" if "game_time" in header else "draft_time")


def day(text, start):
    return (date.fromisoformat(text[:10]) - start).days + 1


def first_day(path):
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        i = date_column(f.readline().split(",")[:12])
        n = Counter(line.split(",", i + 1)[i][:10] for line in f)
    return date.fromisoformat(min(d for d, k in n.items() if k >= START_GAMES)), n


def lines_of(f, start, first, last):
    """The dump's header, then its games on days first to last."""
    header = f.readline()
    i = date_column(header.split(",")[:12])
    yield header
    for line in f:
        if first <= day(line.split(",", i + 1)[i], start) <= last:
            yield line


def bucket(job):
    path, held, start, name = job
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        _, folds = read_games(lines_of(f, start, *BUCKETS[name]), set(), copies=True,
                              fold_of=lambda key: 0 if key.rsplit(":", 1)[0] in held else 1)
    return name, folds[1]


def average_picks(path, held, start):
    """{day: {card: average pick}} up to each of DAYS, from the draft dump."""
    sums = {d: {} for d in DAYS}
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        header = f.readline().split(",")[:12]
        when, who, number, pick = (header.index(k) for k in ("draft_time", "draft_id", "pick_number", "pick"))
        for line in f:
            a = line.split(",", 12)
            n = day(a[when], start)
            if n > DAYS[-1] or a[who] in held:
                continue
            if '"' in line:
                a = next(csv.reader([line]))
            s = sums[next(d for d in DAYS if n <= d)].setdefault(a[pick], [0, 0])
            s[0] += 1
            s[1] += int(a[number]) + 1
    out, so_far = {}, {}
    for d in DAYS:
        for name, (k, total) in sums[d].items():
            s = so_far.setdefault(name, [0, 0])
            s[0] += k
            s[1] += total
        out[d] = {name: t / k for name, (k, t) in so_far.items()}
    return out


def front(card):
    return card.get("name", "").split(" // ")[0]


def shrink(data):
    """Pair (and other color group) rates moved toward the card's overall rate."""
    data = copy.deepcopy(data)
    for card in data["card_ratings"].values():
        groups = card.get("deck_colors", {})
        overall = groups.get(ALL, {}).get("gihwr", 0.0)
        for colors, s in groups.items():
            if colors != ALL and overall and s.get("gihwr"):
                n = s["samples"]
                s["gihwr"] = round(overall + n / (n + SHRINK) * (s["gihwr"] - overall), 2)
    return data


def fill(data, picks):
    """Cards with no overall rate given one from how early drafters take them."""
    data = copy.deepcopy(data)
    rates = {front(c): c["deck_colors"][ALL]["gihwr"] for c in data["card_ratings"].values()
             if c.get("deck_colors", {}).get(ALL, {}).get("gihwr")}
    mean, sd = statistics.fmean(rates.values()), statistics.pstdev(rates.values())
    for card in data["card_ratings"].values():
        s = card.get("deck_colors", {}).get(ALL)
        if s is None or s.get("gihwr") or "Basic" in card.get("types", []) or front(card) not in picks:
            continue
        s["gihwr"] = round(mean + sd * ATA_SLOPE * (ATA_MEAN - picks[front(card)]), 2)
    return data


def versions(data, picks):
    filled = fill(data, picks)
    return {"base": data, "shrink": shrink(data), "fill": filled, "both": shrink(filled)}


def rated(data):
    names = {front(c): bool(c["deck_colors"][ALL].get("gihwr")) for c in data["card_ratings"].values()
             if c.get("deck_colors", {}).get(ALL, {}).get("samples")}
    return sum(names.values()), len(names)


def write(path, data):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(data, f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--games", "--dump", "--drafts", "--template", "--out"):
        ap.add_argument(name, required=True)
    args = ap.parse_args(argv)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        held = {d["id"] for d in json.load(f)}
    with gzip.open(args.template, "rt", encoding="utf-8") as f:
        template = json.load(f)
    start, by_day = first_day(args.games)
    os.makedirs(args.out, exist_ok=True)
    with Pool(4) as pool:
        picks = pool.apply_async(average_picks, (args.dump, held, start))
        counts = dict(pool.imap_unordered(bucket, [(args.games, held, start, b) for b in BUCKETS]))
        picks = picks.get()
    so_far = {}
    print(f"Day 1 is {start}. Games to each day: ", end="")
    print({d: sum(n for t, n in by_day.items() if day(t, start) <= d) for d in DAYS})
    for d in DAYS:
        so_far = holdout.merged(so_far, counts[d])
        data = holdout.rebuilt(template, so_far, so_far)
        for head, version in versions(data, picks[d]).items():
            write(os.path.join(args.out, f"d{d}-{head}.json.gz"), version)
            print(f"d{d}-{head}: %d of %d cards rated" % rated(version))
    whole = holdout.merged(so_far, counts[LATE])
    late = holdout.rebuilt(template, counts[LATE], whole)
    write(os.path.join(args.out, "late.json.gz"), late)
    print("late: %d of %d cards rated" % rated(late))


if __name__ == "__main__":
    main()

"""Drafts whose deck was played with 16 and with 17 lands, one land for one spell
(PROTOCOL.md). Standard library only.

    python swaps.py --games games.csv.gz --dataset dataset.json.gz --out swaps.json.gz
    python swaps.py --games games.csv.gz --dataset dataset.json.gz --sizes   # counts, no results

A swap is two builds of one draft, one played right after the other, both of 40 cards,
where the later deck has one land fewer or one more and exactly one spell more or
fewer. Basics may be rebalanced in the same step. Spell swaps, one spell for another
with the lands the same, are the comparison that shows what changing a deck does.

Each kept swap: {"set", "draft", "kind": "cut" | "add" | "spell", "lands": lands before,
"cmc", "record": [won, lost] by then, "before": [won, on_play, ...games], "after": [...], "skill", "games", "colors"}.
"""

import argparse
import csv
import gzip
import json
from collections import Counter, defaultdict

BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}


def lands_and_costs(dataset):
    """({land names}, {name: cmc}) by the dump's front-face names, as the app types cards."""
    opener = gzip.open if dataset.endswith(".gz") else open
    with opener(dataset, "rt", encoding="utf-8") as f:
        cards = json.load(f)["card_ratings"].values()
    lands, cmc = set(BASICS), {}
    for c in cards:
        for name in {c["name"], c["name"].split(" // ")[0]}:
            cmc[name] = float(c.get("cmc") or 0)
            if "Land" in (c.get("types") or []):
                lands.add(name)
    return lands, cmc


def number(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return None


def read(path):
    """({draft: {build: deck}}, {draft: [game, ...] in the order played}) for drafts
    with two builds or more. A game is (build, won, on_play, skill, games played, colors)."""
    with gzip.open(path, "rt", encoding="utf-8", newline="") as f:
        header = next(csv.reader([next(f)]))
        at = {c: i for i, c in enumerate(header)}
        cards = [(i, c.split("_", 1)[1]) for i, c in enumerate(header) if c.startswith("deck_")]
        need = ("draft_id", "build_index", "match_number", "game_number", "won", "on_play", "draft_time",
                "user_game_win_rate_bucket", "user_n_games_bucket", "main_colors")
        first = {}
        games = defaultdict(list)
        # The columns after the cards hold the player's buckets; those before hold no quotes.
        for line in f:
            head = line.split(",", at["won"] + 1)
            tail = line.rstrip("\r\n").rsplit(",", len(header) - 1 - cards[-1][0])
            draft, build = head[at["draft_id"]], int(head[at["build_index"]])
            back = {c: tail[at[c] - len(header)] for c in need[7:9] if at.get(c, -1) > cards[-1][0]}
            games[draft].append((int(head[at["match_number"]]), int(head[at["game_number"]]), build,
                                 head[at["won"]] == "True", head[at["on_play"]] == "True",
                                 number(back.get(need[7])), number(back.get(need[8])), head[at["main_colors"]]))
            if (draft, build) not in first:
                first[(draft, build)] = line
    builds = defaultdict(dict)
    for (draft, build), line in first.items():
        builds[draft][build] = line
    out = {}
    for draft, by in builds.items():
        if len(by) < 2:
            continue
        out[draft] = {}
        for build, line in by.items():
            fields = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
            deck = {}
            for i, name in cards:
                if fields[i] not in ("", "0", "0.0"):
                    deck[name] = deck.get(name, 0) + int(float(fields[i]))
            out[draft][build] = deck
    return out, {d: [g[2:] for g in sorted(games[d])] for d in out}


def step(before, after, lands):
    """"cut", "add" or "spell" for one card changed as the protocol says, else None."""
    if sum(before.values()) != 40 or sum(after.values()) != 40:
        return None
    gone, came = Counter(before) - Counter(after), Counter(after) - Counter(before)
    out = sum(k for n, k in gone.items() if n not in lands)
    new = sum(k for n, k in came.items() if n not in lands)
    special = [n for n in (gone + came) if n in lands and n not in BASICS]
    moved = count(after, lands) - count(before, lands)
    if (out, new, moved) == (0, 1, -1) and len(special) <= 1:
        return "cut"
    if (out, new, moved) == (1, 0, 1) and len(special) <= 1:
        return "add"
    if (out, new, moved) == (1, 1, 0) and not special:
        return "spell"
    return None


def count(deck, lands):
    return sum(k for n, k in deck.items() if n in lands)


def swaps(builds, games, lands, cmc, code):
    out = []
    for draft, by in builds.items():
        runs = []  # stretches of games in a row with one build
        for build, won, play, skill, played, colors in games[draft]:
            if not runs or runs[-1][0] != build:
                runs.append((build, []))
            runs[-1][1].append([int(won), int(play)])
        for i, ((a, x), (b, y)) in enumerate(zip(runs, runs[1:])):
            kind = step(by[a], by[b], lands)
            if kind is None:
                continue
            spells = [(cmc.get(n, 0.0), k) for n, k in by[a].items() if n not in lands]
            out.append({"set": code, "draft": draft, "kind": kind, "lands": count(by[a], lands),
                        "cmc": round(sum(c * k for c, k in spells) / max(1, sum(k for _, k in spells)), 3),
                        "before": x, "after": y, "step": i,
                        "record": [sum(g[0] for _, r in runs[:i + 1] for g in r),
                                   sum(1 - g[0] for _, r in runs[:i + 1] for g in r)], "skill": games[draft][0][3],
                        "games": games[draft][0][4], "colors": games[draft][0][5]})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--games", required=True)
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--set", default="")
    ap.add_argument("--out")
    ap.add_argument("--sizes", action="store_true", help="Print how many swaps there are, never how they did")
    args = ap.parse_args(argv)
    lands, cmc = lands_and_costs(args.dataset)
    builds, games = read(args.games)
    found = swaps(builds, games, lands, cmc, args.set)
    kinds = Counter((s["kind"], s["lands"]) for s in found)
    info = lambda s: len(s["before"]) * len(s["after"]) / (len(s["before"]) + len(s["after"]))  # noqa: E731
    print(f"{args.set}: {len(builds)} drafts with two builds or more, {len(found)} swaps")
    for (kind, n), k in sorted(kinds.items(), key=lambda x: -x[1])[:8]:
        print(f"  {kind} from {n} lands: {k} swaps, information {sum(info(s) for s in found if (s['kind'], s['lands']) == (kind, n)):.0f} games")
    if args.out:
        with gzip.open(args.out, "wt", encoding="utf-8") as f:
            json.dump({"set": args.set, "drafts": len(builds), "swaps": found}, f)


if __name__ == "__main__":
    main()

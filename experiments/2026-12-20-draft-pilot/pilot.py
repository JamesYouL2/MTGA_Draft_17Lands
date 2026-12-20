"""Paired whole-draft screen. Run from the 4.36 experiment checkout."""
import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from contextlib import contextmanager
import gzip
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
MEASURE = HERE.parent / "2026-12-17-measurement"
sys.path[:0] = [str(MEASURE), str(HERE.parents[1])]
import sim_full
import replay
import simulate
from src.advisor import deck_builder as builder, deck_value, deck_scorer
from src.advisor.engine import DraftAdvisor

SETS = "BLB DFT DMU DSK EOE FDN FIN FRA HOB LTR MSH NEO OTJ SNC SOS TDM TLA".split()
POLICIES = ("base", "ramp", "future")


def colors(pool):
    counts = Counter(c for card in pool if "Land" not in card["types"] for c in card["colors"])
    return tuple(counts[c] for c in "WUBRG")


def sequence(draft):
    forced = simulate.forced_picks(draft)
    if forced is None:
        return None
    rows = simulate.card_names(draft)
    return {k: row[0] for k, row in rows.items()} | forced


def continuations(app, donors):
    """Index suffixes by the next decision's position and pre-pick spell colors."""
    table = {}
    for d in donors:
        picks = sequence(d)
        if not picks:
            continue
        slots = sorted(picks)
        cards = app.cards([picks[k] for k in slots])
        if len(cards) != len(slots):
            continue
        for i, k in enumerate(slots):
            table.setdefault(k, []).append((colors(cards[:i]), cards[i + 1:]))
        if len(table[1, 1]) == 64:
            return table
    raise ValueError("Fewer than 64 complete donor drafts")


def nearest(options, pool):
    target = colors(pool)
    ranked = sorted(options, key=lambda pair: sum(abs(a - b) for a, b in zip(target, pair[0])))
    if len(ranked) < 2:
        raise ValueError("Fewer than two continuations at this slot")
    return [tail for _, tail in ranked[:2]]


class Policy(DraftAdvisor):
    def _deck_values(self, pack_cards):
        # Avoid the UI memo. Each pick is only requested once in replay.
        if self.tails is None:
            return deck_value.marginal_values(pack_cards, self.pool, self.metrics)
        futures = nearest(self.tails, self.pool)
        return {
            name: sum(deck_value.pool_value(self.pool + [card] + tail, self.metrics)
                      for tail in futures) / len(futures)
            for name, card in {c["name"]: c for c in pack_cards}.items()
        }


def shallow_stack(cards):
    # Only count is changed on the quick builder's stacked cards.
    out = {}
    for card in cards:
        name = card["name"]
        if name in out:
            out[name]["count"] += 1
        else:
            out[name] = dict(card, count=1)
    return list(out.values())


@contextmanager
def quick_builds():
    """Local shortcuts for pick scoring only. Restore all functions before Suggest Deck."""
    # Basics have no spell or fixing terms. Retain all selected nonbasics.
    ratings, off, fix = {}, {}, {}
    rating = builder.get_card_rating
    requirements = builder.off_color_requirements
    fixing = builder.count_fixing

    def cached_rating(card, colors, metrics, tier_data=None):
        key = card["name"], tuple(colors)
        if key not in ratings:
            ratings[key] = rating(card, colors, metrics, tier_data)
        return ratings[key]

    def cached_off(card, colors):
        key = card["name"], tuple(colors)
        if key not in off:
            off[key] = requirements(card, colors)
        return off[key]

    def cached_fix(pool):
        key = tuple(c["name"] for c in pool)
        if key not in fix:
            fix[key] = fixing(pool)
        return fix[key]

    with (
        patch.object(builder, "stack_cards", shallow_stack),
        patch.object(builder, "calculate_dynamic_mana_base", lambda *a, **kw: []),
        patch.object(builder, "get_card_rating", cached_rating),
        patch.object(deck_scorer, "get_card_rating", cached_rating),
        patch.object(builder, "off_color_requirements", cached_off),
        patch.object(builder, "is_castable", lambda card, cols, strict: not cached_off(card, cols)),
        patch.object(builder, "count_fixing", cached_fix),
    ):
        yield


def play(app, draft, policy, tails):
    def advise(pack, pool, r, p):
        advisor = Policy(app.metrics, pool)
        advisor.DECK_VALUE_WEIGHT = r / 2 if policy == "ramp" else 1.0
        advisor.tails = tails[r, p] if policy == "future" else None
        with quick_builds():
            recs = advisor.evaluate_pack(pack, p, current_pack=r)
        scores = {}
        for rec in recs:
            scores.setdefault(rec.card_name, rec.contextual_score)
        return scores

    with patch.object(app, "advise", advise):
        return sim_full.run(app, draft, Counter())


def run_set(args, code):
    root = args.prep / f"prep-{code}" / code
    app = replay.App(str(root / "ratings_a.json.gz"))
    with gzip.open(root / "drafts.json.gz", "rt") as f:
        drafts = json.load(f)
    base = json.loads((args.results / f"sim-base-{code}" / f"{code}-base-0.json").read_text())["drafts"]
    if len(set(d["id"] for d in drafts)) != len(drafts):
        raise ValueError(f"Repeated draft in {code}")
    tails = continuations(app, drafts[500:])
    rows = []
    seconds = Counter()
    for i, draft in enumerate(drafts[:args.limit]):
        if draft["id"] != base[i]["id"]:
            raise ValueError(f"Wrong base at {code} {i}")
        if base[i]["sim"] is None:
            continue
        row = {"id": draft["id"], "base": base[i]["sim"]}
        for policy in POLICIES:
            if policy == "base" and rows:
                continue
            start = time.process_time()
            sim = play(app, draft, policy, tails)
            seconds[policy] += time.process_time() - start
            if policy == "base" and sim != row["base"]:
                raise ValueError(f"4.36 simulation differs at {code} {i}")
            if not sim:
                raise ValueError(f"Missing {policy} at {code} {i}")
            row[policy] = sim
        rows.append(row)
        if len(rows) in (1, 5, 12):
            print(code, len(rows), {k: round(v, 2) for k, v in seconds.items()}, flush=True)
    result = {"set": code, "requested": args.limit, "cpu_seconds": seconds, "rows": rows}
    (args.out / f"{code}.json").write_text(json.dumps(result))
    print(code, "done", len(rows), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("--prep", "--results", "--out"):
        parser.add_argument(flag, type=Path, required=True)
    parser.add_argument("--workers", type=int, default=5)
    parser.add_argument("--limit", type=int, choices=range(1, 126), default=24)
    parser.add_argument("--sets", nargs="+", default=SETS, choices=SETS)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(args.workers) as workers:
        list(workers.map(run_set, [args] * len(args.sets), args.sets))

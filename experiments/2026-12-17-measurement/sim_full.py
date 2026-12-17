"""Simulated drafts with the whole deck saved (NOTES.md, step 1).

    python sim_full.py --src APP_COPY --drafts drafts.json.gz --dataset ratings_a.json.gz \
        --set FDN --label main --first 0 --limit 125 --out out/part0

Runs Tools/AdvisorReplay/simulate.py (4.36) as it is: the advisor drafts the
real packs, Suggest Deck builds the deck. Its result already keeps every deck
card, basics included, and the pool's size. This adds, under "full":

- label, rating, colors and identity_colors of the Suggest Deck entry taken
  (the label names the strategy, e.g. Consistent, Safe Core, splash);
- every Suggest Deck entry's label and rating, best first;
- the drafted pool ([name, count]), so other deck builders can be tried on the
  same pools later without drafting again.

Writes LABEL.json in replay.py's format, simulation only.
"""

import argparse
import gzip
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "AdvisorReplay"))
import replay  # noqa: E402
import simulate  # noqa: E402

LAST = {}


def first_deck(app, pool):
    """simulate.first_deck, keeping the entry it takes and the pool."""
    LAST["pool"] = sorted(Counter(c["name"] for c in pool).items())
    decks = app.suggest(pool)
    if decks:
        label, entry = next(iter(decks.items()))
        LAST["entry"] = {
            "label": label,
            "rating": round(float(entry["rating"]), 4),
            "colors": list(entry.get("colors") or []),
            "identity_colors": list(entry.get("identity_colors") or []),
            "candidates": [[lbl, round(float(e["rating"]), 4)] for lbl, e in decks.items()],
        }
        return "suggest deck", entry["deck_cards"]
    LAST["entry"] = None
    return "quick build (no suggested deck)", app.quick_build(pool)[1]


simulate.first_deck = first_deck


def run(app, draft, counts):
    LAST.clear()
    sim = simulate.simulate_draft(app, draft, counts)
    if sim is not None:
        sim["full"] = {"entry": LAST.get("entry"), "pool": [list(p) for p in LAST.get("pool", [])]}
    return sim


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--src", required=True)
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--dataset", required=True, help="The advisor's ratings (half A)")
    ap.add_argument("--set", default="")
    ap.add_argument("--label", required=True)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    app = replay.App(args.dataset)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        drafts = json.load(f)[args.first:]
    if args.limit:
        drafts = drafts[: args.limit]
    counts, results = Counter(), []
    start = time.time()
    for d in drafts:
        results.append({k: d[k] for k in ("id", "skill", "games", "wins", "losses")}
                       | {"picks": [], "deck_score": None, "pool_gihwr": None, "sim": run(app, d, counts)})
    seconds = time.time() - start
    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, f"{args.label}.json"), "w", encoding="utf-8") as f:
        json.dump({"set": args.set, "label": args.label, "seconds": round(seconds),
                   "simulation": dict(counts), "unmatched": dict(app.unmatched.most_common(10)),
                   "drafts": results}, f)
    print(f"{args.set} {args.label}: {len(drafts)} drafts, {seconds:.0f}s, {dict(counts)}")


if __name__ == "__main__":
    main()

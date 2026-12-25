"""The advisor scores the drafters' own picks, without drafting itself: the first half
of the composition run's sim_replay.py, with the same fields (EXTENSION.md).

    python guard_replay.py --src COPY --drafts drafts.json.gz --dataset ratings_a.json.gz \
        --set FDN --label roles --first 0 --limit 125 --out out/FDN-roles-0.json
"""

import argparse
import gzip
import json
import os
import sys
import time
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-22-composition-confirm"))
import sim_replay  # noqa: E402
import replay  # noqa: E402


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--src", "--drafts", "--dataset", "--set", "--label", "--out"):
        ap.add_argument(name, required=True)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--limit", type=int, required=True)
    args = ap.parse_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    app = replay.App(args.dataset)
    watch = sim_replay.Watch(app)
    with gzip.open(args.drafts, "rt", encoding="utf-8") as f:
        drafts = json.load(f)[args.first:args.first + args.limit]
    skipped, start, out = Counter(), time.time(), []
    for d in drafts:
        watch.start("replay")
        r = replay.replay_draft(app, d, skipped)
        for p in r["picks"]:
            p.append(watch.tops[(p[0], p[1])])
        out.append(r)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        json.dump({"set": args.set, "label": args.label, "seconds": round(time.time() - start), "drafts": out}, f)
    print(f"{args.set} {args.label} {args.first}+{len(drafts)}: {time.time() - start:.0f}s, {dict(skipped)}")


if __name__ == "__main__":
    main()

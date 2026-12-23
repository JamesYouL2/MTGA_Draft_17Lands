"""Leave out the drafts an earlier run used, so this one confirms on fresh ones.

    python fresh.py --sampled sampled.json.gz --earlier drafts.json.gz --earlier-run 500 \
        --keep 3000 --least 1000 --out drafts.json.gz

The earlier run used the first --earlier-run drafts of its own sample file.
"""

import argparse
import gzip
import json


def fresh(sampled, earlier, earlier_run, keep, least):
    used = {d["id"] for d in earlier[:earlier_run]}
    if len(used) != earlier_run:
        raise SystemExit(f"the earlier sample has {len(used)} drafts, not {earlier_run}")
    left = [d for d in sampled if d["id"] not in used][:keep]
    if len({d["id"] for d in left}) != len(left) or len(left) < least:
        raise SystemExit(f"{len(left)} fresh drafts, some twice or fewer than {least}")
    return left


def read(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for name in ("--sampled", "--earlier", "--out"):
        ap.add_argument(name, required=True)
    for name in ("--earlier-run", "--keep", "--least"):
        ap.add_argument(name, type=int, required=True)
    a = ap.parse_args()
    sampled = read(a.sampled)
    left = fresh(sampled, read(a.earlier), a.earlier_run, a.keep, a.least)
    with gzip.open(a.out, "wt", encoding="utf-8") as f:
        json.dump(left, f)
    print(f"{len(sampled)} sampled, {len(left)} fresh kept")


if __name__ == "__main__":
    main()

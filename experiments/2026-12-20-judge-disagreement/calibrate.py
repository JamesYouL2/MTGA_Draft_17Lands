"""Is the reading's standard error right? Readings with results dealt at random.

    python calibrate.py --facts facts/ --results results/ --size size.json --deals 100 --json calibration.json

Deals whole decks' results to other decks of the set, many times. The readings
should average zero and spread as widely as their standard error says.
"""

import argparse
import json
from concurrent.futures import ProcessPoolExecutor
from types import SimpleNamespace

import numpy as np

from outcome import EXPECTED, load, reading


def one(job):
    s, seed, facts, results, change = job
    d = load(SimpleNamespace(facts=facts, results=results, shuffle=seed), s)
    return reading(d, change)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for k in ("--facts", "--results", "--size", "--json"):
        ap.add_argument(k, required=True)
    ap.add_argument("--deals", type=int, default=100)
    ap.add_argument("--workers", type=int, default=5)
    args = ap.parse_args(argv)
    with open(args.size, encoding="utf-8") as f:
        size = json.load(f)
    out, ok = {}, True
    print("| set | deals | mean z | spread of z | largest | over 1.96 | fits |\n|---|---|---|---|---|---|---|")
    with ProcessPoolExecutor(args.workers) as pool:
        for s in EXPECTED:
            change = list(size[s]["all"]["change"].values())
            jobs = [(s, 1000 + i, args.facts, args.results, change) for i in range(args.deals)]
            got = list(pool.map(one, jobs))
            z = np.array([m / se for m, se in got])
            # Both limits are about three standard errors of these statistics.
            fits = abs(z.mean()) < 3 / len(z) ** 0.5 and abs(z.std(ddof=1) - 1) < 3 / (2 * len(z)) ** 0.5
            ok &= bool(fits)
            out[s] = {"z": z.tolist(), "fits": bool(fits)}
            print(f"| {s} | {len(z)} | {z.mean():+.2f} | {z.std(ddof=1):.2f} | {np.abs(z).max():.2f} | {(np.abs(z) > 1.96).mean():.0%} | {'yes' if fits else '**no**'} |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

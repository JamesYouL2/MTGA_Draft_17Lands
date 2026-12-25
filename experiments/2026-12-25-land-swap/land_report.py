"""16 against 17 lands from drafters who swapped one for a spell (PROTOCOL.md).

    python land_report.py swaps/*.json.gz --sets BLB ... --json report.json > report.md

Exit 1 if a check fails; then no reading is shown.
"""

import argparse
import gzip
import json
import math
import sys
from collections import defaultdict

import numpy as np

T = 2.10    # Student's t, 95%, 19 sets
BAR = 0.30  # points of game win rate
DEALS = 40


def play_gap(rows):
    """What going first is worth in this set, from every game here."""
    g = [x for s in rows for x in s["before"] + s["after"]]
    a = np.array(g, dtype=float)
    first, second = a[a[:, 1] == 1, 0], a[a[:, 1] == 0, 0]
    return float(first.mean() - second.mean()) if len(first) and len(second) else 0.0


def clustered(d, w, drafts):
    """Weighted mean and its SE, with a draft's swaps kept together."""
    m = float((w * d).sum() / w.sum())
    by = defaultdict(float)
    for i, r in zip(drafts, w * (d - m)):
        by[i] += r
    return m, math.sqrt(sum(x * x for x in by.values())) / float(w.sum())


def within(rows, lands=17):
    """Reading 1, one set: the change in win rate from the games before a swap to
    those after, as 16 less 17, averaged over the two directions with equal weight."""
    gap, parts = play_gap(rows), []
    for kind, start, sign in (("cut", lands, 1), ("add", lands - 1, -1)):
        got = [s for s in rows if s["kind"] == kind and s["lands"] == start]
        if len(got) < 2:
            return None
        mean = lambda g: np.mean([w - gap * p for w, p in g])  # noqa: E731
        d = np.array([sign * (mean(s["after"]) - mean(s["before"])) for s in got])
        w = np.array([len(s["before"]) * len(s["after"]) / (len(s["before"]) + len(s["after"])) for s in got])
        parts.append(clustered(d, w, [s["draft"] for s in got]))
    return 100 * (parts[0][0] + parts[1][0]) / 2, 50 * math.hypot(parts[0][1], parts[1][1])


def dummies(values):
    names = sorted(set(values), key=str)
    return [np.array([v == n for v in values], dtype=float) for n in names[1:]]


def after(rows, lands=17):
    """Reading 2, one set: games after a swap only. Those who cut the 17th land against
    those who swapped a spell at 17, less those who added it against those who swapped a
    spell at 16, halved. The record by then, the player and play or draw are controlled."""
    got = [s for s in rows if (s["kind"], s["lands"]) in
           (("cut", lands), ("spell", lands), ("add", lands - 1), ("spell", lands - 1))]
    if min(sum(s["kind"] == k for s in got) for k in ("cut", "add")) < 2:
        return None
    y, base, ids = [], defaultdict(list), []
    for s in got:
        for won, play in s["after"]:
            y.append(won)
            ids.append(s["draft"])
            for name, v in (("play", play), ("cut", s["kind"] == "cut"), ("add", s["kind"] == "add"),
                            ("start", s["lands"] == lands), ("record", tuple(min(x, 7) for x in s["record"])),
                            ("last", s["before"][-1][0]), ("skill", s["skill"]), ("games", s["games"])):
                base[name].append(v)
    y = np.array(y, dtype=float)
    flat = [np.array(base[n], dtype=float) for n in ("cut", "add", "play", "start", "last")]
    X = np.column_stack([*flat, np.ones(len(y)), *dummies(base["record"]), *dummies(base["skill"]), *dummies(base["games"])])
    inv = np.linalg.pinv(X.T @ X)
    b = inv @ (X.T @ y)
    e = X * (y - X @ b)[:, None]
    _, code = np.unique(ids, return_inverse=True)
    sums = np.zeros((code.max() + 1, X.shape[1]))
    np.add.at(sums, code, e)
    v = inv @ (sums.T @ sums) @ inv
    c = np.zeros(X.shape[1])
    c[0], c[1] = 0.5, -0.5
    return 100 * float(c @ b), 100 * math.sqrt(float(c @ v @ c))


def pooled(cells):
    """(mean, SE) over sets, weighted by precision. The SE grows if sets disagree."""
    m, s = np.array([c[0] for c in cells]), np.array([c[1] for c in cells])
    w = 1 / s ** 2
    mean = float((w * m).sum() / w.sum())
    own = 1 / math.sqrt(w.sum())
    spread = math.sqrt(float((w * (m - mean) ** 2).sum()) / (len(m) - 1)) if len(m) > 1 else 1.0
    return mean, own * max(1.0, spread)


READINGS = {"within a draft": within, "games after the swap": after}


def read(sets, fn, keep=lambda s: True, lands=17):
    by = {c: fn([s for s in rows if keep(s)], lands) for c, rows in sets.items()}
    by = {c: r for c, r in by.items() if r and r[1] > 0}
    return (pooled(list(by.values())) if len(by) > 1 else None), by


def dealt(sets, rng):
    """The same swaps with every game's result dealt at the set's own rate, with no
    effect of anything: both readings should be zero, spread as their SEs say."""
    out = {}
    for c, rows in sets.items():
        p = np.mean([g[0] for s in rows for g in s["before"] + s["after"]])
        deal = lambda gs: [[int(rng.random() < p), g[1]] for g in gs]  # noqa: E731
        out[c] = [{**s, "before": deal(s["before"]), "after": deal(s["after"])} for s in rows]
    return out


def verdict(r):
    if all(m >= BAR and m - T * s > 0 for m, s in r.values()):
        return "16 is better"
    if all(m <= -BAR and m + T * s < 0 for m, s in r.values()):
        return "17 is better"
    if all(m + T * s < BAR for m, s in r.values()):
        return "17 stays: 16 isn't worth 0.30"
    return "not settled: 17 stays"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("files", nargs="+")
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    sets = {}
    for path in args.files:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d["swaps"]
    checks = [("every set is there", set(sets) == set(args.sets), f"{len(sets)} of {len(args.sets)}")]
    twice = sum(len(r) - len({(s["draft"], s["step"]) for s in r}) for r in sets.values())
    checks.append(("no swap is there twice", twice == 0, str(twice)))
    rng = np.random.default_rng(0)
    for name, fn in READINGS.items():
        z = [m / s for d in (dealt(sets, rng) for _ in range(DEALS)) for m, s in read(d, fn)[1].values()]
        ok = abs(np.mean(z)) < 3 / math.sqrt(len(z)) and abs(np.std(z) - 1) < 0.10
        checks.append((f"random results read zero, with the right SE ({name})", bool(ok), f"mean z {np.mean(z):+.2f}, spread {np.std(z):.2f}"))
    print("# 16 against 17 lands, from drafters who swapped\n\n| check | passed | |\n|---|---|---|")
    for n, ok, d in checks:
        print(f"| {n} | {'yes' if ok else '**NO**'} | {d} |")
    if not all(ok for _, ok, _ in checks):
        print("\n**A check failed: no reading.**")
        return 1
    n = lambda k, l: sum(s["kind"] == k and s["lands"] == l for r in sets.values() for s in r)  # noqa: E731, E741
    print(f"\n{n('cut', 17):,} drafters cut the 17th land for a spell, {n('add', 16):,} did the reverse. "
          f"Spell for spell: {n('spell', 17):,} at 17, {n('spell', 16):,} at 16.\n")
    cell = lambda r: "too few" if r is None else f"{r[0]:+.2f} ({r[1]:.2f}) [{r[0] - T * r[1]:+.2f}, {r[0] + T * r[1]:+.2f}]"  # noqa: E731
    main_, by_set = {}, {}
    for name, fn in READINGS.items():
        main_[name], by_set[name] = read(sets, fn)
    v = verdict(main_)
    print("16 lands less 17, points of game win rate (SE) [95%]\n\n| | " + " | ".join(READINGS) + " |\n|---|---|---|")
    print("| **decides** | " + " | ".join(cell(r) for r in main_.values()) + " |")
    groups = {"mean spell cost under 2.8": lambda s: s["cmc"] < 2.8, "2.8 to 3.1": lambda s: 2.8 <= s["cmc"] < 3.1,
              "3.1 and over": lambda s: s["cmc"] >= 3.1, "100 games played or more": lambda s: (s["games"] or 0) >= 100,
              "under 100": lambda s: (s["games"] or 0) < 100}
    extra = {g: {name: read(sets, fn, keep)[0] for name, fn in READINGS.items()} for g, keep in groups.items()}
    extra["17 lands less 18"] = {name: read(sets, fn, lands=18)[0] for name, fn in READINGS.items()}
    for g, r in extra.items():
        print(f"| {g} | " + " | ".join(cell(x) for x in r.values()) + " |")
    print(f"\n**Verdict: {v}**\n\n| set | " + " | ".join(READINGS) + " |\n|---|---|---|")
    for c in sorted(sets):
        print(f"| {c} | " + " | ".join(f"{b[c][0]:+.1f} ({b[c][1]:.1f})" if c in b else "too few" for b in by_set.values()) + " |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"verdict": v, "readings": main_, "groups": extra, "sets": by_set, "checks": [list(map(str, c)) for c in checks]}, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())

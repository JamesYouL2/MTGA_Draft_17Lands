"""Grade complete triples with the same frozen judges as the off-color experiment."""
import argparse
from collections import Counter
import json
from pathlib import Path

import numpy as np

from pilot import MEASURE, POLICIES, SETS
import grade
from features import App
from p3_report import combine

JUDGES = ("C", "C+", "D")
FACTS = ("q_mean", "n_colors", "lands", "off2_pips", "duals")


def stats(diffs):
    mean, se = combine(diffs)
    return {"mean": mean, "se": se, "low": mean - 1.96 * se, "high": mean + 1.96 * se}


def read_set(code, path, prep, judges):
    data = json.loads(path.read_text())
    rows = data["rows"]
    if data["set"] != code or data["requested"] != 24 or len({r["id"] for r in rows}) != len(rows):
        raise ValueError(f"Invalid input for {code}")
    grader = grade.Grader(str(prep), App)
    results = {k: [] for k in POLICIES}
    for row in rows:
        triple = {k: grader.facts(code, {"sim": row[k]}) for k in POLICIES}
        if None in triple.values():
            continue
        for k in POLICIES:
            sim = row[k]
            if sum(grade.named(sim["cards"]).values()) != 40:
                raise ValueError(f"Incomplete deck for {code} {k}")
            facts, score = triple[k]
            changed = grade.named(sim["cards"]) != grade.named(row["base"]["cards"])
            results[k].append((facts, score, changed))
    if len(results["base"]) < 2:
        raise ValueError(f"Insufficient graded triples for {code}")
    values = {}
    for k, items in results.items():
        facts, scores, changes = zip(*items)
        values[k] = {j.name: j.win(facts) for j in judges}
        values[k]["deck score"] = np.array(scores)
        values[k]["deck changed"] = np.array(changes, dtype=float)
        for name in FACTS:
            values[k][name] = np.array([f[name] for f in facts])
    info = {"simulated": len(rows), "graded": len(results["base"]), "notes": grader.counts}
    return values, data["cpu_seconds"], info


def report(raw, prep):
    judges = [grade.Judge(MEASURE / "frozen" / f"{name}.json") for name in JUDGES]
    sets, counts, seconds = {}, {}, Counter()
    for code in SETS:
        sets[code], elapsed, counts[code] = read_set(code, raw / f"{code}.json", prep, judges)
        seconds.update(elapsed)
    n = sum(d["simulated"] for d in counts.values())
    rep = {"requested": 24 * len(SETS), "simulated": n, "graded": sum(d["graded"] for d in counts.values()),
           "sets": counts, "cpu_seconds_per_draft": {k: s / (len(SETS) if k == "base" else n)
                                                      for k, s in seconds.items()}}
    for k in POLICIES[1:]:
        rep[k] = {}
        for metric in (*JUDGES, "deck score", "deck changed", *FACTS):
            diffs = {code: v[k][metric] - v["base"][metric] for code, v in sets.items()}
            rep[k][metric] = stats(diffs)
            if metric in (*JUDGES, "deck score"):
                for code, values in diffs.items():
                    counts[code].setdefault(k, {})[metric] = float(values.mean())
    return rep


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ("--prep", "--raw", "--out"):
        parser.add_argument(flag, type=Path, required=True)
    args = parser.parse_args()
    results = report(args.raw, args.prep)
    args.out.write_text(json.dumps(results, indent=2, allow_nan=False) + "\n")
    print(json.dumps({k: v for k, v in results.items() if k != "sets"}, indent=2))

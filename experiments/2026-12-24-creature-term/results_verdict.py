"""The verdict: do game results back a creature term in the deck score? (PROTOCOL.md)

    python results_verdict.py fit/ --sim out/report.json --sets BLB ... --json out/verdict.json

Exit 1 if a check (R0) fails: then no reading is shown.
"""

import argparse
import glob
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-23-headroom-results"))
from results_report import LEAST, VIEWS, deals  # noqa: E402

HEADS, BAD = ("roles", "creatures"), "gihwr-only"  # in the order they'd be ported
BAR = 0.10
T = 2.14  # Student's t, 95%, for 15 sets


def over(res, key, view, head):
    """(mean, SE) over sets of equal weight. The SE is the larger of the sets' own
    errors and how far the sets lie apart, so it holds for a set not seen here."""
    cells = [r[key][view][head] for r in res.values()]
    n = len(cells)
    m = sum(x for x, _ in cells) / n
    own = math.sqrt(sum(s * s for _, s in cells)) / n
    apart = math.sqrt(sum((x - m) ** 2 for x, _ in cells) / (n - 1) / n) if n > 1 else 0.0
    return m, max(own, apart)


def judge(readings, bare):
    """One head's verdict from {view: (mean, SE)}, with and without player controls."""
    if all(m >= BAR and m - T * s > 0 for m, s in readings.values()):
        lean = min(readings[v][0] - abs(bare[v][0] - readings[v][0]) for v in readings)
        return "supported" if lean > 0 else "supported, weakly"
    if all(m + T * s < BAR for m, s in readings.values()):
        return "not worth it"
    return "not settled"


def decide(verdicts, guards):
    for h in HEADS:
        if verdicts[h] == "supported" and guards[h]:
            return f"port {h}"
    if all(v == "not worth it" for v in verdicts.values()):
        return "no port, and no more work on a creature term"
    return "no port"


def checks(every, res, sets, sim):
    missing = [s for s in sets if s not in every]
    out = [("every set is there", not missing, ", ".join(missing) or "ok"),
           ("the simulated drafts passed their checks and have power",
            not sim["failures"] and all(sim.get("power", {"-": False}).values()), "")]
    if missing or not res or not out[1][1]:
        return out
    for h in HEADS:
        says = sum(r["says"][h]["C"] for r in every.values()) / len(every)
        was = sim["heads"][h]["readings"]["C"][0]
        out.append((f"C reads the decks as in the simulated drafts' report ({h}, within 0.10)", abs(says - was) < 0.10, f"{says:+.3f}, {was:+.3f}"))
    for v in VIEWS:
        m, sd, n = deals(res, v)
        ok = abs(m) < 3 / math.sqrt(n) and abs(sd - 1) < 3 / math.sqrt(2 * n)
        out.append((f"random results read zero, with the right SE ({v})", ok, f"mean z {m:+.2f}, spread {sd:.2f}, {n} deals"))
        b = over(res, "readings", v, BAD)
        out.append((f"gihwr-only reads worse by 3 SEs ({v})", b[0] < -3 * b[1], f"{b[0]:+.3f} ({b[1]:.3f})"))
    return out


def report(every, sets, sim):
    res = {s: r for s, r in sorted(every.items()) if r["decks"] >= LEAST}
    r0 = checks(every, res, sets, sim)
    lines = ["# Do game results back a creature term in the deck score?", ""]
    if any(r["smoke"] for r in every.values()):
        lines += ["**SMOKE RUN: results dealt at random. Nothing here is a finding.**", ""]
    lines += ["| check | passed | |", "|---|---|---|"] + [f"| {n} | {'yes' if ok else '**NO**'} | {d} |" for n, ok, d in r0]
    if not all(ok for _, ok, _ in r0):
        return lines + ["", "**R0 failed: no reading.**"], {"r0": False}
    cell = lambda r: f"{r[0]:+.3f} ({r[1]:.3f})"  # noqa: E731
    lines += ["", f"{len(res)} sets with {LEAST:,} fresh decks or more: {sum(r['decks'] for r in res.values()):,} decks, "
              f"{sum(r['games'] for r in res.values()):,} games. Points of game win rate (SE, sets as a sample), head less base.", "",
              "| head | C says | D says | results on the facts | without player controls | results on the judges | without player controls | verdict | guards |",
              "|---|---|---|---|---|---|---|---|---|"]
    out = {"r0": True, "sets": list(res), "readings": {}, "verdicts": {}, "guards": {}}
    for h in HEADS + (BAD,):
        says = [sum(r["says"][h][j] for r in res.values()) / len(res) for j in "CD"]
        full, bare = ({v: over(res, k, v, h) for v in VIEWS} for k in ("readings", "without players"))
        out["readings"][h] = {"says": says, "full": full, "bare": bare}
        end = ["known worse", "-"]
        if h != BAD:
            out["verdicts"][h], out["guards"][h] = judge(full, bare), bool(sim["heads"][h]["passes"])
            end = [out["verdicts"][h], "pass" if out["guards"][h] else "**fail**"]
        lines.append(f"| {h} | {says[0]:+.3f} | {says[1]:+.3f} | " + " | ".join(cell(x[v]) for v in VIEWS for x in (full, bare))
                     + f" | {end[0]} | {end[1]} |")
    out["verdict"] = decide(out["verdicts"], out["guards"])
    lines += ["", f"**Verdict: {out['verdict']}**", "", "| set | fresh decks | " + " | ".join(f"{h}, {v}" for h in HEADS for v in VIEWS) + " |",
              "|---|---|" + "---|" * (len(HEADS) * len(VIEWS))]
    for s, r in sorted(every.items()):
        got = [cell(r["readings"][v][h]) for h in HEADS for v in VIEWS] if s in res else ["left out"] * (len(HEADS) * len(VIEWS))
        lines.append(f"| {s} | {r['decks']:,} | " + " | ".join(got) + " |")
    return lines, out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("folder")
    ap.add_argument("--sim", required=True)
    ap.add_argument("--sets", nargs="+", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    every = {}
    for path in glob.glob(os.path.join(args.folder, "**", "*.json"), recursive=True):
        with open(path, encoding="utf-8") as f:
            r = json.load(f)
        every[r["set"]] = r
    with open(args.sim, encoding="utf-8") as f:
        sim = json.load(f)
    lines, out = report(every, args.sets, sim)
    print("\n".join(lines))
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0 if out["r0"] else 1


if __name__ == "__main__":
    sys.exit(main())

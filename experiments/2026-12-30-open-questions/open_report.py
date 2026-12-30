"""The verdicts (PROTOCOL.md).

    python open_report.py read/ --sets BLB ... TMT --drafts 500 --json out/report.json

Exit 1 if a check fails: then no reading is shown.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-29-pair-value"))
import pair_report  # noqa: E402

base, BY, Z = pair_report.base, pair_report.BY, pair_report.Z
HARM, Z_TWO = 0.10, 2.24  # 2.24: 95% over two arms
REMOVALS = ("no-recency", "no-pair-base", "no-standout", "simple")
KINDS, STRENGTHS = ("kinds-half", "kinds-full"), ("strength-extra", "strength-learned")


def above(readings, bar=0.0, z=Z):
    return all(m - z * se > bar for m, se in readings)


def removal(readings):
    if above(readings, -HARM):
        return "CAN GO"
    return "KEEP" if any(m + Z * se < 0 for m, se in readings) else "NOT SETTLED (keep)"


def earns(readings):
    """Does a part of the app add something with the rest in place?"""
    if above(readings):
        return "EARNS ITS PLACE"
    return "HURTS" if any(m + Z * se < 0 for m, se in readings) else "NOT SETTLED (keep)"


def best(readings):
    """Of two arms, the one to offer: above zero on every reading, and with the higher lowest one. Or None."""
    good = [a for a, r in readings.items() if above(r, z=Z_TWO)]
    return max(good, key=lambda a: min(m for m, _ in readings[a])) if good else None


def together(sets, grader):
    """What fit adds with the lands less what it adds without them, and its SE from the sets' spread."""
    return base.pooled([[r["readings"][grader]["shipped - no-fit"][0] - r["readings"][grader]["no-lands - neither"][0], 0.0] for r in sets.values()])


def report(res, sets, drafts):
    lines, out = pair_report.TABLES(res, sets, drafts)
    lines[0] = "# Recency and open questions 2 to 6"
    if not out["r0"]:
        return lines, out
    of = out["sets"]
    read = lambda pair, kinds=(("readings", "luck"), ("readings", "names")): [base.over(of, k, g, pair) for k, g in kinds]  # noqa: E731
    players = (("readings", "names"), ("without players", "names"))
    got = {a: removal(read(f"{a} - shipped")) for a in REMOVALS}
    got["fit, with the lands"] = earns(read("shipped - no-fit"))
    got["strong lands, with fit"] = earns(read("shipped - no-lands"))
    got["color and rarity"] = best({a: read(f"{a} - shipped") for a in KINDS}) or "NO"
    got["the pair's own strength"] = best({a: read(f"{a} - shipped", players) for a in STRENGTHS}) or "NO"
    out["verdict"], out["together"] = got, {g: together(of, g) for g in ("luck", "names", "facts")}
    at = lines.index("", 3)
    lines[at:at] = [""] + [f"**{k}: {v}**" for k, v in got.items()] + [
        "", "What fit adds with the strong lands, less what it adds without them: "
        + ", ".join(f"{g} {base.cell(x)}" for g, x in out["together"].items())]
    lines += ["", "Luck in parts, and nonbasic lands a deck:", "", "| arms | spells and fit | lands | nonbasic lands |", "|---|---|---|---|"]
    for p in out["pooled"]:
        parts = [r["luck parts"][p] for r in of.values() if r["luck parts"]]
        if parts:
            lines.append(f"| {p} | " + " | ".join(base.cell(base.pooled([x[k] for x in parts])) for k in ("spells", "lands"))
                         + f" | {sum(x['nonbasics'] for x in parts) / len(parts):+.2f} |")
    arms = list(of[sets[0]]["pair strength"])
    lines += ["", "How strong the decks' color pairs are, in points of GIH WR: "
              + ", ".join(f"{a} {sum(r['pair strength'][a] for r in of.values()) / len(of):+.2f}" for a in arms)]
    return lines, out


base.report = report

if __name__ == "__main__":
    sys.exit(base.main())

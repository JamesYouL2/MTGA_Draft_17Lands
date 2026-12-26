"""The judges' value of each land: its own measured value where there is one, pulled toward
what its kind and IWD say (PROTOCOL.md).

    python lands.py --values land_value.json --prep DIR --out lands.json
"""

import argparse
import gzip
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-26-land-value"))
import hands  # noqa: E402
import value as v  # noqa: E402

PRIOR = {"dual": (0.177, 0.114, 0.74), "fetch": (0.132, 0.0, 0.0), "one": (0.279, 0.215, 0.96), "none": (0.222, 0.251, 0.38)}


def prior(kind, iwd):
    mean, slope, usual = PRIOR[kind]
    return mean + (slope * (iwd - usual) if iwd is not None else 0.0)


def left_over(rows):
    """SD between lands around their prior, beyond chance."""
    e = np.array([r["value"] - r["prior"] for r in rows])
    s2 = np.array([r["se"] ** 2 for r in rows])
    w = 1 / (s2 + 0.09)
    return float(np.sqrt(max(0.0, (w * (e ** 2 - s2)).sum() / w.sum())))


def table(sets, iwd):
    """{set: {land: {kind: points a copy}}}, SD left over. iwd(set, land): its IWD on half B or None."""
    rows = [dict(r, prior=prior(r["kind"], iwd(r["set"], r["land"]))) for s in sets for r in s["lands"] if r["group"] == "two colors"]
    sd, out = left_over(rows), {}
    for r in rows:
        own = sd ** 2 / (sd ** 2 + r["se"] ** 2)
        out.setdefault(r["set"], {}).setdefault(r["land"], {})[r["kind"]] = r["prior"] + own * (r["value"] - r["prior"])
    return out, sd


def points(card, colors, known):
    """Points a copy of the land adds to a deck of these colors; known: {land: {kind: points}}."""
    name = card["name"]
    if "Basic" in card.get("types", []) or name.replace("Snow-Covered ", "") in v.BASIC:
        return 0.0
    kind = v.kinds([name], {name: card}, "".join(colors), "")[0]
    stats = card.get("deck_colors", {}).get("All Decks") or {}
    return known.get(name.split(" // ")[0], {}).get(kind, prior(kind, stats.get("iwd") if stats.get("gihwr") else None))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    for n in ("--values", "--prep", "--out"):
        ap.add_argument(n, required=True)
    a = ap.parse_args()
    with open(a.values, encoding="utf-8") as f:
        sets = json.load(f)["sets"]
    stats = {}
    for s in sets:
        with gzip.open(os.path.join(a.prep, s["set"], s["set"], "ratings_b.json.gz"), "rt", encoding="utf-8") as f:
            stats[s["set"]] = {n: c.get("deck_colors", {}).get("All Decks", {}) for n, c in hands.lands_of(json.load(f)).items()}

    def iwd(code, land):
        q = stats[code].get(land, {})
        return q.get("iwd") if q.get("gihwr") else None

    out, sd = table(sets, iwd)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(f"{sum(map(len, out.values()))} lands with their own value; SD around the prior beyond chance {sd:.2f}")


if __name__ == "__main__":
    main()

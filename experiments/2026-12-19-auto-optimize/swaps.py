"""Auto-Optimize variants on real pools (PROTOCOL.md).

    python swaps.py set --sp sp-TDM.json.gz --prep PREP --src APP \
        --judges C.json C+.json D.json --out out/TDM.json.gz
    python swaps.py report --results out --json report.json
"""

import argparse
import glob
import gzip
import json
import os
import random
import sys
import time
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-same-pool"))
import same_pool as sp  # noqa: E402  (adds the judges' folders to the path)

POOLS = 10000  # main pools a set: all of them
SETS = 17  # every set the judges weren't trained on
WIDE = 5  # several candidates: the 5 weakest spells and the 5 best replacements
BASES = ("human", "first", "top")
# current; score check; score check + protections; the same two over several candidates
VARIANTS = ("P0", "P1", "P2", "P3", "P4")
NEW = VARIANTS[1:]
SIMPLE_FIRST = ("P1", "P2", "P4", "P3")
JUDGES = ("deck score", "C", "C+", "D")
FACTS = ("early", "heavy", "removal", "creatures", "off2_pips", "cmc_mean")

# Registered limits
KEEP, APP_LOSS, SIDE = 0.95, 0.05, 1.96
BETTER = 0.02  # points of human-deck gain that buy a more complex variant


def is_land(c):
    return "Land" in c.get("types", [])


def swap(cards, out, into):
    """{name: copies} with one copy of `out` replaced by one of `into`."""
    new = dict(cards)
    new[out] -= 1
    if not new[out]:
        del new[out]
    new[into] = new.get(into, 0) + 1
    return dict(sorted(new.items()))


def the_swap(before, after):
    """(out, into) between two decks one card apart, or None if they are the same."""
    out, into = Counter(before) - Counter(after), Counter(after) - Counter(before)
    if not out and not into:
        return None
    (o, a), = out.items()
    (i, b), = into.items()
    assert a == b == 1
    return o, i


def land_sources(deck):
    src = Counter()
    for c in deck:
        if is_land(c):
            for x in set(c.get("colors", [])):
                src[x] += c["count"]
    return src


def color_need(symbols, src):
    """How many land sources a card is short: 3 wanted for a color it needs once,
    7 for one it needs twice. A hybrid symbol counts as its best-supplied color."""
    need = Counter(max(sorted(s), key=lambda x: src[x]) for s in symbols if s)
    return sum(max(0, (7 if k >= 2 else 3) - src[x]) for x, k in need.items())


def protected(before, after, card_out, card_in, symbols, src):
    """Whether the swap leaves curve, removal and mana demand no worse.

    before/after hold the decks' early, heavy, removal and off2_pips. An early
    play may go only from a deck with more than 7, removal only from one with
    more than 6, and a heavy spell may come only to a deck with fewer than 4."""
    if after["early"] < before["early"] and after["early"] < 7:
        return False
    if after["heavy"] > before["heavy"] and after["heavy"] > 4:
        return False
    if after["removal"] < before["removal"] and after["removal"] < 6:
        return False
    if after["off2_pips"] > before["off2_pips"]:
        return False
    return color_need(symbols(card_in), src) <= color_need(symbols(card_out), src)


def win_rates(arch):
    """The rating optimize_deck ranks by."""
    def wr(c):
        d = c.get("deck_colors", {})
        return float(d.get(arch, {}).get("gihwr") or 0) or float(d.get("All Decks", {}).get("gihwr") or 0)
    return wr


class Swapper:
    def __init__(self, half, builder):
        from judge3 import spell_facts, symbols

        self.h, self.b = half, builder
        self.spell_facts = lambda spells: spell_facts(half.f, spells)
        self.symbols = lambda c: symbols(half.f, c)

    def counts(self, deck):
        spells = [c for c in deck if not is_land(c)]
        rc = self.h.f.rule_counts(deck, [], [])
        return {**{k: rc[k] for k in ("early", "heavy", "removal")},
                "off2_pips": self.spell_facts(spells)["off2_pips"]}

    def rating(self, cards, size):
        deck = self.h.f.deck(cards)
        return sp.Grader(self.h, size).score(deck, *sp.rule_colors(self.b, deck))

    def choose(self, cards, pool, now):
        """{variant: deck} for a 40-card deck, given the current button's deck."""
        size = sum(pool.values())
        deck = self.h.f.deck(cards)
        side = [c for c in sp.sideboard(self.h, pool, deck) if not is_land(c)]
        colors = self.b.colors(deck)
        wr = win_rates(self.b.norm("".join(colors[:2])) if colors else "All Decks")
        castable = [c for c in side if self.b.db.is_castable(c, colors, strict=True)]
        spells = [c for c in deck if not is_land(c)]
        weak = sorted((c for c in spells if wr(c) > 0), key=wr)[:WIDE]
        strong = sorted(castable, key=wr, reverse=True)[:WIDE]
        by_name = {c["name"]: c for c in deck + side}
        src, before, base = land_sources(deck), self.counts(deck), self.rating(cards, size)

        def look(o, i):
            new = swap(cards, o, i)
            return {"deck": new, "gain": self.rating(new, size) - base,
                    "safe": protected(before, self.counts(self.h.f.deck(new)), by_name[o], by_name[i],
                                      self.symbols, src)}

        first = the_swap(cards, now)
        pairs = {(o["name"], i["name"]) for o in weak for i in strong if o["name"] != i["name"]}
        if first:
            pairs.add(first)
        seen = {p: look(*p) for p in sorted(pairs)}
        up = {p: s for p, s in seen.items() if s["gain"] > 0}
        ok = {p: s for p, s in up.items() if s["safe"]}

        def best(found):
            return max(found.values(), key=lambda s: s["gain"])["deck"] if found else cards

        return {"P0": now, "P1": up[first]["deck"] if first in up else cards,
                "P2": ok[first]["deck"] if first in ok else cards, "P3": best(ok), "P4": best(up)}


def current(half, builder, cards, pool):
    deck = half.f.deck(cards)
    new, _ = builder.power_up(deck, sp.sideboard(half, pool, deck))
    return sp.named(new)


def one_set(args):
    sys.path.insert(0, os.path.abspath(args.src))
    from frozen import Judge
    from simulate import win_rate

    judges = [Judge(p) for p in args.judges]
    assert [j.name for j in judges] == list(JUDGES[1:])
    with gzip.open(args.sp, "rt", encoding="utf-8") as f:
        d = json.load(f)
    assert d["charge"] == "pool"
    code = d["set"]
    halves = {h: sp.Half(os.path.join(args.prep, code, f"ratings_{'ab'[h - 1]}.json.gz")) for h in (1, 2)}
    builder = sp.Builder()
    builder.db.simulate_deck = lambda *a, **k: None  # shown only, and slow
    swappers = {h: Swapper(halves[h], builder) for h in halves}

    recs = [r for r in d["records"] if r["kind"] == "main" and not r["in_training"]]
    random.Random(f"{code} swaps").shuffle(recs)
    t0 = time.time()
    rows, todo, check = [], [], Counter()
    for r in recs[: args.pools]:
        own, other, swapper = halves[r["half"]], halves[3 - r["half"]], swappers[r["half"]]
        grader = sp.Grader(other, sum(r["pool"].values()))
        row, done = {"id": r["id"], "base": {}}, {}
        for b in BASES:
            old = r["decks"][r["roles"][b]]
            cards = old["cards"]
            key = json.dumps(cards, sort_keys=True)
            if key not in done:
                now = current(own, builder, cards, r["pool"])
                if b + "+P" in r["roles"]:
                    saved = r["decks"][r["roles"][b + "+P"]]["cards"]
                    check["current button, same deck as 2A" if saved == now else "current button, another deck"] += 1
                    now = saved
                if sum(cards.values()) == sp.DECK_SIZE:
                    decks = swapper.choose(cards, r["pool"], now)
                else:
                    decks = dict.fromkeys(VARIANTS, cards)
                decks = {"base": cards, **decks}
                graded, out = {}, {}
                for v, c in decks.items():
                    k = json.dumps(c, sort_keys=True)
                    if k not in graded:
                        g = grader.facts(c, *sp.rule_colors(builder, other.f.deck(c)))
                        graded[k] = {"swap": the_swap(cards, c), "facts": {x: g[x] for x in FACTS}}
                        todo.append((g, graded[k]))
                    out[v] = graded[k]
                out["base"]["saved"] = old["win"]["rule"]
                out["colors"] = len(old["rule_colors"][0])
                done[key] = out
            row["base"][b] = done[key]
        rows.append(row)
    facts = [f for f, _ in todo]
    wins = {"deck score": [win_rate(f["score"] + 75.0, halves[1].f.scorer) for f in facts],
            **{j.name: j.win(facts) for j in judges}}
    for n, (_, g) in enumerate(todo):
        g["win"] = {k: round(float(w[n]), 5) for k, w in wins.items()}
    off = max(abs(x["base"]["win"][j] - x["base"]["saved"][j])
              for r in rows for x in r["base"].values() for j in JUDGES)
    with gzip.open(args.out, "wt", encoding="utf-8") as f:
        json.dump({"set": code, "rows": rows, "check": check, "regrade_off": off}, f)
    print(f"{code}: {len(rows)} pools in {time.time() - t0:.0f}s, {dict(check)}, regrade off by {off:.5f}")


# ---------------------------------------------------------------- report

def over_sets(per):
    """(mean, SE) of {set: values}, equal weight per set."""
    v = [np.asarray(x, dtype=float) for x in per.values() if len(x) > 1]
    if not v:
        return float("nan"), float("nan")
    return (float(np.mean([x.mean() for x in v])),
            float(sum(x.var(ddof=1) / len(x) for x in v) ** 0.5 / len(v)))


def verdict(keep, app):
    """keep[v][judge]: (mean, SE) of v's human gain less 95% of the current one's.
    app[v][base][judge]: (mean, SE) of v's change to the app's own deck."""
    parts = {}
    for v in NEW:
        parts[v] = {
            "keeps 95% of the human-deck gain on C, C+ and D":
                all(keep[v][j][0] - SIDE * keep[v][j][1] >= 0 for j in ("C", "C+", "D")),
            "costs the app's own deck at most 0.05 on C and C+":
                all(app[v][b][j][0] - SIDE * app[v][b][j][1] >= -APP_LOSS
                    for b in ("first", "top") for j in ("C", "C+")),
        }
    return parts


def choose(parts, gain):
    """The simplest passing variant, unless a more complex one gains 0.02 more on human decks."""
    pick = None
    for v in SIMPLE_FIRST:
        if all(parts[v].values()) and (pick is None or gain[v] >= gain[pick] + BETTER):
            pick = v
    return pick


def report(args):
    sets = {}
    for p in sorted(glob.glob(os.path.join(args.results, "*.json.gz"))):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d
    if not args.smoke:
        assert len(sets) == SETS, sorted(sets)
    P = print
    P("# Auto-Optimize variants\n\n## Checks\n")
    same = sum(d["check"].get("current button, same deck as 2A", 0) for d in sets.values())
    n = same + sum(d["check"].get("current button, another deck", 0) for d in sets.values())
    off = max(d["regrade_off"] for d in sets.values())
    P(f"- Current button gives 2A's deck: {same} of {n} ({same / n:.2%})\n- Largest regrade difference: {off:.5f} points")
    if same / n < 0.995 or off > 0.001:
        raise SystemExit("checks failed; no reading")

    def per(f, keep=lambda x: True):
        return {s: [f(x) for r in d["rows"] for x in [f.pick(r)] if keep(x)] for s, d in sets.items()}

    def diff(base, v, j, less=None, share=1.0, keep=lambda x: True):
        f = lambda x: (x[v]["win"][j] - x["base"]["win"][j]
                       - (share * (x[less]["win"][j] - x["base"]["win"][j]) if less else 0))
        f.pick = lambda r: r["base"][base]
        return over_sets(per(f, keep))

    cell = lambda r: f"{r[0]:+.3f} ({r[1]:.3f})"
    rep = {"read": {}}
    names = {"human": "Human decks", "first": "The app's first suggestion", "top": "The app's top-rated deck (no promotion)"}
    for b in BASES:
        for title, keep in (("", lambda x: True), (", three or more colors", lambda x: x["colors"] >= 3)):
            P(f"\n## {names[b]}{title}: after the button less before, points (SE)\n")
            P("| variant | swaps | " + " | ".join(JUDGES) + " |\n|---|---|" + "---|" * len(JUDGES))
            for v in VARIANTS:
                f = lambda x: x[v]["swap"] is not None
                f.pick = lambda r: r["base"][b]
                got = {j: diff(b, v, j, keep=keep) for j in JUDGES}
                rep["read"][f"{b}{title} {v}"] = got
                P(f"| {v} | {over_sets(per(f, keep))[0]:.1%} | " + " | ".join(cell(got[j]) for j in JUDGES) + " |")
    P("\n## What the swap changes, human decks\n\n| variant | " + " | ".join(FACTS) + " |\n|---|" + "---|" * len(FACTS))
    for b in ("human", "top"):
        for v in VARIANTS:
            out = []
            for k in FACTS:
                f = lambda x: x[v]["facts"][k] - x["base"]["facts"][k]
                f.pick = lambda r: r["base"][b]
                out.append(over_sets(per(f))[0])
            P(f"| {b} {v} | " + " | ".join(f"{x:+.3f}" for x in out) + " |")
    P("\n## By set, C, human / first / top\n\n| set | " + " | ".join(VARIANTS) + " |\n|---|" + "---|" * len(VARIANTS))
    for s, d in sets.items():
        P(f"| {s} | " + " | ".join(" / ".join(
            f"{np.mean([r['base'][b][v]['win']['C'] - r['base'][b]['base']['win']['C'] for r in d['rows']]):+.2f}"
            for b in BASES) for v in VARIANTS) + " |")

    keep = {v: {j: diff("human", v, j, "P0", KEEP) for j in JUDGES} for v in NEW}
    app = {v: {b: {j: rep["read"][f"{b} {v}"][j] for j in JUDGES} for b in ("first", "top")} for v in NEW}
    gain = {v: float(np.mean([rep["read"][f"human {v}"][j][0] for j in ("C", "C+")])) for v in NEW}
    parts = verdict(keep, app)
    P("\n## Rule\n\nHuman gain less 95% of the current button's:\n\n| variant | C | C+ | D |\n|---|---|---|---|")
    for v in NEW:
        P(f"| {v} | " + " | ".join(cell(keep[v][j]) for j in ("C", "C+", "D")) + " |")
    P("\n| part | " + " | ".join(NEW) + " |\n|---|" + "---|" * len(NEW))
    for k in parts["P1"]:
        P(f"| {k} | " + " | ".join("yes" if parts[v][k] else "**no**" for v in NEW) + " |")
    pick = choose(parts, gain)
    P(f"\n**Verdict:** {pick or 'no variant passes; keep the current button'}")
    rep.update(keep=keep, parts=parts, gain=gain, pick=pick)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("set")
    for a in ("--sp", "--prep", "--src", "--out"):
        s.add_argument(a, required=True)
    s.add_argument("--judges", nargs="+", required=True)
    s.add_argument("--pools", type=int, default=POOLS)
    r = sub.add_parser("report")
    r.add_argument("--results", required=True)
    r.add_argument("--json")
    r.add_argument("--smoke", action="store_true", help="Don't require every set")
    args = ap.parse_args(argv)
    (one_set if args.cmd == "set" else report)(args)


if __name__ == "__main__":
    main()

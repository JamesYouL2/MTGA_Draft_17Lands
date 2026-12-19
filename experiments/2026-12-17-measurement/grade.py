"""Grade simulated decks with frozen judges (NOTES.md, step 1).

    python grade.py --judges frozen/C.json frozen/C+.json frozen/D.json --prep PREP --src APP_COPY \
        --compare NAME RESULTS HEAD BASE [...] [--expect reports/readings.json] --json out.json

Two kinds of simulated deck are read:

- **full** (sim_full.py): every card, lands included, and the Suggest Deck
  entry. The judge's deck score is the entry's rating moved to half-B card
  quality, rating + 12 x (quality on B - quality on A), as p3_decomp.py did.
  Every judge reads these, C+ included.
- **spells only** (p3_decomp.py, the deck-value runs): the saved spells and
  judge_rating. Judges that need land facts (C+) are left out.

Head minus base, paired by draft, win-rate points, equal-weight over sets
(SE = sqrt(sum SE^2) / sets). --expect compares each judge's readings with an
earlier report's (regrade.py's JSON) and fails if any differs by more than
--tolerance.
"""

import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "DeckScoreFit"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "AdvisorReplay"))
from judge2 import TERMS, terms  # noqa: E402
from judge2_apply import merged  # noqa: E402
from p3_report import combine, fmt  # noqa: E402

from frozen import Judge  # noqa: E402
from judge3 import LAND_FACTS, SPELL_FACTS, land_facts, spell_facts, split  # noqa: E402

COMP = ("creatures", "removal", "early", "heavy")
DECK_SIZE = 40


def named(cards):
    """{name: copies} from simulate.py's packed cards or p3_decomp's "N name" strings."""
    out = {}
    for entry in cards:
        if isinstance(entry, str):
            n, name = entry.split(" ", 1)
            out[name] = out.get(name, 0) + int(n)
        elif isinstance(entry, dict):
            out[entry["name"]] = out.get(entry["name"], 0) + int(entry.get("count", 1))
        else:
            name, n = entry
            out[name] = out.get(name, 0) + int(n)
    return out


class Grader:
    """Deck facts of simulated decks for one results tree, per set."""

    def __init__(self, prep, app_cls):
        self.prep, self.App = prep, app_cls
        self.apps, self.memo = {}, {}
        self.counts = {}

    def app(self, code, half):
        key = (code, half)
        if key not in self.apps:
            found = glob.glob(os.path.join(self.prep, "**", code, f"ratings_{half}.json.gz"), recursive=True)
            self.apps[key] = self.App(found[0]) if found else None
        return self.apps[key]

    def note(self, code, what):
        c = self.counts.setdefault(code, {})
        c[what] = c.get(what, 0) + 1

    def facts(self, code, record):
        """({column: value}, deck score judge win) for a draft's simulated deck, or None."""
        sim = record.get("sim") or {}
        full = sim.get("full")
        if full is not None:
            return self._full(code, sim, full)
        return self._spells(code, sim.get("parts") or {})

    def _common(self, app, deck, score, spells_only=False):
        # A spells-only deck's saved cards are all read as spells, as regrade.py
        # read them (a land-typed card can sit among them, e.g. a modal land).
        spells, lands = (deck, []) if spells_only else split(deck)
        rc = app.rule_counts(deck, [], [])
        t = terms({k: float(rc[k]) for k in COMP})
        f = {"score": score, **{k: t[k] for k in TERMS}, **spell_facts(app, spells)}
        return f, spells, lands

    def _spells(self, code, p):
        if p.get("judge_rating") is None or not p.get("cards"):
            return None
        key = ("spells", code, tuple(p["cards"]))
        if key not in self.memo:
            app = self.app(code, "b")
            deck = app.deck(named(p["cards"])) if app else None
            if deck is None:
                self.note(code, "spells-only deck with a card not in the data")
                self.memo[key] = None
            else:
                f, _, _ = self._common(app, deck, 0.0, spells_only=True)
                self.memo[key] = f
        f = self.memo[key]
        if f is None:
            return None
        return dict(f, score=p["judge_rating"] - 75.0), p["judge_win"]

    def _full(self, code, sim, full):
        entry = full.get("entry")
        if not entry:
            self.note(code, "quick build (no Suggest Deck entry): left out")
            return None
        # The memo holds only what the cards, colors and pool size decide. The
        # entry's rating is added per record: the same 40 cards are rated
        # differently in pools of different sizes (the missing-spell charge).
        colors, size = entry["colors"], sim["pool_size"]
        key = ("full", code, json.dumps(sim["cards"], sort_keys=True), tuple(colors), size)
        if key not in self.memo:
            a, b = self.app(code, "a"), self.app(code, "b")
            names = named(sim["cards"])
            deck_a = a.deck(names) if a else None
            deck_b = b.deck(names) if b else None
            if deck_a is None or deck_b is None:
                self.note(code, "full deck with a card not in the data")
                self.memo[key] = None
            else:
                qa = a.scorer.deck_features(deck_a, colors, size, a.metrics)["card_quality"]
                qb = b.scorer.deck_features(deck_b, colors, size, b.metrics)["card_quality"]
                shift = b.scorer.WEIGHTS["card_quality"] * (qb - qa)
                f, spells, lands = self._common(b, deck_b, 0.0)
                f.update(land_facts(b, spells, lands))
                n = sum(c["count"] for c in deck_b)
                if n != DECK_SIZE:
                    self.note(code, f"deck of {n} cards")
                self.memo[key] = (f, shift, b.scorer)
        if self.memo[key] is None:
            return None
        import simulate

        f, shift, scorer = self.memo[key]
        rating = entry["rating"] + shift
        return dict(f, score=rating - 75.0), simulate.win_rate(rating, scorer)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--judges", nargs="+", required=True)
    ap.add_argument("--prep", required=True, help="Rating halves: PREP/SET/ratings_{a,b}.json.gz")
    ap.add_argument("--src", required=True, help="The app copy whose card data and scorer to use")
    ap.add_argument("--compare", nargs=4, action="append", metavar=("NAME", "RESULTS", "HEAD", "BASE"),
                    required=True)
    ap.add_argument("--expect", help="An earlier readings JSON to reproduce")
    ap.add_argument("--tolerance", type=float, default=1e-6,
                    help="Largest difference from --expect allowed, win-rate points")
    ap.add_argument("--tolerance-for", action="append", default=[], metavar="JUDGE=POINTS",
                    help="A judge's own tolerance, e.g. D=0.005 (LightGBM may differ in the last bits)")
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)

    sys.path.insert(0, os.path.abspath(args.src))
    from features import App  # noqa: E402

    judges = [Judge(p) for p in args.judges]
    grader = Grader(args.prep, App)
    rep, cache = {}, {}
    names = [j.name for j in judges]
    print("# Readings with frozen judges\n")
    print("Head minus base, paired by draft, win-rate points (SE), z. n/a: the judge needs lands, "
          "which spells-only decks don't have.\n")
    print("| comparison | drafts | deck score judge | " + " | ".join(names) + " |\n|---|---|---|"
          + "---|" * len(names))
    for name, roots, head, base in args.compare:
        if roots not in cache:
            cache[roots] = merged(roots)
        sets = cache[roots]
        diffs = {k: {} for k in ["deck score"] + names}
        n = 0
        for code, labels in sorted(sets.items()):
            if head not in labels or base not in labels:
                continue
            fh, fb, dw = [], [], []
            for i, h in labels[head].items():
                o = labels[base].get(i)
                if not o:
                    continue
                gh, gb = grader.facts(code, h), grader.facts(code, o)
                if gh is None or gb is None:
                    continue
                fh.append(gh[0])
                fb.append(gb[0])
                dw.append(gh[1] - gb[1])
            if len(fh) < 2:
                continue
            diffs["deck score"][code] = np.array(dw)
            lands = all(k in f for f in fh + fb for k in LAND_FACTS)
            for j in judges:
                if j.needs_lands and not lands:
                    continue
                diffs[j.name][code] = j.win(fh) - j.win(fb)
            n += len(fh)
        r = {k: combine(v) for k, v in diffs.items() if v}
        rep[name] = {"drafts": n, **{k: list(v) for k, v in r.items()}}
        cell = lambda k: fmt(*r[k]) if k in r else "n/a"
        print(f"| {name} | {n} | {cell('deck score')} | " + " | ".join(cell(k) for k in names) + " |")
    notes = {c: v for c, v in grader.counts.items() if v}
    if notes:
        print(f"\nLeft out or noted, by set: {notes}")

    failed = []
    own_tol = {k: float(v) for k, v in (t.split("=", 1) for t in args.tolerance_for)}
    if args.expect:
        with open(args.expect, encoding="utf-8") as f:
            old = json.load(f)
        old = old.get("readings", old)
        print("\n## Reproduction of the earlier readings\n")
        print("| comparison | judge | earlier | now | difference |\n|---|---|---|---|---|")
        for cmp, r in rep.items():
            for k in ["deck score"] + names:
                o = (old.get(cmp) or {}).get(k)
                if o is None or k not in r:
                    continue
                d = r[k][0] - o[0]
                bad = abs(d) > own_tol.get(k, args.tolerance)
                failed += [f"{cmp} / {k}"] if bad else []
                print(f"| {cmp} | {k} | {o[0]:+.6f} | {r[k][0]:+.6f} | {d:+.2e}{' FAIL' if bad else ''} |")
        print(f"\n{'All reproduce' if not failed else 'NOT reproduced: ' + ', '.join(failed)} "
              f"(tolerance {args.tolerance:g} points{''.join(f', {k} {v:g}' for k, v in own_tol.items())}).")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump({"readings": rep, "notes": notes, "reproduce_failed": failed}, f, indent=1)
    if failed:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

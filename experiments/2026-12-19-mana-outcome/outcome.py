"""Do drafters' decks win less the further their lands fall short? (PROTOCOL.md)

    python outcome.py sample --games games.csv.gz --set TDM --shards 8 --out decks/
    python outcome.py shortfall --decks decks/TDM-3.json.gz --prep PREP/TDM --src APP --out short/TDM-3.json.gz
    python outcome.py report --short short --results decks --reference reference.json --json report.json

`sample` writes the decks and their game results to separate files, and
`shortfall` reads only the decks.
"""

import argparse
import csv
import glob
import gzip
import json
import multiprocessing
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
E = os.path.join(HERE, "..")
for p in ("2026-12-17-same-pool", "2026-12-17-measurement", "2026-11-22-deck-value/judge2",
          "2026-12-19-mana-allocation", "2026-12-19-mana-allocation-guarded"):
    sys.path.insert(0, os.path.join(E, p))
sys.path.insert(0, os.path.join(E, "..", "Tools", "DeckScoreFit"))
from decks import deck_hash  # noqa: E402
from judge2 import TERMS, terms  # noqa: E402
from judge3 import SPELL_FACTS, spell_facts, split  # noqa: E402
from meas_data import expit, newton  # noqa: E402
from pools import half, key_columns, key_fields, open_lines, parse  # noqa: E402

SALT, KEEP = "mana-outcome", 4  # one deck in KEEP
SETS = ("BLB", "DFT", "DMU", "DSK", "EOE", "FDN", "FIN", "FRA", "HOB", "KTK",
        "LTR", "MSH", "NEO", "OTJ", "SNC", "SOS", "TDM", "TLA", "TMT")
COMP = ("creatures", "removal", "early", "heavy")
READ = ("payable", "payable removal", "payable 5+", "cast_t3")
BUCKETS = ("skill", "experience", "rank")

# Registered
ADDS = {"payable": 1.7571934335824193, "cast_t3": 1.0475626308833572}  # M3 - M0 on the app's decks (E3 rerun)
BAR = 0.2  # points of game win rate
DECKS = (250_000, 370_000)
MAX_SKIPPED = 0.05


# --- sample -----------------------------------------------------------------

def read_sample(path, keep=KEEP, salt=SALT):
    """({id: deck}, {id: [wins, games on the play, wins, games on the draw]}) of
    one 40-card deck in `keep`, by the hash of its ID."""
    decks, results, dropped = {}, {}, set()
    with open_lines(path) as lines:
        header = next(csv.reader([next(lines)]))
        col = {name: i for i, name in enumerate(header)}
        cols = key_columns(header)
        deck_cols = [(i, c[len("deck_"):]) for i, c in enumerate(header) if c.startswith("deck_")]
        sb_cols = [(i, c[len("sideboard_"):]) for i, c in enumerate(header) if c.startswith("sideboard_")]
        for line in lines:
            draft, build = key_fields(line, cols)
            key = f"{draft}:{build}"
            if key in dropped or (key not in decks and deck_hash(key, salt) % keep):
                continue
            fields = next(csv.reader([line])) if '"' in line else line.rstrip("\r\n").split(",")
            if key not in decks:
                d = parse(fields, col, deck_cols, sb_cols)
                if sum(d["deck"].values()) != 40:
                    dropped.add(key)
                    continue
                decks[key] = d | {"id": key}
                results[key] = [0, 0, 0, 0]
            at = 0 if fields[col["on_play"]] == "True" else 2
            results[key][at] += fields[col["won"]] == "True"
            results[key][at + 1] += 1
    return decks, results, len(dropped)


def dump(path, x):
    with gzip.open(path, "wt", encoding="utf-8") as f:
        json.dump(x, f)


def load(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def sample(args):
    decks, results, dropped = read_sample(args.games, args.keep)
    os.makedirs(args.out, exist_ok=True)
    ids = sorted(decks)
    for k in range(args.shards):
        dump(os.path.join(args.out, f"{args.set}-{k}.json.gz"),
             {"set": args.set, "shard": k, "shards": args.shards, "decks": [decks[i] for i in ids[k::args.shards]]})
    dump(os.path.join(args.out, f"results-{args.set}.json.gz"), results)
    print(f"{args.set}: {len(ids)} decks of 40 cards in {args.shards} shards, {dropped} of another size left out")


# --- shortfall --------------------------------------------------------------

W = {}  # a worker's app, simulator and cards


def start(src, prep):
    import alloc

    sim = alloc.load_simulator(src)
    import features
    from meas_features import wildcard_names
    from src.advisor.deck_builder import active_deck_colors
    from src.mana_cost import mana_color_demand

    apps = {h: features.App(os.path.join(prep, f"ratings_{'ab'[h - 1]}.json.gz")) for h in (1, 2)}
    for app in apps.values():
        wildcard_names(app)
    basic = {c: dict(apps[1].create_basic_lands(c, 1)[0], count=1) for c in "WUBRG"}
    W.update(sim=sim, bench=alloc.Bench(sim), apps=apps, basic=basic,
             names={c["name"] for c in basic.values()},
             colors=lambda spells: active_deck_colors(mana_color_demand(spells)))


def measure(d):
    """A deck's row, None for a deck of fewer than three colors, or why it was skipped."""
    import alloc
    from guarded import improve_guarded

    sim, bench, h = W["sim"], W["bench"], half(d["id"].rsplit(":", 1)[0])
    own, clean = W["apps"][h], W["apps"][3 - h]
    deck = own.deck(d["deck"])
    if deck is None:
        return "card not in the data"
    if len(W["colors"](split(deck)[0])) < 3:
        return None
    rated = clean.deck(d["deck"])
    if rated is None:
        return "card not in the data"
    slots = [dict(c, count=1) for c in deck for _ in range(int(c["count"]))]
    spare = []
    for name, k in d["pool"].items():
        k -= d["deck"].get(name, 0)
        if name not in W["names"] and k > 0:
            spare += [dict(c, count=1) for c in own.deck({name: k}) or [] for _ in range(int(c["count"]))
                      if "Land" in c["types"] and "Basic" not in c["types"]]
    a = bench.arrays(slots)
    need = int(np.bitwise_or.reduce(a.pips[~a.is_land].ravel()))
    colors = [c for c in "WUBRG" if need & sim.COLOR_BITS[c]]
    best = improve_guarded(bench, slots, colors, W["basic"], spare)[0]
    row = {"id": d["id"], **{k: d[k] for k in BUCKETS}}
    for m, s in (("human", slots), ("M3", best)):
        st = sim.simulate_deck(s, iterations=alloc.TEST_HANDS, seed=alloc.TEST_SEED)
        row[m] = bench.shares(s, alloc.TEST_HANDS, alloc.TEST_SEED) + [float(st["cast_t3"])]
    row["changed"] = alloc.lands_of(slots) != alloc.lands_of(best)
    spells = split(rated)[0]
    facts, counts = spell_facts(clean, spells), clean.rule_counts(rated, [], [])
    t = terms({k: float(counts[k]) for k in COMP})
    row["facts"] = [float(facts[k]) for k in SPELL_FACTS] + [float(t[k]) for k in TERMS]
    row["lands"] = 40 - sum(c["count"] for c in spells)
    return row


def shortfall(args):
    d = load(args.decks)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    decks = d["decks"][: args.limit]
    with multiprocessing.Pool(args.workers, start, (args.src, args.prep)) as pool:
        got = pool.map(measure, decks, chunksize=20)
    rows = [r for r in got if isinstance(r, dict)]
    out = {"set": d["set"], "shard": d["shard"], "shards": d["shards"], "decks": len(decks),
           "skipped": dict(Counter(r for r in got if isinstance(r, str))), "rows": rows}
    dump(args.out, out)
    print(f"{d['set']} {d['shard']}: {len(decks)} decks, {len(rows)} with three or more colors, "
          f"skipped {out['skipped']}")


# --- report -----------------------------------------------------------------

def dummies(values, least=200):
    """Indicators of each value but the commonest; values seen under `least` times share one."""
    n = Counter(values)
    values = [v if n[v] >= least else "(rare)" for v in values]
    return [np.array([v == x for v in values], float) for x, _ in Counter(values).most_common()[1:]]


def columns(rows, buckets=BUCKETS):
    """Controls: set, the player's buckets, the spells, the land count."""
    sets = np.array([r["set"] for r in rows])
    cols = [(sets == s).astype(float) for s in sorted(set(sets))]
    for k in buckets:
        cols += dummies([r[k] for r in rows])
    F = np.array([r["facts"] + [r["lands"]] for r in rows], float)
    sd = F.std(axis=0)
    return np.column_stack(cols + [((F - F.mean(axis=0)) / np.where(sd > 0, sd, 1))[:, sd > 0]])


def ceiling(rows, i):
    """How good the search can make the deck's lands, and its square."""
    c = np.array([r["M3"][i] for r in rows])
    c = (c - c.mean()) / c.std()
    return np.column_stack([c, c * c])


def fit(X, cells, drafts):
    """Logistic fit on (play, draw) cells. (slopes, draft-clustered covariance)."""
    n = len(cells)
    wins, games = cells[:, [0, 2]].T.ravel(), cells[:, [1, 3]].T.ravel()
    Z = np.column_stack([np.vstack([X, X]), np.r_[np.ones(n), np.zeros(n)]])
    ok = games > 0
    Z, wins, games, who = Z[ok], wins[ok], games[ok], np.r_[drafts, drafts][ok]
    b, inv = newton(Z, wins, games)
    r = (wins - games * expit(Z @ b))[:, None] * Z
    S = np.zeros((who.max() + 1, Z.shape[1]))
    np.add.at(S, who, r)
    return b, inv @ (S.T @ S) @ inv


def shortfall_of(rows, i):
    return np.array([r["M3"][i] - r["human"][i] for r in rows])


def gain_of(rows, cells, reading="payable", buckets=BUCKETS, with_ceiling=True):
    """(gain, SE): points of game win rate for what the search adds to the app's decks."""
    i = READ.index(reading)
    X = [shortfall_of(rows, i), columns(rows, buckets)] + ([ceiling(rows, i)] if with_ceiling else [])
    ids = {}
    drafts = np.array([ids.setdefault(r["id"].rsplit(":", 1)[0], len(ids)) for r in rows])
    b, V = fit(np.column_stack(X), cells, drafts)
    p = cells[:, [0, 2]].sum() / cells[:, [1, 3]].sum()
    unit = 100 * p * (1 - p) * ADDS[reading]
    return float(-b[0] * unit), float(V[0, 0] ** 0.5 * unit)


def verdict(gain, se):
    low, high = gain - 1.96 * se, gain + 1.96 * se
    if gain >= BAR and low > 0:
        return "pass"
    return "fail: the gain is below the bar" if high < BAR else "fail: undecided"


def balance(rows, reading="payable"):
    """(points, SE): how much better, by their own win rate, the players are whose
    lands are better by what the search adds; same spells, set and other buckets."""
    i = READ.index(reading)
    known = [r for r in rows if r["skill"]]
    y = np.array([100 * float(r["skill"]) for r in known])
    X = np.column_stack([shortfall_of(known, i), columns(known, ("experience", "rank")), ceiling(known, i)])
    inv = np.linalg.pinv(X.T @ X)
    b = inv @ X.T @ y
    e = (y - X @ b)[:, None] * X
    return float(-b[0] * ADDS[reading]), float((inv @ (e.T @ e) @ inv)[0, 0] ** 0.5 * ADDS[reading])


def read_all(args):
    got, rows = {}, []
    for path in sorted(glob.glob(os.path.join(args.short, "**", "*.json.gz"), recursive=True)):
        d = load(path)
        got.setdefault(d["set"], {"shards": d["shards"], "seen": set(), "decks": 0, "skipped": 0})
        g = got[d["set"]]
        g["seen"].add(d["shard"])
        g["decks"] += d["decks"]
        g["skipped"] += sum(d["skipped"].values())
        rows += [r | {"set": d["set"]} for r in d["rows"]]
    results = {}
    for path in glob.glob(os.path.join(args.results, "**", "results-*.json.gz"), recursive=True):
        results |= load(path)
    rows.sort(key=lambda r: r["id"])
    return got, rows, np.array([results[r["id"]] for r in rows], float)


def checks(got, rows, reference, sets):
    """{check: (passes, detail)}."""
    short = [s for s in sets if s not in got or len(got[s]["seen"]) != got[s]["shards"]]
    worst = max((g["skipped"] / g["decks"], s) for s, g in got.items())
    by_id = {r["id"]: r for r in rows}
    both = [i for i in reference if i in by_id]
    far = max((abs(by_id[i][m][0] - reference[i][m]) for i in both for m in ("human", "M3")), default=float("nan"))
    return {
        "every shard of every set is here": (not short, f"missing: {short}"),
        f"{DECKS[0]:,} to {DECKS[1]:,} decks": (DECKS[0] <= len(rows) <= DECKS[1], f"{len(rows):,}"),
        "no deck twice": (len(by_id) == len(rows), f"{len(rows) - len(by_id)}"),
        f"at most {MAX_SKIPPED:.0%} skipped in any set": (worst[0] <= MAX_SKIPPED, f"{worst[0]:.2%} in {worst[1]}"),
        "lands read as in the power run": (len(both) >= 100 and far < 1e-6, f"{len(both)} decks in both, largest difference {far:.2g}"),
    }


def report(args):
    got, rows, cells = read_all(args)
    with open(args.reference, encoding="utf-8") as f:
        reference = json.load(f)
    if args.shuffle is not None:  # a trial run: results dealt to other decks of the set
        rng = np.random.default_rng(args.shuffle)
        sets = np.array([r["set"] for r in rows])
        for s in set(sets):
            at = np.flatnonzero(sets == s)
            cells[at] = cells[rng.permutation(at)]
    P = print
    P("# Do better lands win more? The outcome check of the protected land search\n")
    if args.shuffle is not None:
        P("**TRIAL: results shuffled between decks. Nothing here is a finding.**\n")
    ch = checks(got, rows, reference, args.sets)
    P("## Checks\n\n| check | | |\n|---|---|---|")
    for k, (ok, detail) in ch.items():
        P(f"| {k} | {'yes' if ok else '**no**'} | {detail} |")
    out = {"checks": {k: [bool(a), b] for k, (a, b) in ch.items()}, "decks": len(rows), "games": float(cells[:, [1, 3]].sum())}
    if not all(a for a, _ in ch.values()) and args.shuffle is None:
        P("\n**Verdict: none, a check failed.** No reading is shown.")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=1)
        return 1
    short = shortfall_of(rows, 0)
    P(f"\n{len(rows):,} decks with three or more colors, {out['games']:,.0f} games. The search changes the lands of "
      f"{np.mean([r['changed'] for r in rows]):.0%}; mean shortfall {short.mean():.2f} points of payable share.\n")
    gain, se = gain_of(rows, cells)
    out["gain"], out["verdict"] = [gain, se], verdict(gain, se)
    P("## The gain, in points of game win rate\n")
    P(f"**{gain:+.3f} (SE {se:.3f}; 95% {gain - 1.96 * se:+.3f} to {gain + 1.96 * se:+.3f}), bar {BAR}: {out['verdict']}**\n")
    bal = balance(rows)
    out["balance"] = bal
    P("## Could it be the players?\n")
    P(f"Players whose lands are better by what the search adds have an overall win rate {bal[0]:+.3f} points "
      f"({bal[1]:.3f}) higher, with the same spells. The gain above already holds that win rate fixed.\n")
    P("## Other ways to read it (no part in the verdict)\n\n| reading | gain (SE) |\n|---|---|")
    other = {"without the player controls": dict(buckets=()),
             "without the ceiling control": dict(with_ceiling=False),
             "on turn-3 castability": dict(reading="cast_t3")}
    out["other"] = {}
    for k, kw in other.items():
        g = out["other"][k] = gain_of(rows, cells, **kw)
        P(f"| {k} | {g[0]:+.3f} ({g[1]:.3f}) |")
    P("\n| shortfall | decks | win rate less expected (SE), against no shortfall |\n|---|---|---|")
    out["bins"] = bins(rows, cells)
    for k, n, d, s in out["bins"]:
        P(f"| {k} | {n:,} | " + ("0 |" if s == 0 else f"{d:+.2f} ({s:.2f}) |"))
    P("\n| set | decks | gain (SE) | gain without this set |\n|---|---|---|---|")
    sets, out["sets"] = np.array([r["set"] for r in rows]), {}
    for s in sorted(set(sets)):
        a, b = np.flatnonzero(sets == s), np.flatnonzero(sets != s)
        one = gain_of([rows[j] for j in a], cells[a]) if len(a) >= 1000 else (float("nan"),) * 2
        rest = gain_of([rows[j] for j in b], cells[b]) if len(b) else (float("nan"),) * 2
        out["sets"][s] = [len(a), one, rest]
        P(f"| {s} | {len(a):,} | {one[0]:+.2f} ({one[1]:.2f}) | {rest[0]:+.3f} |")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    return 0


def bins(rows, cells):
    """Decks by shortfall: points of win rate against the decks with none."""
    x = shortfall_of(rows, 0)
    groups = [("none", np.abs(x) < 0.05), ("under none (lands better than the search's)", x <= -0.05),
              ("0 to 1", (x >= 0.05) & (x < 1)), ("1 to 3", (x >= 1) & (x < 3)), ("3 and more", x >= 3)]
    X = np.column_stack([m.astype(float) for _, m in groups[1:]] + [columns(rows), ceiling(rows, 0)])
    ids = {}
    drafts = np.array([ids.setdefault(r["id"].rsplit(":", 1)[0], len(ids)) for r in rows])
    keep = [j for j, (_, m) in enumerate(groups[1:]) if m.sum() >= 50]
    X = X[:, keep + list(range(len(groups) - 1, X.shape[1]))]
    b, V = fit(X, cells, drafts)
    p = cells[:, [0, 2]].sum() / cells[:, [1, 3]].sum()
    unit = 100 * p * (1 - p)
    out = [("none", int(groups[0][1].sum()), 0.0, 0.0)]
    for c, j in enumerate(keep):
        out.append((groups[j + 1][0], int(groups[j + 1][1].sum()), float(b[c] * unit), float(V[c, c] ** 0.5 * unit)))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("sample")
    p.add_argument("--games", required=True)
    p.add_argument("--set", required=True)
    p.add_argument("--shards", type=int, required=True)
    p.add_argument("--keep", type=int, default=KEEP)
    p.add_argument("--out", required=True)
    p = sub.add_parser("shortfall")
    for x in ("--decks", "--prep", "--src", "--out"):
        p.add_argument(x, required=True)
    p.add_argument("--limit", type=int)
    p.add_argument("--workers", type=int, default=4)
    p = sub.add_parser("report")
    for x in ("--short", "--results", "--reference", "--json"):
        p.add_argument(x, required=True)
    p.add_argument("--sets", nargs="+", default=list(SETS))
    p.add_argument("--shuffle", type=int, help="trial run: deal the results to other decks with this seed")
    args = ap.parse_args(argv)
    return {"sample": sample, "shortfall": shortfall, "report": report}[args.cmd](args) or 0


if __name__ == "__main__":
    raise SystemExit(main())

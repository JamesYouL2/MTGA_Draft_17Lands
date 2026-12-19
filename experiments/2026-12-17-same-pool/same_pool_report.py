"""Checks, readings, rules and breakdowns of a same-pool run (PROTOCOL.md).

    python same_pool_report.py --results DIR --stage smoke --sets DSK FDN TMT \
        --cplus ../2026-12-17-measurement/frozen/C+.json --json report.json > report.md

DIR holds same_pool.py's sp-SET.json.gz (seed 0) and k2-SET.json.gz (the
--decks-only build under seed 1). K0 failing stops the report before any
reading and exits 1. Rules are applied on the full stage only.
"""

import argparse
import glob
import gzip
import json
import math
import os
import sys
from collections import Counter, defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-17-measurement"))
sys.path.insert(0, os.path.join(HERE, "..", "2026-11-22-deck-value", "judge2"))
from same_pool import GRADINGS, JUDGE_NAMES, OPTIONAL, ROLES  # noqa: E402

BASICS = {"Plains", "Island", "Swamp", "Mountain", "Forest", "Wastes"}
SIZE, Z_MAIN, Z_SIDE, FREE = 0.25, 3.0, 2.0, 0.05
MAX_LEFT_OUT = 0.05
EXTRAPOLATED = 0.25
BLOCKS = ("land", "score", "composition", "spells")
BREAKDOWN_FACTS = ("cmc1", "cmc2", "creatures", "removal", "noncreature", "pips_top2", "off2_pips",
                   "n_colors", "max_pips", "q_mean", "q_sd", "q_bottom3", "lands", "basics", "nonbasics",
                   "duals", "src_small", "src_large", "src_off2", "src_short")
PAIR_MIN = 500


# ---------------------------------------------------------------- statistics

def combine(per_set):
    """Equal-weight mean of set means, SE = sqrt(sum SE^2) / sets (p3_report.combine)."""
    means = [np.mean(v) for v in per_set.values() if len(v) > 1]
    ses = [np.std(v, ddof=1) / math.sqrt(len(v)) for v in per_set.values() if len(v) > 1]
    if not means:
        return float("nan"), float("nan"), 0
    return float(np.mean(means)), float(math.sqrt(sum(s * s for s in ses)) / len(ses)), sum(
        len(v) for v in per_set.values() if len(v) > 1)


def fmt(r, d=3):
    m, se = r[0], r[1]
    if not math.isfinite(m):
        return "n/a"
    z = m / se if se else 0.0
    return f"{m:+.{d}f} ({se:.{d}f}) {z:+.1f}"


def z(r):
    return r[0] / r[1] if r[1] else 0.0


# ---------------------------------------------------------------- data

def load(results):
    sets, k2 = {}, {}
    for path in sorted(glob.glob(os.path.join(results, "**", "sp-*.json.gz"), recursive=True)):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        sets[d["set"]] = d
    for path in sorted(glob.glob(os.path.join(results, "**", "k2-*.json.gz"), recursive=True)):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        k2[d["set"]] = d
    one_charge({charge_of(d) for d in list(sets.values()) + list(k2.values())})
    return sets, k2


def charge_of(d):
    """How an output charged missing spells. Outputs from before --charge used 45 cards."""
    return d.get("charge", "full")


def one_charge(charges):
    """Refuse outputs graded with different missing-spell charges: they can't be compared."""
    if len(charges) > 1:
        raise SystemExit(f"outputs mix missing-spell charges {sorted(charges)}; regrade them alike")


def charged(deck, pool_n, charge):
    """Whether deck_scorer charged this deck for missing spells (deck_features)."""
    expected = int(23 * (min(42, pool_n if charge == "pool" else 45) / 42.0))
    return sum(deck["facts"][f"cmc{i}"] for i in range(1, 7)) < expected - 1


def keep_min_pool(sets, k2sets, min_pool):
    """Keep only records whose pool has at least min_pool cards (in place)."""
    for d in list(sets.values()) + list(k2sets.values()):
        d["records"] = [r for r in d["records"] if sum(r["pool"].values()) >= min_pool]


def cards_hash(d):
    """A short key for a deck's cards (a slim record keeps it in place of them)."""
    import hashlib

    c = d["cards"]
    return c if isinstance(c, str) else hashlib.sha1(json.dumps(c, sort_keys=True).encode()).hexdigest()[:20]


def prepare(d, slim, cplus=None):
    """One same_pool.py output, checked whole and then slimmed, so that many fit in
    memory: K0's failures go in d["k0"], K5 (with cplus) marks each deck
    "atypical", then slim(record) replaces each record."""
    data = Data({d["set"]: d}, cplus)
    d["k0"] = k0(data, [d["set"]])
    if cplus is not None:
        k5(data)
    d["records"] = [slim(r) for r in d["records"]]
    return d


def load_slim(results, slim, cplus=None):
    """{label: {set: prepared output}} for every sp-*.json.gz under results."""
    out, charges = defaultdict(dict), set()
    for path in sorted(glob.glob(os.path.join(results, "**", "sp-*.json.gz"), recursive=True)):
        with gzip.open(path, "rt", encoding="utf-8") as f:
            d = json.load(f)
        charges.add(charge_of(d))
        one_charge(charges)
        out[d.get("label", "")][d["set"]] = prepare(d, slim, cplus)
        del d
    return out


def k0_prepared(sets, expected_sets):
    """K0 over prepared outputs: the set coverage, then each file's own failures."""
    fails = []
    missing = sorted(set(expected_sets) - set(sets))
    if missing:
        fails.append(f"sets missing: {missing}")
    extra = sorted(set(sets) - set(expected_sets))
    if extra:
        fails.append(f"unexpected sets: {extra}")
    for s, d in sorted(sets.items()):
        fails += d["k0"]
    return fails


def atypical_share(sets, role="first"):
    """K5's atypical share for one role over prepared outputs (main pools of sets with K5 flags)."""
    a = n = 0
    for d in sets.values():
        for r in d["records"]:
            x = deck(r, role)
            if r["kind"] == "main" and x is not None and x.get("atypical") is not None:
                a += bool(x["atypical"])
                n += 1
    return a / n if n else None


def deck(r, role):
    i = r["roles"].get(role)
    return None if i is None else r["decks"][i]


def win(d, judge, grading="rule"):
    return d["win"][grading][judge]


class Data:
    def __init__(self, sets, cplus):
        self.sets = sets
        self.main = {s: [r for r in d["records"] if r["kind"] == "main"] for s, d in sets.items()}
        self.k4 = {s: [r for r in d["records"] if r["kind"] == "k4"] for s, d in sets.items()}
        self.headline = sorted(s for s, rs in self.main.items() if rs and not rs[0]["in_training"])
        self.cplus = cplus
        self.typical = {}

    def diffs(self, head, base, judge, grading="rule", which="main", keep=None, sets=None):
        """{set: head - base per pool} for pools that have both decks."""
        src = self.main if which == "main" else self.k4
        out = {}
        for s in (sets if sets is not None else self.headline):
            vals = []
            for r in src.get(s, []):
                h, b = deck(r, head), deck(r, base)
                if h is None or b is None or (keep is not None and not keep(r, h, b)):
                    continue
                vals.append(win(h, judge, grading) - win(b, judge, grading))
            out[s] = np.array(vals)
        return out

    def reading(self, head, base, judge, **kw):
        return combine(self.diffs(head, base, judge, **kw))


# ---------------------------------------------------------------- checks

def k0(data, expected_sets):
    fails = []
    missing = sorted(set(expected_sets) - set(data.sets))
    if missing:
        fails.append(f"sets missing: {missing}")
    extra = sorted(set(data.sets) - set(expected_sets))
    if extra:
        fails.append(f"unexpected sets: {extra}")
    required = [r for r in ROLES if r not in OPTIONAL]
    for s, d in sorted(data.sets.items()):
        if d.get("decks_only"):
            fails.append(f"{s}: the main results are decks-only")
            continue
        sampled = d["sampled"].get("main", 0)
        left = sum(n for kind, _, n in d["left_out"] if kind == "main")
        if sampled == 0:
            fails.append(f"{s}: no pools sampled")
        elif left / sampled > MAX_LEFT_OUT:
            fails.append(f"{s}: {left} of {sampled} sampled pools left out ({left / sampled:.1%} > 5%)")
        for r in d["records"]:
            lacking = [role for role in required if role not in r["roles"]]
            if lacking:
                fails.append(f"{s} {r['id']}: no {lacking}")
            for x in r["decks"]:
                if not x.get("human") and x["n_cards"] != 40:
                    fails.append(f"{s} {r['id']}: builder deck of {x['n_cards']} cards")
                if not x.get("judged"):
                    fails.append(f"{s} {r['id']}: a judge didn't read deck {x['roles'] or x.get('label')}")
                if not x.get("from_pool"):
                    fails.append(f"{s} {r['id']}: deck {x['roles'] or x.get('label')} uses cards not in the pool")
    return fails


def k1(data):
    rows = []
    for s, d in sorted(data.sets.items()):
        recs = data.main[s]
        sizes = sorted(sum(r["pool"].values()) for r in recs) or [0]
        humans = Counter(deck(r, "human")["n_cards"] for r in recs)
        rows.append({
            "set": s, **{k: v for k, v in d["pool_counts"].items()},
            "sampled": d["sampled"], "built": dict(Counter(r["kind"] for r in d["records"])),
            "left_out": d["left_out"], "pool size min/median/max": [sizes[0], sizes[len(sizes) // 2], sizes[-1]],
            "human decks not 40": sum(n for k, n in humans.items() if k != 40),
            "builder decks charged for missing spells": sum(
                1 for r in recs for x in r["decks"] if not x.get("human") and x["facts"]
                and charged(x, sum(r["pool"].values()), charge_of(d))),
            "seconds": d["seconds"], "unmatched": d["unmatched"],
        })
    return rows


def k2(data, k2sets):
    out = {}
    for s, d in sorted(data.sets.items()):
        other = k2sets.get(s)
        if other is None:
            out[s] = None
            continue
        mine = {r["id"]: r for r in d["records"]}
        same = differ = 0
        for r in other["records"]:
            m = mine.get(r["id"])
            if m is None:
                continue
            a = [m["decks"][i]["cards"] for i in m["generated"]] + [deck(m, "first")["cards"]]
            b = [r["decks"][i]["cards"] for i in r["generated"]] + [deck(r, "first")["cards"]]
            if a == b:
                same += 1
            else:
                differ += 1
        out[s] = {"compared": same + differ, "identical": same, "differ": differ,
                  "seeds": [d.get("pythonhashseed"), other.get("pythonhashseed")]}
    return out


def k3(data):
    reg = agree_reg = built = agree_built = 0
    for s in data.sets:
        for r in data.main[s]:
            h = deck(r, "human")
            reg += 1
            rc, rs = h["rule_colors"]
            gc, gs = h["registered_colors"]
            agree_reg += set(rc) == set(gc) and set(rs) == set(gs)
            f = deck(r, "first")
            if f.get("builder_colors"):
                built += 1
                bc, bs = f["builder_colors"]
                fc, fs = f["rule_colors"]
                agree_built += set(bc) == set(fc) and set(bs) == set(fs)
    return {"human decks": reg, "registered colors agree with the rule": agree_reg / max(1, reg),
            "first decks": built, "builder colors agree with the rule": agree_built / max(1, built)}


def k4(data):
    """R1 (first - human) on in-training pools vs kept-out pools, 17 sets."""
    out, ok = {}, True
    sets = [s for s in data.headline if data.k4.get(s)]
    if not sets:
        return {"sets": [], "pass": None}
    for j in JUDGE_NAMES:
        a = data.reading("first", "human", j, sets=sets)
        b = data.reading("first", "human", j, which="k4", sets=sets)
        se = math.hypot(a[1], b[1])
        within = abs(a[0] - b[0]) <= 2 * se if se else True
        ok = ok and within
        out[j] = {"kept out": a[:2], "in training": b[:2], "within 2 SE": within}
    return {"sets": sets, "pass": ok, **out}


def k5(data):
    """Atypical decks: more facts outside the human 1-99% ranges than 90% of human decks."""
    cols = data.cplus["columns"]
    share = defaultdict(lambda: [0, 0])
    facts_out = defaultdict(Counter)
    for s in data.sets:
        recs = data.main[s]
        H = np.array([[deck(r, "human")["facts"][c] for c in cols] for r in recs], dtype=float)
        if len(H) < 20:
            continue
        lo, hi = np.percentile(H, 1, axis=0), np.percentile(H, 99, axis=0)
        n_out = lambda f: [c for c, v, a, b in zip(cols, [f[c] for c in cols], lo, hi) if v < a or v > b]
        human_counts = [len(n_out(deck(r, "human")["facts"])) for r in recs]
        limit = np.percentile(human_counts, 90)
        for r in recs:
            for x in r["decks"]:
                o = n_out(x["facts"])
                x["atypical"] = len(o) > limit
            for role in ROLES:
                x = deck(r, role)
                if x is None:
                    continue
                share[role][0] += x["atypical"]
                share[role][1] += 1
                if x["atypical"]:
                    facts_out[role].update(n_out(x["facts"]))
    return {role: {"atypical": a / n if n else float("nan"), "decks": n,
                   "extrapolated": (a / n if n else 0) > EXTRAPOLATED,
                   "facts most often outside": facts_out[role].most_common(5)}
            for role, (a, n) in share.items()}


# ---------------------------------------------------------------- readings

ROWS = {
    "R1 first - human": ("first", "human", None),
    "R2 first - top (all pools)": ("first", "top", None),
    "R2 first - top (pools where it fires)": ("first", "top", lambda r, h, b: r["fires"]),
    "R3 safe - first": ("safe", "first", None),
    "R3 splash - first": ("splash", "first", None),
    "R3 soup - first": ("soup", "first", None),
    "R4 first+P - first": ("first+P", "first", None),
    "R4 human+P - human": ("human+P", "human", None),
    "R5 bestC - first": ("bestC", "first", None),
    "R5 bestC+ - first": ("bestC+", "first", None),
    "R5 bestC/shown - first": ("bestC/shown", "first", None),
    "R5 bestC+/shown - first": ("bestC+/shown", "first", None),
    "R6 human - bestC+": ("human", "bestC+", None),
    "R6 human - bestC": ("human", "bestC", None),
}


def readings(data):
    out = {}
    for name, (head, base, keep) in ROWS.items():
        row = {}
        for g in GRADINGS:
            row[g] = {j: data.reading(head, base, j, grading=g, keep=keep) for j in JUDGE_NAMES}
        typical = (lambda r, h, b, keep=keep: (keep is None or keep(r, h, b))
                   and not h.get("atypical") and not b.get("atypical"))
        row["typical"] = {j: data.reading(head, base, j, keep=typical) for j in JUDGE_NAMES}
        out[name] = row
    return out


def shares(data):
    """Shares and counts beside the readings (R1, R2, R4, R6)."""
    n = defaultdict(int)
    tot = defaultdict(int)
    gap = []
    for s in data.headline:
        for r in data.main[s]:
            tot["pools"] += 1
            h, f = deck(r, "human"), deck(r, "first")
            for j in JUDGE_NAMES:
                n[f"human above first: {j}"] += win(h, j) > win(f, j)
                n[f"human above every build: {j}"] += all(win(h, j) > win(r["decks"][i], j) for i in r["generated"])
            if r["fires"]:
                n["promotion fires"] += 1
                gap.append(r["gap"])
                top = deck(r, "top")
                n["fired: top is splash"] += (top.get("label") or "").startswith("Splash")
                n["fired: top is soup"] += top.get("label") == "Good Stuff (Soup)"
            n["safe is top (first without the promotion)"] += r["roles"].get("safe") == r["roles"]["top"]
            n["Power Up swaps: first"] += r["swapped"]["first+P"]
            n["Power Up swaps: human"] += r["swapped"]["human+P"]
            for role in OPTIONAL:
                n[f"pools with {role}"] += role in r["roles"]
    p = max(1, tot["pools"])
    out = {k: v / p for k, v in sorted(n.items())}
    out["pools"] = tot["pools"]
    out["score gap top - first when fired (mean)"] = float(np.mean(gap)) if gap else float("nan")
    return out


def block_split(data, head, base, keep=None):
    """C+'s reading in four blocks (R7), linearized to points at each pair's mean win."""
    spec = data.cplus
    cols, mu, sd, beta = spec["columns"], np.array(spec["mu"]), np.array(spec["sd"]), np.array(spec["beta"])
    from judge3 import LAND_FACTS, SPELL_FACTS
    from judge2 import TERMS
    groups = {"land": [c in LAND_FACTS for c in cols], "score": [c == "score" for c in cols],
              "composition": [c in TERMS for c in cols], "spells": [c in SPELL_FACTS for c in cols]}
    per = {b: {} for b in BLOCKS}
    for s in data.headline:
        vals = {b: [] for b in BLOCKS}
        for r in data.main[s]:
            h, b0 = deck(r, head), deck(r, base)
            if h is None or b0 is None or (keep is not None and not keep(r, h, b0)):
                continue
            xh = (np.array([h["facts"][c] for c in cols]) - mu) / sd * beta
            xb = (np.array([b0["facts"][c] for c in cols]) - mu) / sd * beta
            p = (win(h, "C+") + win(b0, "C+")) / 200.0
            slope = 100 * p * (1 - p)
            for blk, mask in groups.items():
                vals[blk].append(slope * float((xh - xb)[np.array(mask)].sum()))
        for blk in BLOCKS:
            per[blk][s] = np.array(vals[blk])
    return {blk: combine(v) for blk, v in per.items()}


# ---------------------------------------------------------------- breakdowns

def spells_of(x):
    return {n: k for n, k in x["cards"].items() if n not in x["lands"]}


def shared(a, b):
    return sum(min(k, b.get(n, 0)) for n, k in a.items())


def breakdown(data, head, base):
    c = Counter()
    n = 0
    diffs = {f: [] for f in BREAKDOWN_FACTS}
    spells_changed, lands_changed, land_count = [], [], []
    for s in data.headline:
        for r in data.main[s]:
            h, b = deck(r, head), deck(r, base)
            if h is None or b is None:
                continue
            n += 1
            hc, hs = h["rule_colors"]
            bc, bs = b["rule_colors"]
            c["main pair differs"] += set(hc[:2]) != set(bc[:2])
            c["splash added"] += bool(hs) and not bs
            c["splash removed"] += bool(bs) and not hs
            sh, sb = spells_of(h), spells_of(b)
            spells_changed.append(max(sum(sh.values()), sum(sb.values())) - shared(sh, sb))
            lands_changed.append(max(sum(h["lands"].values()), sum(b["lands"].values())) - shared(h["lands"], b["lands"]))
            land_count.append(sum(h["lands"].values()) - sum(b["lands"].values()))
            for f in BREAKDOWN_FACTS:
                diffs[f].append(h["facts"][f] - b["facts"][f])
    m = lambda v: float(np.mean(v)) if v else float("nan")
    return {"pools": n, **{k: v / max(1, n) for k, v in c.items()},
            "spells changed (mean)": m(spells_changed), "lands changed (mean)": m(lands_changed),
            "land count head - base (mean)": m(land_count),
            "facts head - base (mean)": {f: m(v) for f, v in diffs.items()}}


def by_group(data, head, base, key, minimum=0):
    groups = defaultdict(lambda: defaultdict(list))
    for s in data.headline:
        for r in data.main[s]:
            h, b = deck(r, head), deck(r, base)
            if h is None or b is None:
                continue
            g = key(r)
            for j in ("deck score", "C", "C+"):
                groups[g][(j, s)].append(win(h, j) - win(b, j))
    out = {}
    for g, cells in sorted(groups.items(), key=lambda kv: str(kv[0])):
        total = sum(len(v) for (j, s), v in cells.items() if j == "C+")
        if total < minimum:
            continue
        out[str(g)] = {"pools": total, **{j: combine({s: np.array(v) for (jj, s), v in cells.items() if jj == j})[:2]
                                          for j in ("deck score", "C", "C+")}}
    return out


def by_set(data, head, base):
    out = {}
    for s in sorted(data.sets):
        out[s] = {"in training": bool(data.main[s] and data.main[s][0]["in_training"])}
        for j in JUDGE_NAMES:
            v = data.diffs(head, base, j, sets=[s])[s]
            out[s][j] = [float(v.mean()), float(v.std(ddof=1) / math.sqrt(len(v)))] if len(v) > 1 else None
    return out


def disagree(data):
    """Pools where C+ and the deck score judge give first - human opposite signs."""
    keep = lambda r, h, b: (win(h, "C+") - win(b, "C+")) * (win(h, "deck score") - win(b, "deck score")) < 0
    pools = sum(1 for s in data.headline for r in data.main[s] if keep(r, deck(r, "first"), deck(r, "human")))
    total = sum(len(data.main[s]) for s in data.headline)
    return {"share": pools / max(1, total),
            **{j: data.reading("first", "human", j, keep=keep)[:2] for j in JUDGE_NAMES}}


# ---------------------------------------------------------------- rules

def counts(row, sign=+1):
    """A gap that counts, in the direction sign: C and C+ at SIZE and 3 SE, D and
    the deck score judge at 2 SE the same way."""
    r = row["rule"]
    main = all(sign * r[j][0] >= SIZE and sign * z(r[j]) >= Z_MAIN for j in ("C", "C+"))
    side = all(sign * z(r[j]) >= Z_SIDE for j in ("D", "deck score"))
    return main and side


def consistent(row):
    """No sign change across colorings or on typical decks, for C and C+."""
    signs = set()
    for g in list(GRADINGS) + ["typical"]:
        for j in ("C", "C+"):
            m = row[g][j][0]
            if math.isfinite(m):
                signs.add(m > 0)
    return len(signs) <= 1


def rules(R, typical, blocks):
    out = {}
    ranking = [k for k in ("R5 bestC+ - first", "R5 bestC - first") if counts(R[k]) and consistent(R[k])]
    gen_row = R["R6 human - bestC+"]
    generation = counts(gen_row) and consistent(gen_row) and not typical.get("bestC+", {}).get("extrapolated")
    promo = R["R2 first - top (pools where it fires)"]["rule"]
    promotion = (all(promo[j][0] <= -SIZE and z(promo[j]) <= -Z_MAIN for j in ("C", "C+"))
                 and z(promo["D"]) <= -Z_SIDE and consistent(R["R2 first - top (pools where it fires)"]))
    out["ranking (-> 2B, deck score)"] = ranking or False
    out["generation (-> candidate generation)"] = generation
    out["promotion (-> promotion rule)"] = promotion
    gaps = {"ranking": "R5 bestC+ - first", "generation": "R6 human - bestC+", "promotion": "R2 fired"}
    mana = {}
    for name, ok in (("ranking", bool(ranking)), ("generation", generation), ("promotion", promotion)):
        if not ok:
            continue
        b = blocks[gaps[name]]
        total = sum(b[k][0] for k in BLOCKS)
        mana[name] = bool(total and b["land"][0] / total >= 0.5)
    out["mana (-> mana optimization)"] = mana or False
    hi = lambda r: r[0] + 1.96 * r[1]
    r5, r1 = R["R5 bestC+ - first"]["rule"], R["R1 first - human"]["rule"]
    close = (not ranking and not generation and not promotion
             and all(hi(r5[j]) < SIZE for j in ("C", "C+"))
             and all(-r1[j][0] + 1.96 * r1[j][1] < SIZE for j in ("C", "C+")))
    out["close (-> drafting)"] = close
    out["inconclusive"] = not (ranking or generation or promotion or close)
    inside = lambda r: abs(r[0]) + 1.96 * r[1] < FREE
    out["promotion free"] = all(inside(promo[j]) for j in ("C", "C+"))
    for k in ("R4 first+P - first", "R4 human+P - human"):
        row = R[k]
        out[f"{k}: counts"] = ("gain" if counts(row, +1) else "loss" if counts(row, -1) else False)
        out[f"{k}: neutral"] = all(inside(row["rule"][j]) for j in ("C", "C+"))
    return out


# ---------------------------------------------------------------- output

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", required=True)
    ap.add_argument("--stage", required=True, choices=["smoke", "screen", "full"])
    ap.add_argument("--sets", nargs="+", required=True, help="The sets this stage expects")
    ap.add_argument("--cplus", required=True, help="frozen/C+.json, for R7 and K5")
    ap.add_argument("--json", required=True)
    ap.add_argument("--min-pool", type=int, default=0,
                    help="After K0, keep only pools of at least this many cards (a sensitivity reading)")
    args = ap.parse_args(argv)

    with open(args.cplus, encoding="utf-8") as f:
        cplus = json.load(f)
    sets, k2sets = load(args.results)
    data = Data(sets, cplus)
    rep = {"stage": args.stage, "sets": sorted(sets), "headline sets": data.headline,
           "charge": sorted({d.get("charge", "full") for d in sets.values()}), "min pool": args.min_pool}
    P = print
    P(f"# Same-pool decks: {args.stage} run\n")
    if args.stage != "full":
        P(f"**{args.stage.capitalize()} run: the protocol's rules are not applied, and no number here is a result.**\n")
    P(f"Missing spells charged against: {', '.join('each pool' if c == 'pool' else '45 cards' for c in rep['charge'])}.\n")

    fails = k0(data, args.sets)
    rep["K0"] = {"pass": not fails, "failures": fails[:200], "failure count": len(fails)}
    P("## K0, hard failures\n")
    if fails:
        P(f"**FAILED** ({len(fails)}):\n")
        for x in fails[:50]:
            P(f"- {x}")
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(rep, f, indent=1)
        raise SystemExit(1)
    P("Passed: every set, every required deck, builder decks of 40 cards, every judge read every deck, "
      "every deck from its pool, at most 5% of a set's pools left out.\n")
    if args.min_pool:
        keep_min_pool(sets, k2sets, args.min_pool)
        data = Data(sets, cplus)
        rep["headline sets"] = data.headline
        P(f"**Sensitivity reading:** from here on, only pools of {args.min_pool} cards or more (basics not "
          f"counted): {sum(len(d['records']) for d in sets.values())} pools.\n")

    rep["K1"] = k1(data)
    P("## K1, pools\n")
    P("| set | drafts outside Phase 1 | main pools | in training | left out | pool size min/med/max | human not 40 | s |")
    P("|---|---|---|---|---|---|---|---|")
    for r in rep["K1"]:
        left = sum(n for kind, _, n in r["left_out"] if kind == "main")
        P(f"| {r['set']} | {r['drafts outside the Phase 1 sample']} | {r['built'].get('main', 0)} | "
          f"{r['main pools in training']} | {left} | {'/'.join(map(str, r['pool size min/median/max']))} | "
          f"{r['human decks not 40']} | {r['seconds']:.0f} |")
    reasons = Counter()
    for r in rep["K1"]:
        for kind, why, n in r["left_out"]:
            reasons[f"{kind}: {why}"] += n
    P(f"\nLeft out, by reason: {dict(reasons) or 'none'}\n")

    rep["K2"] = k2(data, k2sets)
    P("## K2, determinism (seed 0 vs seed 1)\n")
    for s, v in rep["K2"].items():
        P(f"- {s}: " + ("not run" if v is None else f"{v['identical']} of {v['compared']} pools identical"))
    P("")

    rep["K3"] = k3(data)
    P("## K3, colors\n")
    P(f"- Human decks whose registered colors match the color rule: {rep['K3']['registered colors agree with the rule']:.1%}")
    P(f"- First decks whose builder colors match the color rule: {rep['K3']['builder colors agree with the rule']:.1%}\n")

    rep["K5"] = k5(data)
    rep["K4"] = k4(data)
    P("## K4, pools in training\n")
    if rep["K4"]["pass"] is None:
        P("No in-training pools in the headline sets.\n")
    else:
        P(f"R1 (first - human) on {len(rep['K4']['sets'])} sets, kept-out vs in-training pools: "
          f"{'within 2 SEs on every judge' if rep['K4']['pass'] else 'NOT within 2 SEs'}.\n")
        for j in JUDGE_NAMES:
            v = rep["K4"][j]
            P(f"- {j}: kept out {fmt(v['kept out'])}, in training {fmt(v['in training'])}")
        P("")
    P("## K5, typical decks\n")
    P("| deck | atypical | extrapolated | facts most often outside |\n|---|---|---|---|")
    for role in ROLES:
        v = rep["K5"].get(role)
        if v:
            P(f"| {role} | {v['atypical']:.1%} | {'yes' if v['extrapolated'] else ''} | "
              f"{', '.join(f'{c} ({n})' for c, n in v['facts most often outside'])} |")
    P("")

    R = readings(data)
    rep["readings"] = {k: {g: {j: list(v[:2]) + [v[2]] for j, v in row[g].items()} for g in row} for k, row in R.items()}
    P(f"## Readings (headline sets: {', '.join(data.headline) or 'none'})\n")
    P("Head minus base, paired by pool, win-rate points (SE) z; color rule unless marked.\n")
    P("| reading | pools | deck score | C | C+ | D | C, C+ registered | C, C+ builder | C, C+ typical only |")
    P("|---|---|---|---|---|---|---|---|---|")
    for k, row in R.items():
        r = row["rule"]
        alt = lambda g: f"{fmt(row[g]['C'], 2)}; {fmt(row[g]['C+'], 2)}"
        P(f"| {k} | {r['C'][2]} | {fmt(r['deck score'])} | {fmt(r['C'])} | {fmt(r['C+'])} | {fmt(r['D'])} | "
          f"{alt('registered')} | {alt('builder')} | {alt('typical')} |")
    rep["shares"] = shares(data)
    P("\nShares of headline pools:\n")
    for k, v in rep["shares"].items():
        P(f"- {k}: {v:.1%}" if isinstance(v, float) and "mean" not in k else f"- {k}: {v}")
    blocks = {"R1 first - human": block_split(data, "first", "human"),
              "R2 fired": block_split(data, "first", "top", keep=lambda r, h, b: r["fires"]),
              "R5 bestC+ - first": block_split(data, "bestC+", "first"),
              "R6 human - bestC+": block_split(data, "human", "bestC+")}
    rep["R7"] = {k: {b: list(v[:2]) for b, v in x.items()} for k, x in blocks.items()}
    P("\n## R7, C+ in blocks (points, linearized)\n")
    P("| reading | " + " | ".join(BLOCKS) + " |\n|---|" + "---|" * len(BLOCKS))
    for k, x in blocks.items():
        P(f"| {k} | " + " | ".join(fmt(x[b]) for b in BLOCKS) + " |")

    P("\n## Rules\n")
    if args.stage == "full":
        rep["rules"] = rules(R, rep["K5"], blocks)
        for k, v in rep["rules"].items():
            P(f"- {k}: {v}")
    else:
        rep["rules"] = None
        P(f"Not applied: {args.stage} run.")

    P("\n## Breakdowns\n")
    rep["breakdowns"] = {}
    for head, base in (("first", "human"), ("bestC+", "first")):
        name = f"{head} vs {base}"
        b = {"changes": breakdown(data, head, base), "by set": by_set(data, head, base),
             "by human pair": by_group(data, head, base,
                                       lambda r: "".join(sorted(deck(r, "human")["rule_colors"][0][:2])), PAIR_MIN),
             "by experience": by_group(data, head, base, lambda r: r["experience"]),
             "by skill": by_group(data, head, base, lambda r: r["skill"])}
        rep["breakdowns"][name] = b
        ch = b["changes"]
        P(f"### {name}\n")
        P(f"- pools {ch['pools']}; main pair differs {ch.get('main pair differs', 0):.1%}; splash added "
          f"{ch.get('splash added', 0):.1%}, removed {ch.get('splash removed', 0):.1%}")
        P(f"- spells changed {ch['spells changed (mean)']:.2f}, lands changed {ch['lands changed (mean)']:.2f}, "
          f"land count difference {ch['land count head - base (mean)']:+.2f}")
        P("- facts, head - base: " + ", ".join(f"{f} {v:+.2f}" for f, v in ch["facts head - base (mean)"].items()))
        P("\n| set | in training | deck score | C | C+ | D |\n|---|---|---|---|---|---|")
        for s, v in b["by set"].items():
            P(f"| {s} | {v['in training']} | " + " | ".join(fmt(v[j]) if v[j] else "n/a" for j in JUDGE_NAMES) + " |")
        for g in ("by human pair", "by experience", "by skill"):
            P(f"\n{g}: " + "; ".join(f"{k} ({v['pools']}): C+ {fmt(v['C+'], 2)}" for k, v in b[g].items()))
        P("")
    rep["disagree"] = disagree(data)
    d = rep["disagree"]
    P(f"Pools where C+ and the deck score judge disagree on first - human: {d['share']:.1%}; there, "
      + ", ".join(f"{j} {fmt(d[j])}" for j in JUDGE_NAMES))

    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(rep, f, indent=1, default=float)


if __name__ == "__main__":
    main()

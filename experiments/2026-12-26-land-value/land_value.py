"""Value of each kind of nonbasic land per copy in the deck, set by set (PROTOCOL.md).

    python land_value.py --hands DIR --prep DIR --pilot HOB TMT --json out.json > report.md
"""

import argparse
import gzip
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np

import hands
import value as v

KINDS = ("basic",) + v.CLASSES
GROUPS = ("two colors", "two and a splash", "three colors")
FEW = 1500  # copies seen in kept opening hands a set needs for a kind to be read there
SEEN, BASIC_IWD = 0.428, -1.84  # today's judge: SEEN x (IWD - BASIC_IWD) a copy


def group_of(main, splash):
    return GROUPS[1 if splash else 0] if len(main) == 2 else GROUPS[2] if len(main) == 3 else None


def estimate(y, open_x, draw_x, deck, hand, draw, draft):
    """Per column: win-rate points a copy in the deck adds over a basic, its two parts and SEs.
    A copy is in the opening hand or drawn later for a known share of games."""
    n = open_x.shape[1]
    b, cov = v.ols(np.hstack([open_x, draw_x]), y, draft)
    copies = deck.sum(0)
    p = np.concatenate([hand.sum(0) / copies, draw.sum(0) / copies])
    out = []
    for k in range(n):
        w = np.zeros(2 * n)
        w[[k, n + k]] = p[[k, n + k]]
        out.append({"value": 100 * float(w @ b), "se": 100 * float(np.sqrt(w @ cov @ w)),
                    "open": 100 * float(b[k]), "open_se": 100 * float(np.sqrt(cov[k, k])),
                    "drawn": 100 * float(b[n + k]), "drawn_se": 100 * float(np.sqrt(cov[n + k, n + k])),
                    "p_open": float(p[k]), "p_drawn": float(p[n + k]), "seen": int(hand[:, k].sum()), "copies": int(copies[k])})
    return out


def one(job):
    code, hand_dir, prep = job
    d = dict(np.load(os.path.join(hand_dir, code + ".npz")))
    with gzip.open(os.path.join(prep, code, code, "ratings_a.json.gz"), "rt", encoding="utf-8") as f:
        cards = hands.lands_of(json.load(f))
    combos, ix = np.unique(np.char.add(np.char.add(d["main"], "|"), d["splash"]), return_inverse=True)
    split = [c.split("|") for c in combos]
    table = np.array([[KINDS.index(k) for k in v.kinds(d["names"], cards, *c)] for c in split])[ix]
    groups = np.array([GROUPS.index(g) if (g := group_of(*c)) else -1 for c in split])[ix]
    lands = d["deck"].sum(1)
    sane = (lands >= 14) & (lands <= 20) & (d["opening_hand"] <= d["deck"]).all(1) & (d["opening_hand"] + d["drawn"] <= d["deck"]).all(1)
    out = {"set": code, "games": len(lands), "odd": float(1 - sane.mean()), "groups": {}, "lands": []}
    for g, name in enumerate(GROUPS):
        mine = (groups == g) & sane
        ok = mine & (d["mulligans"] == 0)
        if ok.sum() < 2000:
            continue
        deck, hand, draw = (v.by_kind(d[k][ok], table[ok]) for k in ("deck", "opening_hand", "drawn"))
        deck, hand, draw = (np.pad(a, ((0, 0), (0, len(KINDS) - a.shape[1]))) for a in (deck, hand, draw))
        y = v.baseline(d, ok, d["opening_hand"].sum(1))
        ho, dr = v.excess(hand, deck), v.excess(draw, deck - hand)
        use = [k for k in range(1, len(KINDS)) if hand[:, k].sum() >= FEW]
        if not use:
            continue
        est = estimate(y, ho[:, use], dr[:, use], deck[:, use], hand[:, use], draw[:, use], d["draft"][ok])
        mull = 100 * float(d["won"][ok].mean() - d["won"][mine & (d["mulligans"] > 0)].mean())
        kept = float(ok.sum() / mine.sum())
        for k, e in zip(use, est):
            # Hands with a dual are kept more often. If every hand it saves would else have
            # cost a full mulligan, the copy is worth this much more: an upper bound.
            e["keep_bound"] = e["p_open"] * kept * float(ho[:, k].mean() / ho[:, k].var()) * mull
        out["groups"][name] = {"games": int(ok.sum()), "kinds": {KINDS[k]: e for k, e in zip(use, est)}}
        if g > 1:
            continue
        # The same for each land by itself, over the decks where it is that kind.
        raw_o, raw_d = v.excess(d["opening_hand"][ok], d["deck"][ok]), v.excess(d["drawn"][ok], (d["deck"] - d["opening_hand"])[ok])
        for j, land in enumerate(d["names"]):
            for k in use:
                own = table[ok][:, j] == k
                if (d["opening_hand"][ok][own, j]).sum() < 1000:
                    continue
                rest = [q for q in use if q != k]
                col = lambda raw, kindwise: np.column_stack([raw[own, j], kindwise[own, k] - raw[own, j]] + [kindwise[own, q] for q in rest])  # noqa: E731
                pick = lambda a, by: np.column_stack([a[ok][own, j], by[own, k] - a[ok][own, j]] + [by[own, q] for q in rest]).astype(float)  # noqa: E731
                e = estimate(y[own], col(raw_o, ho), col(raw_d, dr), pick(d["deck"], deck) + 1e-9, pick(d["opening_hand"], hand),
                             pick(d["drawn"], draw), d["draft"][ok][own])[0]
                stats = cards[land].get("deck_colors", {}).get("All Decks", {})
                e.update(set=code, land=str(land), kind=KINDS[k], group=name, iwd=stats.get("iwd") if stats.get("gihwr") else None,
                         tapped="enters tapped" in (cards[land].get("oracle_text") or ""))
                out["lands"].append(e)
    return out


def mean(rows, key, se):
    """Equal-weight mean over sets and its SE from the sets' own SEs; and SE from their spread."""
    x, s = np.array([r[key] for r in rows]), np.array([r[se] for r in rows])
    return float(x.mean()), float(np.sqrt((s ** 2).sum()) / len(x)), float(x.std(ddof=1) / np.sqrt(len(x))) if len(x) > 1 else float("nan")


def spread(rows):
    """(weighted mean, SD between lands beyond chance) of land values (DerSimonian-Laird)."""
    x, w = np.array([r["value"] for r in rows]), 1 / np.array([r["se"] for r in rows]) ** 2
    m = (w * x).sum() / w.sum()
    q = (w * (x - m) ** 2).sum() - (len(x) - 1)
    return float(m), float(np.sqrt(max(0.0, q / (w.sum() - (w ** 2).sum() / w.sum()))))


def slope(rows):
    """Value against the land's IWD, weighted: (slope, SE)."""
    rows = [r for r in rows if r["iwd"] is not None]
    if len(rows) < 5:
        return None
    w = 1 / np.array([r["se"] for r in rows]) ** 2
    x, y = np.array([r["iwd"] for r in rows]), np.array([r["value"] for r in rows])
    x = x - (w * x).sum() / w.sum()
    return float((w * x * y).sum() / (w * x * x).sum()), float(1 / np.sqrt((w * x * x).sum()))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--hands", required=True)
    ap.add_argument("--prep", required=True)
    ap.add_argument("--pilot", nargs="*", default=[])
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--json", required=True)
    a = ap.parse_args()
    codes = a.only or sorted(f[:-4] for f in os.listdir(a.hands) if f.endswith(".npz"))
    with ProcessPoolExecutor(2) as ex:
        sets = list(ex.map(one, [(c, a.hands, a.prep) for c in codes]))
    fresh = [s for s in sets if s["set"] not in a.pilot] or sets
    out = {"sets": sets, "summary": {}}
    print(f"# What a nonbasic land adds over a basic\n\n{len(fresh)} sets" + (f"; {', '.join(a.pilot)} (used to build the method) left out of the means" if a.pilot and fresh is not sets else "")
          + f". {sum(s['games'] for s in sets):,} games in all; {max(s['odd'] for s in sets):.1%} or less of a set's games left out for odd counts.\n")
    print("Win-rate points (SE). In hand and drawn later: per copy seen. Value: per copy in the deck. Keep bound: the most the kept-hand selection could add.\n")
    for g in GROUPS:
        print(f"## Decks of {g}\n\n| land | sets | in the opening hand | drawn later | **value a copy** | SE from sets' spread | sets above 0 | keep bound | today's credit |\n" + "|---" * 9 + "|")
        for k in v.CLASSES:
            rows = [s["groups"][g]["kinds"][k] for s in fresh if k in s["groups"].get(g, {}).get("kinds", {})]
            if not rows:
                continue
            m = {q: mean(rows, q, q2) for q, q2 in (("open", "open_se"), ("drawn", "drawn_se"), ("value", "se"))}
            lands = [r for s in fresh for r in s["lands"] if r["kind"] == k and r["group"] == g and r["iwd"] is not None]
            today = np.average([SEEN * (r["iwd"] - BASIC_IWD) for r in lands], weights=[r["copies"] for r in lands]) if lands else float("nan")
            bound = float(np.mean([r["keep_bound"] for r in rows]))
            out["summary"].setdefault(g, {})[k] = {**m, "sets": len(rows), "keep_bound": bound, "today": float(today)}
            f = lambda t: f"{t[0]:+.2f} ({t[1]:.2f})"  # noqa: E731
            print(f"| {k} | {len(rows)} | {f(m['open'])} | {f(m['drawn'])} | **{m['value'][0]:+.3f} ({m['value'][1]:.3f})** | {m['value'][2]:.3f} | "
                  f"{sum(r['value'] > 0 for r in rows)} | {bound:+.3f} | {today:+.2f} |")
        print()
    print("## Do lands of a kind differ, and does their IWD show it?\n\n| decks | land | lands | mean | SD between lands beyond chance | slope on IWD (SE) |\n" + "|---" * 6 + "|")
    for g in GROUPS[:2]:
        for k in v.CLASSES:
            rows = [r for s in fresh for r in s["lands"] if r["kind"] == k and r["group"] == g]
            if len(rows) < 5:
                continue
            (m, sd), b = spread(rows), slope(rows)
            out["summary"][g].setdefault(k, {}).update(lands=len(rows), land_mean=m, land_sd=sd, iwd_slope=b)
            print(f"| {g} | {k} | {len(rows)} | {m:+.3f} | {sd:.3f} | " + (f"{b[0]:+.3f} ({b[1]:.3f})" if b else "-") + " |")
    print("\n## By set, two colors: value a copy\n\n| set | " + " | ".join(v.CLASSES) + " |\n" + "|---" * (len(v.CLASSES) + 1) + "|")
    for s in sets:
        ks = s["groups"].get(GROUPS[0], {}).get("kinds", {})
        print(f"| {s['set']}{' (pilot)' if s['set'] in a.pilot else ''} | " + " | ".join(f"{ks[k]['value']:+.2f} ({ks[k]['se']:.2f})" if k in ks else "-" for k in v.CLASSES) + " |")
    with open(a.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

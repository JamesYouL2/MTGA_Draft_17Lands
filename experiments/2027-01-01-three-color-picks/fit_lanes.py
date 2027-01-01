"""Real drafts -> how likely a card is to be castable in the drafter's best final deck, by the pool so far (PROTOCOL.md).

    python fit_lanes.py table --src APP --ratings a.json.gz --drafts drafts.json.gz --part 0/4 --set KTK --out tables/KTK-0.json.gz
    python fit_lanes.py fit tables/*.json.gz --out lanes/

table looks at every third pick of each draft: the scores of the decks the pool could become, and whether the best deck of the final pool, as Suggest
Deck ranks them, can cast each card of the pack. fit writes lanes/SET.json, fitted on every OTHER set, with how well it did on the set itself."""

import argparse
import gzip
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "Tools", "Experiments"))
import lanes  # noqa: E402

EVERY = 3
RATES = (0.4, 0.55, 0.7)   # how many average cards each pick to come is worth to a deck
KINDS = ("splash", "three", "more")
THREE = ("KTK", "SNC", "TDM")
BINS = (0.2, 0.4, 0.6, 0.8)
STARTS = [[np.log(0.3), np.log(t), 1.0, d, 2 * d] for t in (0.3, 1.5) for d in (0.5, 5.0)]   # several, for the loss has more than one valley
BOUNDS = [(np.log(0.05), 2), (np.log(0.05), 3), (-20, 20), (-20, 20), (-20, 20)]


def table(a):
    sys.path.insert(0, os.path.abspath(a.src))
    import arms
    import fast
    import lab
    from experiment import applied

    app, start, out = lab.App(a.ratings), time.time(), []
    i, n = map(int, a.part.split("/"))
    with gzip.open(a.drafts, "rt") as f:
        drafts = json.load(f)[i::n]
    with applied(fast.settings("lower charges")), applied(arms.settings(app, arms.WHICH)):
        from src.advisor import deck_value as V

        def decks(cards, fillers):
            return lanes.futures(V.draft_builds([*cards, *V.make_fillers(fillers, app.metrics)], app.metrics))

        for k, d in enumerate(drafts):
            taken = [app.full_names.get(p[2], p[2]) for p in d["picks"]]
            final = decks(app.cards(taken), 0) if len(app.cards(taken)) == len(taken) else None
            if not final:
                continue
            main, splash, _ = max(final, key=lambda x: x[2])
            for at in range(k % EVERY, len(taken), EVERY):
                have = app.cards(taken[: at + 1])
                pack = [c for c in app.cards([app.full_names.get(x, x) for x in d["picks"][at][3]]) if "Land" not in c["types"]]
                if not pack:
                    continue
                row = {"have": len(have), "did": [int(lanes.casts(c, main, splash)) for c in pack], "took": [int(c["name"] == taken[at]) for c in pack], "by": {}}
                for r in RATES:
                    now = decks(have, lanes.fillers(len(have), {"rate": r}))
                    row["by"][str(r)] = [[round(s, 3), lanes.kind(m, c), "".join("01"[lanes.casts(x, m, c)] for x in pack)] for m, c, s in now]
                if all(row["by"].values()):
                    out.append(row)
    with gzip.open(a.out, "wt") as f:
        json.dump({"set": a.set, "drafts": len(drafts), "picks": out}, f)
    print(f"{a.set}: {len(out)} picks of {len(drafts)} drafts, {time.time() - start:.0f}s")


class Rows:
    """The picks of some sets as arrays, for one rate."""

    def __init__(self, picks, rate):
        most = max(len(p["by"][rate]) for p in picks)
        wide = max(len(p["did"]) for p in picks)
        self.score, self.cast = np.full((len(picks), most), -1e6), np.zeros((len(picks), wide, most))
        self.kind = np.zeros((len(picks), most, len(KINDS)))
        self.there, self.did = np.zeros((len(picks), wide), bool), np.zeros((len(picks), wide))
        self.took = np.zeros((len(picks), wide), bool)
        for i, p in enumerate(picks):
            n = len(p["did"])
            self.there[i, :n], self.did[i, :n], self.took[i, :n] = True, p["did"], p["took"]
            for j, (s, k, c) in enumerate(p["by"][rate]):
                self.score[i, j], self.cast[i, :n, j] = s, [x == "1" for x in c]
                if k in KINDS:
                    self.kind[i, j, KINDS.index(k)] = 1
        self.far = np.array([lanes.left(p["have"]) for p in picks])[:, None]
        self.did, self.took = self.did[self.there], self.took[self.there]

    def chance(self, x):
        """Of every card of every pack. x: log end, log start, and the depth of each kind."""
        s = self.score + self.far * (self.kind @ np.asarray(x[2:]))
        w = np.exp((s - s.max(1, keepdims=True)) / (np.exp(x[0]) + np.exp(x[1]) * self.far))
        return np.einsum("ij,ikj->ik", w / w.sum(1, keepdims=True), self.cast)[self.there]


def loss(p, did):
    p = np.clip(p, 0.01, 0.99)
    return float(-(did * np.log(p) + (1 - did) * np.log(1 - p)).mean())


def fitted(picks):
    from scipy.optimize import minimize

    best = None
    for r in RATES:
        rows = Rows(picks, str(r))
        got = min((minimize(lambda x: loss(rows.chance(x), rows.did), x0, method="L-BFGS-B", bounds=BOUNDS) for x0 in STARTS), key=lambda g: g.fun)
        if best is None or got.fun < best[0]:
            best = float(got.fun), r, got.x
    _, rate, x = best
    return {"rate": rate, "end": round(float(np.exp(x[0])), 4), "start": round(float(np.exp(x[1])), 4),
            "depth": {k: round(float(v), 3) for k, v in zip(KINDS, x[2:])}}


def tried(picks, f):
    """How well a fit does on picks it hasn't seen: its loss, that of saying the average, and [said, happened, picks] by what it says."""
    rows = Rows(picks, str(f["rate"]))
    p = rows.chance([np.log(f["end"]), np.log(f["start"]), *(f["depth"][k] for k in KINDS)])
    at = np.digitize(p, BINS)
    bins = lambda some: [[float(p[some & (at == b)].sum()), float(rows.did[some & (at == b)].sum()), int((some & (at == b)).sum())]  # noqa: E731
                         for b in range(len(BINS) + 1)]
    return {"loss": loss(p, rows.did), "average": loss(np.full(len(p), rows.did.mean()), rows.did), "picks": len(picks),
            "bins": bins(rows.took | True), "taken": bins(rows.took)}


def one(job):
    name, others, own = job
    f = fitted(others)
    return name, {**f, "tried": tried(own, f)}


def fit(a):
    sets = {}
    for path in a.tables:
        with gzip.open(path, "rt") as f:
            t = json.load(f)
        sets.setdefault(t["set"], []).extend(t["picks"])
    os.makedirs(a.out, exist_ok=True)
    jobs = [(s, [p for o in sets if o != s for p in sets[o]], sets[s]) for s in sorted(sets)]
    with ProcessPoolExecutor(a.jobs) as pool:
        done = dict(pool.map(one, jobs))
    for s, f in done.items():
        with open(os.path.join(a.out, f"{s}.json"), "w", encoding="utf-8") as h:
            json.dump(f, h, indent=1)
    print("| set | rate | end | start | splash | three | more | loss | of the average |\n|---|---|---|---|---|---|---|---|---|")
    for s, f in done.items():
        print(f"| {s} | {f['rate']} | {f['end']} | {f['start']} | " + " | ".join(str(f["depth"][k]) for k in KINDS)
              + f" | {f['tried']['loss']:.3f} | {f['tried']['average']:.3f} |")
    for name, some in (("KTK, SNC, TDM", [s for s in done if s in THREE]), ("the others", [s for s in done if s not in THREE])):
        for what in ("bins", "taken"):
            b = np.array([done[s]["tried"][what] for s in some]).sum(0) if some else []
            print(f"\n{name}, {'every card' if what == 'bins' else 'the card taken'}, said and happened: "
                  + ", ".join(f"{x / n:.2f} {y / n:.2f} ({int(n)})" for x, y, n in b if n))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="do", required=True)
    t = sub.add_parser("table")
    for k in ("--src", "--ratings", "--drafts", "--set", "--out"):
        t.add_argument(k, required=True)
    t.add_argument("--part", default="0/1")
    f = sub.add_parser("fit")
    f.add_argument("tables", nargs="+")
    f.add_argument("--out", required=True)
    f.add_argument("--jobs", type=int, default=4)
    a = ap.parse_args()
    (table if a.do == "table" else fit)(a)


if __name__ == "__main__":
    main()

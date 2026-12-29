"""Does the advisor go against the grain as strong players do? python advisor.py SET dataset.json.gz SET.npz out.json scans...

The scans (blind spots, run 52431767453) hold the advisor's top card on the packs and pools of 300 strong drafts, picks 1-9.
Same model, thresholds and kinds as mistakes.py. No win rates are read.
"""

import json
import sys

import numpy as np

from mistakes import C, KINDS, M, ODD, SURE, TRAIN, fitted


def main(s, dataset, path, dest, scans):
    d = C.load(path, dataset)
    names = {n: i for i, n in enumerate(d["names"])}
    front = {}
    for n, i in names.items():
        front.setdefault(n.split(" // ")[0], i)
    look = lambda n: names.get(n, front.get(n.split(" // ")[0], 0))  # noqa: E731
    by = {}
    for p in scans:
        for r in json.load(open(p))["rows"]:
            by.setdefault(r[0], []).append(((r[1] - 1) * 15 + r[2] - 1, look(r[3]), look(r[4])))
    strong = np.flatnonzero(d["ok"] & d["strong"])
    flat = d["picks"].reshape(-1, 45)
    top = {}
    for rs in by.values():
        ok = strong
        for w, t, _ in rs:
            ok = ok[flat[ok, w] == t] if t else ok
        if len(ok) == 1:
            top.update({(int(ok[0]), w): a for w, _, a in rs if a})
    n, land, count, picks = len(d["names"]), d["land"], {}, 0
    for h in (0, 1):
        train = np.random.default_rng(h).permutation(strong[d["half"][strong] != h])[:TRAIN]
        at = np.array(sorted({i for i, _ in top if d["half"][i] == h}))
        b = fitted(n, d, train, dest, s, h)
        S = M.spots(d, at)
        p = M.score(b, n, S)
        pk, t, _, inside, _, _, where, who = S
        q = d["q"][h]
        for i in range(len(t)):
            adv = top.get((int(who[i]), int(where[i])))
            if adv is None or not (pk[i] == adv).any():
                continue
            picks += 1
            a = pk[i, p[i].argmax()]
            pa = p[i][pk[i] == a].sum()
            count["usual card clear"] = count.get("usual card clear", 0) + (pa >= SURE)
            for side, c in (("advisor", adv), ("player", t[i])):
                if pa < SURE or c == a or p[i][pk[i] == c].sum() > ODD:
                    continue
                ina = inside[i, p[i].argmax()] or not d["col"][a].any()
                inc = inside[i, (pk[i] == c).argmax()] or not d["col"][c].any()
                gap = q[c] - q[a]
                k = (0 if land[c] and not land[a] else 1 if land[a] and not land[c] else 2 if where[i] and ina and not inc else
                     3 if where[i] and inc and not ina else 4 if d["rare"][c] > d["rare"][a] and gap < 0 else 5 if gap <= -1 else 6 if gap < 1 else 7)
                stage = "P1" if where[i] < 15 else "P2" if where[i] < 30 else "P3"
                for key in (f"{side}: all", f"{side}: {KINDS[k]}", f"{side}: all, {stage}", f"{side}: {KINDS[k]}, {stage}"):
                    count[key] = count.get(key, 0) + 1
                count[f"{side}: gap"] = count.get(f"{side}: gap", 0) + (float(gap) if not land[c] and not land[a] else 0)
    drafts = len({i for i, _ in top})
    json.dump({"drafts": drafts, "picks": picks, "count": {k: float(v) / drafts for k, v in count.items()}}, open(dest, "w"))
    print(s, drafts, picks)


if __name__ == "__main__":
    main(*sys.argv[1:5], sys.argv[5:])

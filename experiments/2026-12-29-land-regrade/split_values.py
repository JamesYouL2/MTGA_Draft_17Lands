"""Each land's worth in each half of a set's games. python split_values.py SET HANDS_DIR PREP_DIR OUT"""
import hashlib, json, os, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "Tools", "Experiments")]
import land_value
from ratings import half

def estimate(y, open_x, draw_x, deck, hand, draw, draft):
    """land_value.estimate, with a copy drawn later only if it wasn't opened."""
    n = open_x.shape[1]; b, cov = land_value.v.ols(np.hstack([open_x, draw_x]), y, draft)
    po, pd = hand.sum(0) / deck.sum(0), draw.sum(0) / deck.sum(0); p = np.concatenate([po, pd / (1 - po)]); out = []
    for k in range(n):
        w = np.zeros(2 * n); w[[k, n + k]] = p[[k, n + k]]
        out.append({"value": 100 * float(w @ b), "se": 100 * float(np.sqrt(w @ cov @ w)), "p_open": float(po[k]), "copies": int(deck[:, k].sum())})
    return out

def main(s, hands, prep, out):
    land_value.estimate = estimate
    z = np.load(os.path.join(prep, f"prep-{s}", s, "decks.npz")); ids = np.unique(z["draft"])
    side = {int.from_bytes(hashlib.blake2b(str(i).encode(), digest_size=7).digest(), "big"): half(str(i)) for i in ids}
    d = dict(np.load(os.path.join(hands, s + ".npz"))); h = np.array([side.get(int(x), 0) for x in d["draft"]]); res = {"unknown": float((h == 0).mean())}
    for k in (1, 2):
        with tempfile.TemporaryDirectory() as t:
            np.savez(os.path.join(t, s + ".npz"), **{n: (a if n == "names" else a[h == k]) for n, a in d.items()})
            os.makedirs(os.path.join(t, "p", s, s)); os.symlink(os.path.abspath(os.path.join(prep, f"prep-{s}", s, f"ratings_{'ab'[k - 1]}.json.gz")), os.path.join(t, "p", s, s, "ratings_a.json.gz"))
            res[str(k)] = [r for r in land_value.one((s, t, os.path.join(t, "p")))["lands"] if r["group"] == "two colors"]
    json.dump(res, open(out, "w")); print(s, f"{res['unknown']:.1%} of games in neither half,", len(res["1"]), len(res["2"]), "lands", flush=True)
main(*sys.argv[1:])

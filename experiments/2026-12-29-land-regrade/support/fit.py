"""Fit a set's graders on each half of its games once, and keep them. python fit.py SET"""
import gzip, json, os, pickle, sys
W = os.path.expanduser("~/.cache/standout/wt"); s = sys.argv[1]; P = os.path.expanduser(f"~/.cache/standout/dl/prep-{s}/{s}")
sys.path.insert(0, W + "/experiments/2026-12-29-lean-and-rarity")
import numpy as np
import lean_read
from arms_kinds import kinds
cards = list(json.load(gzip.open(f"{P}/ratings_a.json.gz"))["card_ratings"].values())
for c in cards:
    for n in (c["name"].split(" // ")[0], c["name"]): lean_read.KIND_OF.setdefault(n, kinds(c))
D = lean_read.set_read.Decks(f"{P}/decks.npz"); out = {"card_names": D.card_names, "fact_names": D.names}
for kind in ("facts", "names"):
    v = lean_read.View(D, kind); k = v.X.shape[1]; o = out[kind] = {}
    for h in (1, 2):
        r = v.penalty(D, h)
        for tag, players in (("full", True), ("bare", False)):
            b, V, p = D.fit(h, v.X, r, players=players); o[tag, h] = (b[:k], V, p)
    o.update(mu=v.mu, sd=v.sd, pairs=getattr(v, "pairs", []), cols=getattr(v, "cols", None), K=getattr(v, "K", None))
    del v
pickle.dump(out, open(os.path.expanduser(f"~/.cache/headroom/fit/{s}.pkl"), "wb")); print(s, len(D.half), flush=True)

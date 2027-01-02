"""The packs of 150 other drafts of each set, as the players saw them: python make_packs.py NPZ_DIR OUT_DIR. Drawn by a fixed seed from those that are whole."""
import os
import sys

import numpy as np

for s in sorted(os.listdir(sys.argv[1])):
    with np.load(os.path.join(sys.argv[1], s, f"{s}.npz"), allow_pickle=True) as z:
        names, packs = [str(x) for x in z["names"]], z["packs"]
    size = int(((packs > 0).any(3).mean((0, 1)) > 0.5).sum())   # picks a pack
    whole = np.flatnonzero((packs[:, 1:, :size] > 0).any(3).all((1, 2)))   # packs 2 and 3: TLA and TMT lack the first pack
    some = np.sort(np.random.default_rng(0).choice(whole, 150, False))
    np.savez_compressed(os.path.join(sys.argv[2], f"{s}.npz"), names=np.array(names), packs=packs[some])
    print(s, size, len(whole), "of", len(packs), [int((packs[some][:, 0, k] > 0).sum(1).mean()) for k in (1, 7, 12)])

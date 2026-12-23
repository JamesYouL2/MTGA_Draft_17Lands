"""One head's replays and drafts (the composition run's sim_replay.py), reading the
values to the deck that an earlier head on this machine already worked out.

    python shared_replay.py --values v.pkl --src COPY --drafts ... (sim_replay.py's options)

A card's value to the deck depends on the pool, the pack, the ratings and
deck_value.py, not on the rest of the advisor. So heads with the same
deck_value.py and deck builder get the same values for the same pool and pack.
They are most of the running time. The file is used only by copies whose
advisor code apart from engine.py is byte for byte the same, on the same ratings.
Every CHECK_EVERY-th value read from it is worked out again and must be equal.
"""

import argparse
import hashlib
import os
import pickle
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-22-composition-confirm"))
import sim_replay  # noqa: E402

CHECK_EVERY = 50


def fingerprint(src, dataset):
    """Hash of everything a value depends on besides the pool and the pack."""
    h = hashlib.sha256()
    paths = [dataset]
    for folder, _, names in os.walk(os.path.join(src, "src")):
        paths += [os.path.join(folder, n) for n in names if n.endswith(".py")]
    for p in sorted(paths):
        name = os.path.relpath(p, src) if p != dataset else "ratings"
        if name == os.path.join("src", "advisor", "engine.py"):
            continue
        with open(p, "rb") as f:
            h.update(name.encode() + b"\0" + hashlib.sha256(f.read()).digest())
    return h.hexdigest()


class Values:
    def __init__(self, compute, known):
        self.compute, self.known, self.read, self.made = compute, known, 0, 0

    def __call__(self, pack, pool, metrics):
        key = tuple(tuple((c["name"], c.get("count", 1)) for c in x) for x in (pool, pack))
        if key not in self.known:
            self.made += 1
            self.known[key] = self.compute(pack, pool, metrics)
        else:
            self.read += 1
            if self.read % CHECK_EVERY == 0 and self.compute(pack, pool, metrics) != self.known[key]:
                raise SystemExit("a shared deck value differs from this head's own")
        return dict(self.known[key])


def main(argv=None):
    ap = argparse.ArgumentParser(add_help=False)
    ap.add_argument("--values", required=True)
    ap.add_argument("--src", required=True)
    ap.add_argument("--dataset", required=True)
    args, rest = ap.parse_known_args(argv)
    sys.path.insert(0, os.path.abspath(args.src))
    from src.advisor import engine

    mark = fingerprint(args.src, args.dataset)
    store = {}
    if os.path.exists(args.values):
        with open(args.values, "rb") as f:
            store = pickle.load(f)
    values = engine.marginal_values = Values(engine.marginal_values, store.setdefault(mark, {}))
    sim_replay.main(["--src", args.src, "--dataset", args.dataset, *rest])
    with open(args.values + ".tmp", "wb") as f:
        pickle.dump(store, f)
    os.replace(args.values + ".tmp", args.values)
    print(f"  deck values: {values.made} worked out, {values.read} shared")


if __name__ == "__main__":
    main()

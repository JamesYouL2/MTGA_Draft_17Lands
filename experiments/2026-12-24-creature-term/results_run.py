"""The game-result check's scripts (../2026-12-23-headroom-results) for these heads.

    python results_run.py changes --sims sims/ --set HOB --prep prep/HOB --src APP --out changes/HOB.npz
    python results_run.py fit --set HOB --facts ... --results ... --changes ... --judges C.json D.json --out fit/HOB.json
"""

import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-23-headroom-results"))
import changes  # noqa: E402

HEADS = ("roles", "creatures", "gihwr-only")
changes.HEADS = HEADS  # before results_fit reads it


def decks(folder, code, head):
    """changes.decks for this run's file names, whose part numbers can have two digits."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "**", f"{code}-{head}-*.json"), recursive=True)):
        if not re.fullmatch(rf"{code}-{head}-\d+\.json", os.path.basename(path)):
            continue
        with open(path, encoding="utf-8") as f:
            for d in json.load(f)["drafts"]:
                sim = d["sim"]
                if sim:
                    ok = (sim.get("full") or {}).get("entry")
                    out[d["id"]] = (changes.named(sim["cards"]), sim["pool_size"]) if ok else None
    return out


changes.decks = decks


def main(argv):
    if argv[0] == "changes":
        return changes.main(argv[1:])
    import results_fit

    return results_fit.main(argv[1:])


if __name__ == "__main__":
    main(sys.argv[1:])

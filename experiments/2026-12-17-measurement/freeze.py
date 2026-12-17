"""Fit and save the frozen judges C, C+ and D on the Phase 1 decks (NOTES.md, step 1).

    python freeze.py FEATURES --drafts PREP --report reports/report.json --out frozen/

FEATURES holds run 50149580802's deck facts (feat-SET/SET.npz), PREP its rating
halves and wire1 drafts. The fits are those of regrade.py (M3): every deck,
clean ratings, controls for set, play or draw and player; D starts from model
A's controls and runs the median of its S1 rounds. Each judge's file records
where it came from and how it validated.
"""

import argparse
import json
import os
from datetime import date

import numpy as np

from fold_fit import LGB_PARAMS
from frozen import BLOCKS, controls, fit_boost, fit_linear, ids_digest
from meas_data import Decks, newton

PROVENANCE = {
    "protocol": "experiments/2026-12-17-measurement/PROTOCOL.md",
    "features_run": "50149580802",
    "deck_sample": {"salt": "meas1", "decks_a_set": 60000, "sampler": "sample_games.py",
                    "left_out": "the 3,000 wire1 simulation drafts a set (run 47858854299's drafts.json.gz)"},
    "ratings": {"prep_run": "47858854299", "fold_salt": "p3fold",
                "rule": "each deck's facts on the other half's ratings (half by draft ID)"},
    "app": "bb9b8bf82cdff58ec449825e0feec1068041958b (4.36)",
    "colors": "the deck score uses 17Lands' registered main and splash colors",
    "controls": "set, on the play, player win-rate bucket, experience bucket, rank",
}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("features")
    ap.add_argument("--drafts", required=True)
    ap.add_argument("--report", required=True, help="report.py's JSON, for validation and D's rounds")
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    with open(args.report, encoding="utf-8") as f:
        report = json.load(f)

    D = Decks(args.features, args.drafts)
    ctrl = controls(D)
    training = {"decks": int(D.n), "games": float(D.games.sum()), "sets": D.sets,
                "ids_sha256": ids_digest(D.id)}
    # Model A's controls part, for D's starting point (as regrade.py and fit.py do).
    A = np.hstack([D.block("score")[D.c_deck], ctrl])
    beta_a, _ = newton(A, D.c_wins, D.c_games)
    offset = ctrl @ beta_a[1:]
    os.makedirs(args.out, exist_ok=True)
    for name, (kind, blocks) in BLOCKS.items():
        if kind == "linear":
            spec, _ = fit_linear(D, name, blocks, ctrl)
        else:
            rounds = int(np.median(report["models"]["D"]["rounds"]))
            spec = fit_boost(D, name, blocks, rounds, offset, LGB_PARAMS)
        m = report["models"].get(name, {})
        pair = report["pairs"].get(f"{name} - B") or report["pairs"].get(f"{name} - C")
        spec["provenance"] = dict(PROVENANCE, training=training, frozen=str(date.today()), validation={
            "s1_gain_over_controls": m.get("s1_gain"), "s2_gain_over_controls": m.get("s2_gain"),
            "s1_calibration_slope": m.get("s1_slope"), "s2_calibration_slope": m.get("s2_slope"),
            "vs": pair, "units": "log loss per game; gains negative = better",
        })
        path = os.path.join(args.out, f"{name}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(spec, f)
        print(f"{name}: {len(spec['columns'])} columns, c0 {spec['c0']:+.4f} -> {path}", flush=True)


if __name__ == "__main__":
    main()

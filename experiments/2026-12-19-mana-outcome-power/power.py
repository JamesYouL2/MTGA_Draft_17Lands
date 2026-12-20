"""The smallest win-rate gain an outcome check of the protected land search could show.

    python power.py --spread OUT --gains ../2026-12-19-mana-allocation-guarded/reports/guarded.json

The check: regress a game's result on how far the deck's lands fall short of the
search's (same spells, same pool), with set, player and spell controls. The slope
times what the search adds to the app's decks is the gain. Its standard error
needs only the spread of the shortfall left after the controls, so no result of
that regression is known here.
"""

import argparse
import glob
import json
import os

import numpy as np

WIN_RATE, GAMES_A_DECK = 0.5531, 4.51  # 2026-12-17-measurement, 1.07 million decks
READINGS = ("cast_t3", "payable")
INDEX = {"cast_t3": 1, "payable": 5}
FACTS = ("creatures", "removal", "early", "heavy", "cmc1", "cmc2", "cmc3", "cmc4", "cmc5", "cmc6",
         "cmc_mean", "q_mean", "q_sd", "fixing_spells", "n_colors", "off2_spells", "off2_pips",
         "cheap_double", "max_pips", "pips_top2", "lands")
POWER, STRICT = 2.8, 3.84  # SEs: 80% of tries past 1.96 SEs; 80% of tries past 3 SEs
BOOT = 400


def load(root):
    rows = []
    for path in sorted(glob.glob(os.path.join(root, "*.json"))):
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        for r in d["rows"]:
            rows.append(r | {"set": d["set"]})
        n = {g: sum(r["group"] == g for r in d["rows"]) for g in ("multi", "two")}
        for r in rows[-len(d["rows"]):]:
            g = r["group"]
            # Games this row stands for: the dump's decks of its group, spread over the sample
            r["games"] = d["decks in dump"] * d["count"][g] / d["count"]["all"] * GAMES_A_DECK / n[g]
    return rows


def controls(rows, group_set):
    """Set (by group), player buckets and spell facts, no land fact but the land count."""
    cols = [np.array([(r["set"], r["group"]) == k for r in rows], float) for k in group_set]
    for key in ("skill", "experience", "rank"):
        values = [str(r[key]) for r in rows]
        for v in sorted(set(values))[1:]:
            if values.count(v) >= 10:
                cols.append(np.array([x == v for x in values], float))
    cols += [np.array([float(r["facts"][k]) for r in rows]) for k in FACTS]
    cols.append(np.array([r["judge"] for r in rows], float))
    return np.column_stack(cols)


def left_over(x, X, w):
    """x minus its weighted fit on X."""
    s = np.sqrt(w)[:, None]
    b, *_ = np.linalg.lstsq(X * s, x * s, rcond=None)
    return x - X @ b


def spread(rows, i):
    """Weighted variance of the shortfall: raw within set, and after controls. The
    product of two seeds' readings leaves the simulator's noise out."""
    w = np.array([r["games"] for r in rows])
    x = np.array([[r["M3"][k][i] - r["human"][k][i] for k in (0, 1)] for r in rows])
    keys = sorted({(r["set"], r["group"]) for r in rows})
    S = np.column_stack([np.array([(r["set"], r["group"]) == k for r in rows], float) for k in keys])
    X = controls(rows, keys)
    out = {"mean": float((w @ x.mean(axis=1)) / w.sum()), "games": float(w.sum())}
    for name, A in (("raw", S), ("left", X)):
        e = left_over(x, A, w)
        lost = len(rows) / (len(rows) - np.linalg.matrix_rank(A))
        out[name] = float((w * e[:, 0] * e[:, 1]).sum() / w.sum() * lost)
        if name == "left":
            out["seed_noise"] = float((w * (e[:, 0] - e[:, 1]) ** 2).sum() / w.sum() / 2 * lost)
    return out


def se_slope(s):
    """Win-rate points a point of shortfall: the SE of the slope."""
    return 100 * (WIN_RATE * (1 - WIN_RATE) / (s["games"] * s["left"])) ** 0.5


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--spread", required=True)
    ap.add_argument("--gains", required=True)
    ap.add_argument("--json", required=True)
    args = ap.parse_args(argv)
    rows = load(args.spread)
    with open(args.gains, encoding="utf-8") as f:
        gains = json.load(f)["read"]
    print("# The smallest gain an outcome check could show\n")
    print(f"{len(rows)} drafters' decks measured, {len({r['set'] for r in rows})} sets.\n")
    print("| decks | reading | the search adds to the app's decks | drafters fall short by | spread (SD) | "
          "spread after controls | games | SE of the gain | smallest gain, 2 SEs | 3 SEs |")
    print("|---|---|---|---|---|---|---|---|---|---|")
    out, rng = {}, np.random.default_rng(1)
    for group, title in (("multi", "3+ colors"), ("two", "two colors")):
        rs = [r for r in rows if r["group"] == group]
        for k in READINGS:
            s = spread(rs, INDEX[k])
            gain = gains[f"{group} M3-M0"][k][0]
            se = se_slope(s) * gain
            boot = []
            for _ in range(BOOT):
                # Decks drawn again within each set
                by = {}
                for r in rs:
                    by.setdefault(r["set"], []).append(r)
                again = [v[j] for v in by.values() for j in rng.integers(len(v), size=len(v))]
                boot.append(se_slope(spread(again, INDEX[k])) * gain)
            s |= {"adds": gain, "se_gain": se, "detect": POWER * se, "detect_3se": STRICT * se,
                  "detect_range": [float(POWER * q) for q in np.percentile(boot, [2.5, 97.5])],
                  "games_for_0.1": s["games"] * (POWER * se / 0.1) ** 2}
            out[f"{group} {k}"] = s
            print(f"| {title} | {k} | {gain:+.2f} | {s['mean']:.2f} | {s['raw'] ** .5:.2f} | {s['left'] ** .5:.2f} | "
                  f"{s['games'] / 1e6:.2f}M | {se:.4f} | **{POWER * se:.3f}** "
                  f"({s['detect_range'][0]:.3f} to {s['detect_range'][1]:.3f}) | {STRICT * se:.3f} |")
    print("\n## Decks needed, three or more colors\n")
    print("| smallest gain | " + " | ".join(f"{k}: decks (games)" for k in READINGS) + " |\n|---|" + "---|" * len(READINGS))
    for target in (0.05, 0.1, 0.2, 0.3, 0.5):
        cells = []
        for k in READINGS:
            s = out[f"multi {k}"]
            g = s["games"] * (s["detect"] / target) ** 2
            cells.append(f"{g / GAMES_A_DECK:,.0f} ({g / 1e6:.2f}M)" + (" more than exist" if g > s["games"] else ""))
        print(f"| {target} | " + " | ".join(cells) + " |")
    print("\nA gain is detected if it clears the bar 80% of the time.")
    with open(args.json, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)


if __name__ == "__main__":
    main()

# Are the draft advisor's power and composition bonuses still needed? Results

**Verdict: void. Nothing is ported, and both bonuses stay for now.** The power
check failed on rank regret: win rate alone, known worse, read only +1.3 SE
worse, and the protocol asks for 2.

Run 50728189719: 19 sets, 9,425 graded drafts, on 4.37. The R0 checks passed.
Tables: [reports/report.md](reports/report.md).

## Readings, head minus 4.37 (they decide nothing)

Win-rate points (SE).

| head | deck score | C | C+ | D | rank regret | would pass the rules |
|---|---|---|---|---|---|---|
| neither | -0.023 (0.010) | -0.038 (0.014) | -0.087 (0.015) | -0.056 (0.017) | -1.0 SE | no |
| no-composition | +0.051 (0.007) | +0.014 (0.009) | -0.045 (0.010) | +0.010 (0.011) | -0.5 SE | yes |
| no-power | -0.079 (0.010) | -0.045 (0.013) | -0.035 (0.014) | -0.077 (0.016) | -1.3 SE | no (also worse in FIN) |
| gihwr-only | -1.438 (0.023) | -1.472 (0.027) | -2.039 (0.029) | -0.889 (0.034) | +1.3 SE | (power check) |

## Why the check failed

Rank regret is noisy at 500 drafts a set. The same head read +0.082 (0.021) in
the off-color run and +0.029 (0.022) here. If the true effect is near their
average, about +0.055, a run this size clears 2 SE only about 7 times in 10.
The deck judges have plenty of power (over 50 SE).

## What it suggests

- **The power bonus still earns its place.** Every judge rates the decks lower
  without it.
- **The composition multipliers are the candidate for removal.** The deck score
  judge likes the decks better without them, and C and D don't differ. C+,
  which values creatures and removal directly, reads 0.045 lower (4.7 SE); the
  decks have 0.02 fewer creatures and 0.04 fewer removal spells.

These readings picked the candidate, so they can't also confirm it. The next
step is a fresh run with no-composition as its only candidate and 1,000 drafts
a set. That should put the power check near 3.6 SE. It needs its own
registration.

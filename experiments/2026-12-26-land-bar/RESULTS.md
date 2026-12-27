# Results: the bar for a strong land stays at 0.20 (2026-12-27)

[Run 52040380758](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/52040380758), 18,867 drafts in 19 sets.
Full tables: [`reports/report.md`](reports/report.md). Win-rate points against the bar of 0.20 (SE). The two
deciding judges are the deck score and C, each plus pair fit and the measured value of the deck's lands:

| bar | deck score | C | spells given up (deck score alone) | duals per deck | sets clearly worse | verdict |
|---|---|---|---|---|---|---|
| 0.05 | -0.009 (0.004) | -0.009 (0.005) | -0.059 | +0.10 | FIN | fails |
| 0.10 | +0.002 (0.003) | +0.003 (0.004) | -0.035 | +0.06 | FIN | fails |
| 0.15 | +0.001 (0.002) | +0.001 (0.003) | -0.017 | +0.03 | FIN | fails |
| **0.20** | 0 | 0 | 0 | 0 | | **stays** |
| 0.30 | -0.004 (0.003) | -0.001 (0.003) | +0.027 | -0.05 | none | not surely better |

The checks passed: same drafts in every head, base and 0.10 repeated exactly without shared values, and overall win
rate alone lost by 2.2 points (over 100 SEs), so the judges can tell. Rank regret didn't move for any bar.

## Decision, by the registered rule

No bar is surely better than 0.20, so it stays. None is surely worse on average either (0.05 comes closest, at 2.3
and 1.9 SEs), so between 0.05 and 0.30 **the exact bar hardly matters**: the largest difference is 0.009 points.

## What it does

- **A lower bar trades spells for lands at an even rate.** At 0.10, lands gain what spells lose. At 0.05 the trade
  starts to lose.
- **Few picks change:** the top card in 0.5% (0.15) to 1.4% (0.05) of the drafters' packs.
- **The three lower bars are clearly worse in FIN**: -0.20, -0.17 and -0.12 on the deck score, and 0.30 gains +0.10
  there. LTR leans the other way (+0.05 at 0.05, -0.04 at 0.30). With 19 sets and four bars, a bar per set is not
  worth fitting to these.

## Limits

- Models grade the decks; these are not game results.
- Land values and IWD share half of the games, and the lands' values have errors of their own.

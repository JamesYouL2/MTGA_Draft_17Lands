# Results: count only strong lands, and leave the weight at 1 (2026-12-26)

[Run 51993264805](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/51993264805), 18,845 drafts in 19 sets.
Full tables: [`reports/report.md`](reports/report.md). Win-rate points against today's advisor (SE). The two
deciding judges are the deck score and C, each plus pair fit and the measured value of the deck's lands:

| head | deck score | C | spells given up (deck score alone) | sets clearly worse | verdict |
|---|---|---|---|---|---|
| **strong** (only what a land adds beyond 0.20) | **+0.147 (0.005)** | **+0.149 (0.006)** | -0.10 | none | **port** |
| bonus (every land's points) | +0.130 (0.007) | +0.132 (0.008) | -0.20 | FIN, HOB | fails |
| rating (a land's own score as a spell's) | -0.021 (0.004) | -0.016 (0.005) | -0.02 | EOE, OTJ | fails |
| both | +0.076 (0.008) | +0.082 (0.010) | -0.28 | DFT, FIN, HOB, TMT | fails |
| weight 0.5 | -0.112 (0.010) | -0.185 (0.013) | -0.15 | seven | fails |
| weight 1.5 | -0.001 (0.004) | +0.007 (0.005) | +0.01 | none | not surely better |
| weight 2 | -0.006 (0.005) | +0.010 (0.006) | +0.01 | none | not surely better |

The checks passed: same drafts in every head, base and both repeated exactly without shared values, and overall
win rate alone lost by 2.1 points (105 SEs), so the judges can tell. Rank regret didn't move for any land head.

## Decisions, by the registered rules

1. **Lands: port "strong".** It is the only land head that qualifies, and it also has the highest mean.
2. **Weight: stays at 1.** Neither 1.5 nor 2 is surely better; 0.5 is worse. Lands did not end at "both", so its
   weights don't apply.

## What it does

- **Strong lands move up.** In 40 packs each: Abandoned Air Temple is first in 55% (was 0%), Ba Sing Se 42% (8%),
  Avengers Tower 80% (8%). Festering Gulch, an ordinary land, stays at 5%.
- **Few picks change:** the top card in 1.9% of the drafters' packs. Decks end with 0.10 more duals.
- **The gain sits in sets with strong lands:** LTR +0.62, MSH +0.58, TDM +0.30, NEO +0.28, TLA +0.27. It is
  about zero in DFT, DMU, DSK, HOB, KTK and TMT.
- **Paying for ordinary duals doesn't help.** "bonus" picks up more land value (+0.37 against +0.26) but gives
  up twice as much in spells.

## Port

`feat/strong-lands`, on top of `feat/deck-value-average-slots`. Same points as the measured head for every land of
19 sets in every color pair, and the same picks and decks in 27 simulated drafts. On 4.40 picks and best decks are
the same too; only the list of alternatives differs (4.40 shows at most five).

## Limits

- Models grade the decks; these are not game results.
- A land's measured value and its IWD share half of the games, so the gain may be a little overstated.
- Not tested on a set's first days. An unrated land gets its kind's average, which is close to nothing here.

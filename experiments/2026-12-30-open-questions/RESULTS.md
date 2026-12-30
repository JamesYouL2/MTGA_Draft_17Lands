# Recency and open questions 2 to 6: results (run 52832718391, 2026-12-30)

[The run](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/52832718391): 19 sets, 500 new drafts each, every check passed.
The questions and rules are in [PROTOCOL.md](PROTOCOL.md), all tables in [reports/report.md](reports/report.md).

Points of game win rate (SE), mean of 19 sets. Luck and names decide.

| question | arm | luck | names | facts | verdict |
|---|---|---|---|---|---|
| Recency | without it | +0.006 (0.014) | +0.013 (0.013) | -0.004 (0.011) | **can go** |
| 2. The pair's win rate in a card's own score | without it | -0.068 (0.015) | -0.091 (0.019) | -0.082 (0.020) | **keep** |
| 6. Standout bonus | without it | -0.005 (0.016) | +0.022 (0.019) | +0.022 (0.023) | **can go** |
| Those three together | without them | -0.060 (0.018) | -0.071 (0.017) | -0.079 (0.017) | keep |
| 3. Fit to the pair | what it adds with strong lands in | +0.270 (0.058) | +0.317 (0.054) | +0.353 (0.052) | **earns its place** |
| 3. Strong lands | what they add with fit in | +0.102 (0.037) | +0.138 (0.040) | +0.092 (0.039) | **earn their place** |
| 4. Color and rarity | half strength | +0.207 (0.061) | +0.276 (0.042) | +0.024 (0.039) | **passes** |
| 4. Color and rarity | full strength | +0.148 (0.107) | +0.354 (0.068) | -0.150 (0.075) | fails on luck |
| 5. The pair's own strength | counted extra (+0.55) | -1.396 (0.275) | -1.266 (0.223) | -0.821 (0.206) | **no** |
| 5. The pair's own strength | as players' decks say (-0.25) | -2.430 (0.267) | -1.713 (0.255) | -2.079 (0.214) | **no** |

## What to make of it

- **Removals.** The three together fail because of the pair's win rate. Recency and standout each pass alone, but weren't tested with only
  the two of them out.
- **Standout read differently before.** The [2026-12-29 run](../2026-12-29-standout/RESULTS.md), on the app without fit, had the bonus worth
  about 0.05 (luck -0.069 (0.028), names -0.045 (0.021) without it). This run has it at about zero. Fit may now cover what it did, or it is
  noise. Neither run has it worth 0.1. The frozen judges, which don't decide, still prefer it by 0.06 to 0.07.
- **Fit and strong lands add up.** What fit adds is the same with the lands as without: difference +0.002 (0.015) by luck and
  -0.000 (0.014) by names.
- **Half the color and rarity correction gains.** It is above zero in 17 of 19 sets by luck and 18 by names, and passes at 2.24 SEs whichever
  set is left out (checked after the run). Its decks play one blue spell fewer (5.9 to 4.9) and more red, green and gold cards.
  Without the player controls, names has it at +0.130 (0.046). Facts, which can't see colors or rarity, has it at zero.
- **It is the third try at this idea.** The full correction failed on luck twice, here and in the
  [combined rating run](../2026-12-29-combined-rating/RESULTS.md) (+0.079 (0.130)). Half and full don't differ clearly. The gain of the one
  that passed is likely a bit overstated.
- **The pair's own strength.** Both ways of counting it lose a lot. In players' decks, stronger pairs won a little less than their cards say,
  but drafting by that gives up far more in cards: deck score 6.8 to 5.6. That arm also pulls against the card's own score, which does count
  the pair's win rate. That may be why it does so badly, but wasn't tested. A few pairs with little data (KTK, TMT) have extreme strengths,
  though it loses in every set.

## Limits

- Everything was tested one change at a time. No arm has half the correction with recency and standout out.
- The correction's amounts come from the other 18 sets, and the drafts are new, but the games that grade them have been used before.

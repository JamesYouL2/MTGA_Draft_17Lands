# Early in a set, both corrections help (2026-12-24)

Run 51651785367, commit 498ff54, app 1242c37 (main with #320, #322, #323 and
#324, all merged since). Rules and data: `PROTOCOL.md`. Full tables:
`reports/report.md`.

**Verdict: shrink, fill and both pass every rule, so both corrections are to be
ported, as separate PRs.** Shrink is a small, steady gain: every set gains on the deck
score judge and 14 of 15 on C. Fill is a large gain, but only on the first day.

## Readings

Correction minus base on the same day's ratings, in win-rate points (SE between
sets), 15 sets with equal weight.

| head | days | deck score | C | C+ | D |
|---|---|---|---|---|---|
| shrink | 1, 2, 3, 7 | +0.079 (0.014) | +0.075 (0.018) | +0.066 (0.018) | +0.058 (0.016) |
| fill | 1, 2 | +0.703 (0.221) | +0.908 (0.228) | +0.966 (0.246) | +0.958 (0.227) |
| both | 1, 2, 3, 7 | +0.435 (0.115) | +0.540 (0.118) | +0.548 (0.127) | +0.547 (0.118) |

- **Checks (R0):** all passed. No deck was left ungraded.
- **Power:** gihwr-only read worse by 12.8 SEs on the deck score and 7.8 on C, so
  the run is valid.
- **Tightest bounds:** the 95% lower bounds of the early gains are +0.050 (deck
  score) and +0.035 (C) for shrink, and +0.229 and +0.420 for fill.
- The readings, intervals and rule 1 were recomputed from the per-set numbers and
  agree with the report. Leaving out any one set keeps every early lower bound
  above 0.

## By day

Deck score; C.

| day | shrink | fill | both |
|---|---|---|---|
| 1 | +0.009; -0.006 | **+1.363; +1.705** | **+1.368; +1.696** |
| 2 | **+0.077; +0.078** | +0.043; +0.111 | +0.138; **+0.213** |
| 3 | **+0.120; +0.110** | +0.022; +0.039 | **+0.132; +0.133** |
| 7 | **+0.112; +0.117** | +0.001; +0.007 | **+0.102; +0.116** |
| 14 | **+0.082; +0.073** | **+0.021**; +0.021 | **+0.095; +0.084** |

Bold: the 95% interval is above 0. Intervals of single days are not corrected for
their number.

**Shrink** does nothing on day 1, when few pair rates are shown yet, and
helps from day 2. It still helps on day 14, by about as much, in all 15 sets on
both judges. So the gain isn't limited to the first days, and this run doesn't
show where it ends.

**Fill** is a day 1 correction. On day 2 its gain can't be told from zero on
either judge (deck score +0.043, 95% interval -0.118 to +0.203; seven sets of 15
gain), so rule 1 passed on day 1's strength. Its size there depends on how little
is rated:

| set | games on day 1 | cards rated | fill, day 1 (deck score; C) |
|---|---|---|---|
| TMT | 4,015 | 14 of 205 | +5.30; +4.58 |
| SNC | 6,826 | 54 of 260 | +3.12; +3.72 |
| EOE | 7,610 | 37 of 306 | +2.95; +4.49 |
| MSH | 9,579 | 61 of 312 | +0.67; +1.15 |
| TLA | 9,868 | 63 of 317 | +1.66; +2.48 |
| TDM | 10,537 | 80 of 280 | +1.66; +1.71 |
| KTK | 11,113 | 87 of 249 | +2.02; +2.18 |
| FRA | 11,907 | 110 of 285 | +1.38; +2.26 |
| LTR | 16,789 | 127 of 259 | -0.00; +0.15 |
| NEO | 17,435 | 135 of 282 | +0.53; +0.73 |
| DMU | 18,268 | 136 of 261 | -0.01; +0.34 |
| DFT | 19,038 | 156 of 279 | +0.21; +0.49 |
| BLB | 20,466 | 155 of 269 | +0.42; +0.52 |
| FDN | 21,962 | 151 of 281 | +0.28; +0.45 |
| OTJ | 26,892 | 192 of 373 | +0.27; +0.32 |

With under 12,000 games and fewer than 40% of cards rated, fill gains 0.7 to 5.3
points. With more, it gains 0 to 0.7. DMU loses from it on day 2 (-0.43; -0.28).

**Together** the two add up: on each day, both reads close to the sum of the
singles.

## What early ratings cost (descriptive)

Base against day 14's base: -4.75 points on the deck score on day 1, -1.33 on day
2, -0.81 on day 3 and -0.25 on day 7. Fill wins back about 30% of day 1's loss.
With shrink, both wins back 10% of day 2's and 16% of day 3's.

## A correction to the protocol

The protocol says a dump's day 2 is about a live day 1. That is too strong. The
app's live data had 1.4 to 2.1 times the dump's games, but the dumps grow 3.1 to
7.6 times from day 1 to day 2. A live day 1 therefore lies between the dump's days
1 and 2, and so does fill's gain on it: probably well above 0 in a set with a slow
start, but smaller than the +1.4 to +1.7 of the table. No rule used that sentence.

## Limits

- These are model estimates of the final decks on later games' ratings, not game
  results.
- Whole-format ratings weren't tested. Shrinkage was removed in 4.32 because it
  wasn't needed there, so a shrink that stays on for the whole format needs a check there.

## What follows

Two PRs, each giving the app the ratings of its measured head or measured again.
Average pick and copies per color group are already in the app's datasets. Open
decisions for the ports:

- **Shrink:** always on, after a check on whole-format ratings (n / (n + 1,000)
  fades by itself as games come in).
- **Fill:** the estimate should feed the advisor, value to the deck and Suggest
  Deck, but not be shown to the user as a 17Lands win rate.

# Does the advisor need corrected ratings early in a set? (registered 2026-12-24)

## Why

Every rule in the advisor was judged on ratings from a whole format. In a set's
first days ratings are noisy, and 17Lands hides the win rate of cards with under
500 copies in hand. The advisor then does two things that may be wrong:

- It uses a card's win rate in the lane's color pair at full weight (after #322),
  however few games are behind it.
- It scores a card with no overall rate at 0, even a strong rare nobody has
  enough games with yet.

## Corrections

Both change the ratings the app reads, so the advisor, value to the deck and
Suggest Deck all see them. The app's code is the same in every head.

| head | change |
|---|---|
| base | none |
| shrink | a pair rate from n copies counts n / (n + 1,000); the rest is the card's overall rate |
| fill | a card with no overall rate gets one from its average pick (ATA) so far: 0.25 × (4.5 − ATA) SDs from the mean |
| both | fill and shrink |
| gihwr-only | overall win rate alone, on day 3 ratings: known worse, power check |

The constants come from DSK, FIN, HOB and SOS (`sizing/`), which are **left out
of the test**. There, the best shrink constant is 900 to 1,450 in every set, and
ATA predicts an unrated card's later win rate with an error of 1.17 SDs on day 1
against 1.43 for the format's mean.

## Data

- **App:** 1242c37 on the fork: main with #309, plus #320, #322, #323 and #324.
  The bonus for on-lane cards is still in.
- **15 sets:** BLB DFT DMU EOE FDN FRA KTK LTR MSH NEO OTJ SNC TDM TLA TMT.
- **Early ratings:** all games in 17Lands' public dump up to day 1, 2, 3, 7 and
  14, where day 1 is the first day with 1,000 games. DMU, NEO and SNC give no
  game time, so their games count on the day of the draft.
- **Live days are thicker.** In the four sizing sets the app's own data had 1.4
  to 2.1 times the dump's games. A dump's day 2 is about a live day 1.
- **Drafts:** 400 a set, numbers 2,257 to 2,656 of the composition run's samples
  (51207799580), used by no earlier run. Their games are left out of all
  ratings. The advisor drafts the packs itself and Suggest Deck builds the deck.
- **Judges:** the deck score, C, C+ and D as frozen, reading ratings from games
  after day 14 only. No early game is in them.

## Readings

Correction minus base on the same day's ratings, paired by draft, equal weight
for each set. All drafts of a set share one draw of early ratings, so more drafts
don't average that noise out. Errors and 95% intervals therefore come from the
spread between the 15 sets (Student's t).

Each head's **early** reading is the mean over days 1, 2, 3 and 7. For fill it is
days 1 and 2, as few cards are unrated later.

## Checks (R0: if one fails, no reading is shown)

- 15 sets, 400 drafts, the same drafts simulated in every cell.
- day 1, both, repeated on 2 drafts in each part, matches exactly.
- At most 2% of a cell's simulated decks are left ungraded.

**Power.** gihwr-only must read worse than base by 3 SEs on the deck score judge
and on C, or the run is void.

## Rules

A head **passes** if all of these hold:

1. Early, the deck score judge and C each gain at least 0.05 points, with the
   95% lower bound above 0.
2. Early, the lower bounds on C+ and D are above −0.05.
3. On day 14, the lower bounds are above −0.05 on the deck score judge and C, and
   above −0.10 on C+ and D.
4. On no single day is the 95% upper bound below 0 on either of the first two.

What follows:

- **Both singles and both pass:** port the two corrections, as separate PRs.
- **Otherwise** a single that passes is ported alone; if both singles do, the one
  that gains more on C early.
- **No single passes:** no change, even if both passes.

A port must give the app the same ratings as the measured head, or be measured
again. Where it goes (the dataset builder or the app) is decided then.

Descriptive only: what early ratings cost (each day's base against day 14's),
deck facts, single days and single sets.

## Known before registering

- The smoke run used HOB, a sizing set, and eight spare drafts (2,981 to 2,988).
- Shrinkage with a similar constant was removed in 4.32 because whole-format
  ratings didn't need it. That test said it didn't cover the first days.

## Limits

- The judges grade the final deck on later games' ratings. These are not game
  results, and a card can be better or worse early than later.
- A few rares stay under 500 copies in the whole dump. The judges can't rate them,
  so taking one because of fill gets no credit.
- The dumps of TLA and TMT have no first picks, so ATA reads a little late there.
- KTK and TMT have only 57,000 and 68,000 games after day 14, so their judges'
  ratings are noisier.
- Rank regret against drafters' picks is not measured. At this size it had too
  little power in the bonus ablation (50728189719).

## Files

`ratings.py`, `cells.sh`, `early_report.py`, `tests/`, `sizing/`, `workflow.yml`
(copied to `.github/workflows/early-ratings.yml`).

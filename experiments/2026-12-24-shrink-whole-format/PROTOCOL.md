# Can the pair-rate shrink stay on for a whole format? (registered 2026-12-24)

## Why

Counting a color-pair win rate from n copies as n / (n + 1,000) gained 0.08 points
on ratings of a set's first two weeks (`../2026-12-24-early-ratings/RESULTS.md`).
It still gained that much on day 14, the last day tested. In 4.32 shrinkage was
taken out because whole-format ratings didn't need it. The simplest port leaves the
shrink on always, so it must do no harm when ratings are at their best.

## Heads

The app is 1242c37, as in the early run. Its advisor is main's of 2026-12-24.

| head | change |
|---|---|
| base | none |
| shrink | a pair rate from n copies counts n / (n + 1,000); the rest is the card's overall rate |
| gihwr-only | overall win rate alone, on base's ratings: known worse, power check |

`shrink` is the early run's own function, applied to the dataset. n is the number
of copies behind the rates the advisor reads.

## Data

- **15 sets**, the early run's: BLB DFT DMU EOE FDN FRA KTK LTR MSH NEO OTJ SNC
  TDM TLA TMT. The four sets that gave the constant are left out.
- **Four folds.** Each set's games are split in four by draft. The judges read one
  quarter and the advisor the other three, in rotation: each draft belongs to one
  rotation. No game is behind both.
- **Two sizes of ratings.** `most` is the three quarters. `quarter` is one of them.
  The live app has 1.4 to 2.1 times the dump's games, so 1.9 to 2.8 times `most`:
  the step from `quarter` to `most` shows where the gain is heading.
- **Drafts:** 960 a set, 240 in each rotation, newly sampled (salt `shrink1`),
  none of them among the composition run's 3,000 (51207799580), which the last
  runs used. Their games are left out of all ratings.
- 17Lands' cutoff of 500 copies holds in the advisor's ratings as counted there.
  The judges' ratings show a card if the whole dump has 500.
- **Judges:** the deck score, C, C+ and D as frozen.

## Reading

shrink minus base on the same ratings, paired by draft, equal weight for each set.
Errors and 95% intervals come from the spread between the 15 sets (Student's t), as
in the early run.

## Checks (R0: if one fails, no reading is shown)

- 15 sets, 960 drafts, the same drafts simulated in every cell.
- `most`, shrink, repeated on 2 drafts in each part, matches exactly.
- At most 2% of a cell's simulated decks are left ungraded.

**Power.** gihwr-only must read worse than base by 3 SEs on the deck score judge
and on C, or the run is void.

## Rules, on `most`

shrink **passes** if both hold:

1. The 95% lower bounds on the deck score judge and on C are above −0.02.
2. The 95% lower bounds on C+ and on D are above −0.05.

The limit in rule 1 is a quarter of the early gain, and tighter than the −0.05 of
the removal runs.

What follows:

- **Passes:** the port leaves the shrink on always.
- **Fails, and a 95% upper bound on the deck score judge or C is below 0:** it does
  harm late. A port needs a cutoff, tested on its own.
- **Fails otherwise:** undecided. No always-on port without a larger run.

Descriptive only: `quarter`, the step from `quarter` to `most`, deck facts, single
sets and rotations.

## Known before registering

- For pair rates with normal noise the best constant doesn't depend on n, so
  little harm is expected. In the sizing sets it fell from 1,350 on day 1 to 800
  on day 14, so 1,000 may be a little too strong late.
- The smoke run used HOB, a sizing set, on eight drafts of the same salt.

## Limits

- The judges grade the final deck on other games' ratings. These are not game
  results.
- One quarter of the games rates the judges' cards, so their readings are noisier.
  In KTK and TMT that is about as many games as the early run's judges had there.
- Games are split at random, so a format that changes over time isn't tested. The
  early run was.

## Files

`folds.py`, `cells.sh`, `shrink_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/shrink-whole-format.yml`), and the early run's `ratings.py` and
`early_report.py`.

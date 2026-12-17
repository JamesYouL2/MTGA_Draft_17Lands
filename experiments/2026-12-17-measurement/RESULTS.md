# How much can game results measure? Results

Run [50149580802](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/50149580802)
at `b712193`, protocol in [PROTOCOL.md](PROTOCOL.md) (committed before the run).
1,071,539 decks and 4.83 million games from 19 sets, 4.51 games a deck. Full
reports: [report.md](reports/report.md) (M0, M2), [budget.md](reports/budget.md)
(M1, M4), [readings.md](reports/readings.md) (M3).

## Verdicts (by the registered rules)

- **M2: C, the linear judge, replaces the second judge.** It qualifies on every
  test; D (LightGBM) qualifies too but doesn't beat C by 2 SEs on held-out sets,
  so the simpler C is chosen.
- **M0: the second judge's own check was contaminated.** Own-half ratings make
  any judge look better by 1.26e-4 a game (21 SEs), more than the second judge's
  claimed edge. On clean ratings it still beats the deck score (1.0e-4, 15 SEs,
  16 of 19 sets), so its earlier readings stand.
- **M3: no earlier verdict is judge-dependent.** No reading changes sign on any
  judge.

## M2, the bake-off

Held-out log loss per game, gain over the controls (set, play or draw, player
buckets and rank), in 1e-4 (SE):

| judge | S1 held-out sets | S2 later weeks | S1 calibration slope |
|---|---|---|---|
| A, deck score | 23.36 (0.29) | 21.58 (0.49) | 0.995 |
| B, second judge | 24.37 (0.30) | 22.88 (0.50) | 0.987 |
| **C, linear** | **30.68 (0.34)** | **30.45 (0.57)** | 0.965 |
| D, LightGBM | 30.51 (0.36) | 32.17 (0.59) | 0.922 |
| C+, C with land facts | 31.71 (0.35) | 31.66 (0.58) | 0.965 |
| D+, D with land facts | 31.42 (0.36) | 33.43 (0.60) | 0.926 |

- C over B: 6.30 (38 SEs) on S1, 7.57 (28 SEs) on S2, better in 19 of 19 sets.
  The deck score leaves about a quarter of the deck signal a held-out set can
  see.
- D over C: no gain on held-out sets (+0.16, 1.4 SEs worse; 10 of 19 sets),
  1.73 better on later weeks (9 SEs). Nonlinear structure helps within a set's
  own cards, not across sets.
- Land facts over C: 1.03 (16 SEs, 18 of 19 sets). Simulated decks save no lands,
  so no judge can read this part of them yet.
- C's largest standardized weights (log-odds per SD, mean over the 19 folds):
  raw card quality mean +0.069, deck score +0.053, pips the top two colors pay
  +0.051, colors with a spell -0.048, mean mana value +0.038, removal +0.036,
  1-drops +0.035, creatures +0.034, quality SD +0.032. These are associations on
  drafters' own decks, with correlated columns: read the fit, not single weights.

## M0, leakage

| comparison | S1 | S2 |
|---|---|---|
| A on own-half ratings - A | -1.26 (0.06), -21 SE | -1.30 (0.10), -12.5 SE |
| B on own-half ratings - B | -1.26 (0.06), -21 SE | -1.30 (0.10), -12.5 SE |
| B - A, clean | -1.01 (0.07), -15 SE | -1.30 (0.11), -11 SE |

Every judge from here on is fit on decks scored with the other half's ratings.

## M1, the budget: not readable

The game win rate barely moves with the record before the game (55.8% at 0-0,
55.3% at 6-0, 54.0% at 5-2): matchmaking by record cancels most of a deck's
edge once it has won. With about 4.5 games a deck, the record terms and the
deck-to-deck spread can't be told apart: the spread is 0.25 log-odds with an SE
of 0.27 before the player buckets, and 0.014 (SE 0.045) after them. The ladder's
shares are all inside 2 SEs of zero, so M1 says only this: after the player
buckets, the deck-to-deck spread in log-odds against same-record opponents is
below about 0.10 (2.5 win-rate points) at 2 SEs. The player bucket is the
player's win rate over all their games, these included, so it absorbs part of
the deck's own strength.

## M4, power of real outcomes

Decks per arm to see a difference in mean game win rate at 2 SEs:

| residuals after | 0.25 pts | 0.5 pts | 1 pt | 2 pts |
|---|---|---|---|---|
| set and play | 116,774 | 29,194 | 7,299 | 1,825 |
| player buckets | 112,304 | 28,076 | 7,019 | 1,755 |
| second judge | 111,423 | 27,856 | 6,964 | 1,741 |

The advisor changes of the deck-value cycle are 0.0-0.8 points on the judges, so
checking one on real games would take 7,000 to 100,000+ decks per arm. One
person's prospective play can't measure any of them.

## M3, readings of earlier runs

Head minus base, win-rate points (z), paired by draft:

| comparison | deck score judge | B | C | D |
|---|---|---|---|---|
| wiring - main | +0.803 (45) | +0.712 (40) | +0.772 (34) | +0.927 (33) |
| gihwr-only - wiring | -1.604 (-64) | -1.499 (-61) | -1.616 (-58) | -1.153 (-34) |
| no-offcolor - wiring | -0.383 (-18) | -0.360 (-18) | -0.382 (-15) | -0.120 (-4) |
| no-onlane - wiring | -0.018 (-1.9) | -0.011 (-1.2) | -0.008 (-0.7) | -0.002 (-0.2) |
| no-power - wiring | -0.054 (-3.6) | -0.035 (-2.4) | -0.021 (-1.1) | -0.040 (-1.8) |
| land head - wiring | -1.206 (-68) | -1.124 (-64) | -1.261 (-58) | -1.351 (-52) |
| flat-0.30 - wiring | +0.012 (+1.4) | +0.011 (+1.3) | +0.044 (+3.7) | +0.049 (+3.7) |

- The wiring holds on C (+0.77), and the land term stays dropped.
- flat-0.30, the confirmed off-color simplification, reads as a gain on C and D
  (+0.044, 3.7 SEs), not just neutral.
- The power bonus's support fades on C (-0.021, 1.1 SEs): by the ablation rule
  (remove if no worse than -2 SEs) it would now pass for removal on C, but not
  on the deck score judge. Not a flag; a candidate for a registered follow-up.
- D reads the off-color ablations at a third of the other judges; with its
  lower calibration (0.92) and no gain on held-out sets, it isn't trusted for
  readings.

## What this means for the roadmap

- Offline judges can measure deck changes finely (SEs near 0.01-0.03 points on
  9,000 paired drafts); real game outcomes can't (thousands of decks a point).
  So every later decision rests on a judge, and the judge must be fit on
  held-out ratings and checked on held-out sets, as here.
- C should replace the second judge in future registrations; C+ needs lands
  saved on simulated decks first.
- The gap between C and the deck score is the next scoring opportunity: the
  deck score could take C's extra terms (colors and pips, curve, quality spread)
  in a refit, judged by a held-out judge that isn't the one being fit.

# How much can game results measure? (registered 2026-12-17, before running)

Before this was committed, the pipeline was run once on 8,000 decks each of TMT
and HOB to check it. That smoke run found the matchmaking pattern M1 now models
and a bug in the first version of M1; its numbers are not results. The rules
below were written before it.

Phase 1 of the next cycle: before more scoring changes, find out how much a
deck's game results can tell us about the deck, how much of that the deck
score and the second judge capture, whether a richer evaluator captures more,
and whether any earlier verdict depends on which judge read it.

## Why

Every deck-value decision is read on a judge: the deck score on half-B ratings
and, since 2026-12-07, the second judge (deck score plus creature, removal,
early-play and heavy counts, `experiments/2026-11-22-deck-value/judge2`). The
advisor now optimizes the deck score, so a judge built on the same formula can
be gamed by it. Three things are unknown:

1. **The budget.** Game results are noisy and most of a deck's record is the
   player. How much deck-to-deck spread in win rate is there beyond the player
   buckets, and how much of it does each judge explain? Whatever is left is the
   most any better evaluator could add.
2. **A better judge.** Does a richer model (more deck facts, linear or
   gradient-boosted) predict held-out sets and later weeks better than the
   second judge, and is it calibrated?
3. **Leakage.** The second judge was fit, and checked, on half-B decks scored
   with half-B ratings: each deck's own games are inside its cards' ratings.
   That can inflate the deck score's slope and the held-out check.

## Data

- 17Lands Premier Draft game data, the 19 sets of the deck-value runs (BLB DFT
  DMU DSK EOE FDN FIN FRA HOB KTK LTR MSH NEO OTJ SNC SOS TDM TLA TMT), from
  data.17landscapes.com.
- **Decks:** 60,000 a set by the hash of `draft_id:build_index`, salt `meas1`
  (`sample_games.py`), keeping each deck's wins and games on the play and on the
  draw, its first game's rank and its draft time. Decks of the 3,000 `wire1`
  simulation drafts a set are left out everywhere.
- **Ratings:** the two rating halves of run 47858854299 (`fold_ratings.py`,
  salt `p3fold`, wire1 games out of both). A deck is in half A or B by its
  draft. Its **clean** ratings are the other half's; its **own** ratings are
  its half's. Everything below uses clean ratings except the leakage check.
- **App code:** main `bb9b8bf` (4.36) for the deck score, card data and counts.
  The deck score is unchanged since 4.35.

## Deck facts (`judge3.py`)

All are computed from the deck's spells (copies counted) and the set's card
data, so they can be computed for simulated decks, which save spells only.

- **Score:** the app's deck score less 75 (`deck_features` with the app's
  weights and registered colors).
- **Composition** (the second judge's terms, `judge2.TERMS`): creatures,
  removal, early plays, heavy spells and their threshold terms.
- **Spell facts:** card quality of the spell copies (GIH WR in SDs from the
  format mean): mean, SD, top-3 mean, bottom-3 mean, max, min, copies at
  +1.5 SD or more, copies at -1 SD or less, unrated copies; curve counts at mana
  value 1 or less, 2, 3, 4, 5, 6+, mean mana value; noncreature spells; spells
  tagged fixing; colors with a spell; copies and pips outside the two colors
  most spells need; cheap (mana value 3 or less) spells with two pips of one
  color; the most pips of one color on one spell; pips of the top two colors.
- **Land facts** (real decks only): lands, basics, nonbasic lands, lands of
  two colors or more, sources of each of the top two colors (the smaller and the
  larger), sources of colors outside them, and a source shortfall
  (`sum over the top two of max(0, 7 - sources) + sum over other colors used of
  max(0, 3 - sources)`).

## Models

Every model is a binomial logistic regression on a deck's games, two cells a
deck (on the play, on the draw), with **controls**: set, on the play, and the
player's win-rate bucket, experience bucket and rank. The deck part of each
model is what it adds to the controls.

| model | deck part |
|---|---|
| controls | none |
| A | score |
| B (second judge, refit) | score + composition |
| C (linear) | score + composition + spell facts, ridge 10 on standardized columns |
| D (boosted) | LightGBM 4.6.0 on score + composition + spell facts, starting from model A's controls (as `Tools/DeckScoreFit/fit.py`'s yardstick), early stopping at 50 rounds on 10% of the training drafts (hash salt `meas-val`), at most 2,000 rounds, learning rate 0.05, 15 leaves, 200 decks a leaf |
| C+ / D+ | C / D plus land facts |
| A-own / B-own | A / B on own-half ratings (leakage check only) |

The ridge penalty is fixed, not tuned: with about a million decks and about 45
coefficients it only steadies collinear columns.

## Splits

- **S1, held-out sets:** for each set, fit on the other 18 and score it.
- **S2, later weeks:** within each set, decks of drafts up to the set's
  two-thirds point in draft time train (all sets at once, with set terms), the
  rest are scored. The ratings still cover the whole set: S2 tests whether the
  judge's form holds as the format moves, not stale ratings.

On a scored set, the controls come from the training fit (the set term left
out), and one intercept is refit for the set, as `fit.log_loss` does.

## Measures

**M2, the bake-off.** For each model on each split: held-out log loss per
game, set by set and pooled (game-weighted); its gain over controls only;
the calibration slope (the deck part's coefficient when refit on the scored
decks over the controls; 1 is calibrated); the spread (game win rate of the
top fifth of decks by deck part less the bottom fifth). Differences between two
models are paired by deck, with SEs clustered by draft.

**M1, the budget.** Premier Draft pairs players by event record, so a deck's
chance in a game depends on its record before it (a smoke test on two sets put
the game win rate at 55-57% at every record from 0-2 to 6-0). Each game is a row,
in match order:

    logit p = a + c x eta + g x on_play + d_w[wins before] + d_l[losses before] + u

with `u ~ N(0, s^2)` for the deck, `eta` the deck-level part of a plain logistic
fit at that ladder level, and the record terms (wins before 1..6, losses before
1..2, as tracked) and `u` fit together by marginal likelihood (Gauss-Hermite,
15 nodes). `s` is the deck-to-deck spread, in log-odds against opponents of the
same record, that the level leaves. The ladder: set and on the play only; plus
player; plus score (A); plus composition (B); and the S1 out-of-set deck parts
of C, D and D+ over player, each with a free scale `c`. The share of the
player-only `s^2` that a deck part removes is the share of the deck-level
spread it explains, readable only where `s` is clear of zero by 2 SEs. The
leftover includes skill the buckets miss, so it bounds from above what any
deck evaluator could add. Also reported: deck parts before player, and the game
win rate by record. The likelihood is a product over games given the record
before each, so the event's stopping rule (7 wins or 3 losses) drops out.

**M0, leakage.** A against A-own and B against B-own on S1: held-out log loss
(paired) and the score's slope.

**M3, readings.** Final A, B, C and D fit on all decks, then applied to the
simulated decks of earlier runs, paired by draft, head minus base, win-rate
points, equal-weight over sets (as `judge2_apply.py`): wiring - main and
gihwr-only - wiring (run 47402320882), the five ablation heads - wiring (run
47440808268), the land head - wiring (run 47858854299), the four off-color heads
- wiring (run 47903990839). D on simulated decks uses the median of its S1
best round counts. Simulated decks use half-B ratings, as before; the final
models are fit on clean ratings, which for half-A decks are half B.

**M4, power.** Decks per arm to see a difference of 0.25, 0.5, 1 and 2 points
in mean game win rate at 2 SEs between two groups of real decks:
`8 V / delta^2`, with `V` the observed variance of deck residuals (a deck's game
results less a plain fit, per game) after set and play, after player, and after
B. This is the real-outcome yardstick, matchmaking and all.

## Rules (fixed now)

- **M2, a new judge.** C or D (spells only, so it can read simulated decks)
  replaces the second judge if its pooled held-out log loss beats B's by 2 SEs
  or more on **both** S1 and S2, it is better than B in at least 14 of 19 sets
  on S1, and its pooled S1 calibration slope is within 0.85 to 1.15. If both
  qualify, D is chosen only if it beats C by 2 SEs on both splits; else C (the
  simpler). If neither qualifies, B stays the second judge.
- **M0.** If A-own or B-own beats its clean model on S1 by 2 SEs or more, the
  second judge's own check is called contaminated; B (clean) replaces it in
  every later reading, and M3 shows both.
- **M3.** No verdict changes by itself. A reading whose sign differs from the
  deck score judge's, at 2 SEs or more on the other judge, is flagged as
  judge-dependent and needs its own registered follow-up.
- **M1, M4:** descriptive, no rule.

C+ and D+ are reported, not eligible: simulated decks save no lands. Their gain
over C and D is the measured value of land facts once spells are known.

## Limits

- All of it is observational: decks are the drafters' own builds, and the
  controls are coarse. The player's win-rate bucket is over all their games,
  these included, so it absorbs some deck quality: M1 shows both orders.
- Composition and spell facts come from the app's card data (types, tags, mana
  values), with its gaps.
- Opponents are not modeled beyond rank.

## Files

`sample_games.py`, `meas_features.py`, `judge3.py`, `meas_data.py`,
`fold_fit.py` (one fold), `report.py` (M0, M2), `budget.py` (one M1 level) and
`budget_report.py` (M1, M4), `regrade.py` (M3); workflow
`.github/workflows/measurement.yml`.

Two differences from the second judge's feature step: the deck score is told
which colors are a splash (the 4.36 scorer prices a splash apart from a third
main color; `Tools/DeckScoreFit/features.py` on this branch does not pass it),
and a dump name with a lost letter ("Bespoke B?", 12% of TMT decks) is matched
to the one card it can be instead of dropping the deck.

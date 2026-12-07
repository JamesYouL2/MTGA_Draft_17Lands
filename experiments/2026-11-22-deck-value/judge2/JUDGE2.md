# A second judge: the deck score plus composition (registered 2026-12-07, before running)

## Why

Every deck-value decision so far has been judged by the deck score on half-B
ratings. The deck score prices card quality, colors, splashes and missing
fixing. It has no term for creatures, removal, cheap plays or heavy spells,
because its fit (Tools/DeckScoreFit) put curve, evasion and tribal near zero
once card quality was counted. So the advisor's composition bonuses (Needs
Creatures 1.25x, Needs Removal 1.3x, Needs 2-Drops up to 1.5x, Curve
Foundation 1.1x) can't be judged: dropping them could only look like a gain.

The rule-target tests (experiments/2026-11-03-rule-targets, about 915,000
decks) found that a creature, a removal spell and a 2-drop each beat a spell of
the same rating by about 0.2-0.35 win-rate points, controlling for the player.
The second judge puts those counts beside the deck score, fitted on game
results, so a head that drafts fewer of them pays for it.

## The judge

    log-odds of a game win = c0 + b x (deck score - 75) + sum of g_k x term_k

- **Deck score:** the app's (8125d6a, 4.35 weights), computed by
  Tools/DeckScoreFit/features.py with half-B ratings. On a simulated deck it is
  `judge_rating`, the deck score on half-B ratings that p3_decomp.py already
  saves.
- **Terms** (judge2.TERMS), counts of the deck's spell copies as the engine
  counts them (features.App.rule_counts), with the engine's own thresholds:
  creatures and max(0, 13 − creatures); removal, max(0, 3 − removal) and
  max(0, removal − 6); early plays (creatures or removal of mana value 2 or
  less) and max(0, 7 − early); heavy spells (mana value 5+) and
  max(0, heavy − 4).
- **Fit:** binomial logistic regression of each deck's games won, with set
  dummies and the player's win-rate and experience buckets, as fit.py controls
  for them. c0 is the mean of the set and player terms over the fitted decks.
  SEs: the larger of the model's (dispersion-widened) and the set-clustered.
- **Decks:** 17Lands Premier Draft game data, the 19 sets of the wiring runs,
  50,000 decks a set (decks.py, salt `judge2`), of which only decks from
  **half-B drafts** (fold_ratings.py's split) are kept, leaving out the 3,000
  wire1 simulation drafts per set. Ratings: half B (run 47858854299's
  ratings_b), so the judge's deck score is the one the simulated decks get.

## Is it a judge? (the rule)

Leave one set out: for each set, fit on the other 18, score the held-out
set's decks (the player terms kept, one intercept refit, as fit.held_out
does), and compare the log loss per game with the same model without the
terms.

- **Valid:** the pooled log loss (game-weighted) is lower with the terms AND
  it is lower in at least 14 of the 19 sets.
- **Not valid:** otherwise. Then the composition counts add nothing a held-out
  set can see beyond the deck score, and the bonuses stay untestable this way.

Also reported, no rule: each coefficient in log-odds, win-rate points per unit
and deck-score points per unit; the held-out spread (top fifth minus bottom
fifth of decks by score) with and without the terms.

## Readings (reported whatever the verdict)

The judge applied to decks already simulated, paired by draft, head minus base,
equal-weight over sets, beside the deck score judge:

- wiring − main and gihwr-only − wiring (run 47402320882, 500 drafts/set);
- the five ablation heads − wiring (run 47440808268);
- the land head − wiring (run 47858854299);
- the four off-color heads − wiring (OFFCOLOR.md), once that run is done.

These readings change no earlier verdict. If the judge is valid, later
decisions that touch composition (ablating the composition bonuses first)
register it as a second primary: a head must not lose by 2 SEs on either judge.

## Limits

- The terms are associations on registered decks, controlled only by the
  player buckets and the deck score: a drafter who ends short of creatures may
  differ in ways the buckets miss (the rule-target tests found Needs Creatures
  weak among strong drafters).
- The thresholds are the engine's, not fitted.
- Card types and tags come from the app's data; sets without removal tags
  (none among these 19, but check the counts) would read removal as zero.

## Result (run 47905228999, 2026-12-07)

**Valid, at the line.** 450,934 half-B decks, 2.03 million games, 19 sets. The
pooled held-out log loss is lower with the terms (−0.000104 per game) and lower
in 14 of 19 sets, exactly the number needed. FIN, SOS, DFT, OTJ and TLA are no
better. The gain is small: the terms add little a held-out set can see beyond
the deck score.

Per unit, over a spell of the same deck score (win-rate points):

- creatures +0.32 (14 SE), removal +0.33 (5 SE): both as the rule-target tests
  found;
- removal past 6 −0.12 (1.7 SE), short of creatures +0.09, short of removal
  −0.20, early plays +0.04, short of early plays −0.12, heavy +0.02, heavy past
  4 −0.09: none at 2 SEs. Cheap plays and the curve read as nothing once
  creatures and removal are counted.

Deck score: +1.009 win-rate points per point. c0 −0.137.

Readings (reports/judge2-readings.md), head − base, win-rate points:

| comparison | deck score judge | second judge |
|---|---|---|
| wiring − main | +0.803 (44.9 SE) | +0.654 (39.5 SE) |
| gihwr-only − wiring | −1.604 | −1.369 |
| no-offcolor − wiring | −0.383 | −0.329 |
| no-offcolor-w2 − wiring | −0.403 | −0.353 |
| no-onlane − wiring | −0.018 (1.9 SE) | −0.009 (1.1 SE) |
| no-offcolor-onlane − wiring | −0.517 | −0.442 |
| no-power − wiring | −0.054 (3.6 SE) | −0.031 (2.2 SE) |
| land head − wiring | −1.206 | −1.033 |

Every reading keeps its sign, and every one at 2 SEs stays past 2 SEs. The
second judge runs about 15-20% smaller throughout. That is its flatter slope
(1.009 points a deck-score point, set by game results, against the simulator's
win_rate mapping), not composition: the wiring drafts 0.06 fewer creatures and
0.09 more removal than main, worth about +0.01 points. So the wiring holds on a
judge that prices creatures and removal, and no earlier verdict changes.

Per the rule above, decisions that touch composition (first, ablating the
composition bonuses) now register this judge as a second primary.

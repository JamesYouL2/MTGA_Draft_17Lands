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

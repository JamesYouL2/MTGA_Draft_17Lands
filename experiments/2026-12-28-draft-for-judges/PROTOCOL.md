# Drafting for judge C or C+ (registered 2026-12-28)

## Question

Value to the deck rates a pool's quick builds by the deck score. The judges C and C+ predict drafters' wins better.
**Does the advisor draft better decks when it drafts for one of them instead, by real game results?**

Drafting for C was tried on 2026-12-23
([headroom A](https://github.com/JamesYouL2/MTGA_Draft_17Lands/blob/exp/headroom-c-picks/experiments/2026-12-23-headroom-c-picks/RESULTS.md)):
+0.62 points by C itself, +0.18 by D. Its
[check on game results](https://github.com/JamesYouL2/MTGA_Draft_17Lands/blob/exp/headroom-results/experiments/2026-12-23-headroom-results/RESULTS.md)
was not settled. Drafting for C+ was never tried. This run tries both on the current app, with fresh drafts and a stricter
grader than either of those had.

## Judges

All are frozen fits on 1.07 million drafters' decks from 19 sets. They turn a deck's cards into a game win rate.

| judge | form | reads |
|---|---|---|
| deck score | the app's own score | card quality, colors, missing spells and fixing |
| C | linear | the deck score, plus creatures, removal, curve and the spread of card quality |
| C+ | linear | what C reads, plus lands: how many, duals, sources of each color |
| D | boosted trees | what C reads, but free to find thresholds and combinations |

## Arms

The app is main at 12fe15e. Only what rates the quick builds changes; Suggest Deck still chooses the deck.

| arm | a build is rated by |
|---|---|
| shipped | the deck score |
| **draft-C** | judge C |
| **draft-C+** | judge C+ |
| gihwr-only | nothing: picks by overall win rate alone (known worse, power check) |

## Data

19 sets, 500 drafts each (salt `judges1`). Each draft is played with the ratings of its own half of the set's games and
graded on the other half, as in [set facts](../2026-12-28-set-facts/PROTOCOL.md).

## Graders

As in set facts, fit on each set's own results with player controls:

- **facts**: every deck fact, lands included. The judges' own form, so it flatters both arms.
- **names**: those, the deck's two main colors and the copies of each card. The stricter one.

Readings are points of game win rate, equal weight for each set. The SE is the larger of the one from the sets' own errors
and the one from how much the sets differ. The four judges are reported too. They don't decide: C grading draft-C is
grading its own choices.

## Checks (R0: if one fails, no reading is shown)

- All 19 sets, with at least 90% of the drafts read. A draft left out is left out of every arm. SNC reads about 96%.
- With results dealt at random, both graders read zero (mean z under 0.25) and their SEs aren't too small (spread under
  1.2). A spread down to 0.6 is allowed, as SEs that are too large only make the verdict more careful.
- gihwr-only reads worse than shipped by 3 SEs over the sets, on both graders. Not in each set: names can't see it in SNC.

## Verdict (fixed now), for each arm against shipped

- **Works:** 0.30 or more with the 95% interval above 0, on both graders.
- **Drop it:** the 95% upper bound is under 0.30 on either grader, since "works" needs both.
- **Not settled:** anything else.

Nothing is ported from this run. "Works" leads to designing a port with its own registration. draft-C+ against draft-C,
the readings without player controls, the judges, the deck facts and the sets are descriptive.

## Known before registering

- The results linked above, and set facts, where drafting for C ("general") read +0.20, +0.41 and +0.27 on facts and
  -0.36, 0.00 and +0.04 on names in LTR, NEO and EOE. **So "drop it" is the likely verdict for draft-C.** Those sets are
  used again, with other drafts.
- Trials on NEO, from set facts' sample: 8 drafts an arm, for which deck facts and values were looked at, and 16 with
  results dealt at random.
- C+ has a quirk at the first pick. The builds are then all filler, with no colored spells, so the first colored card that
  makes a build turns on C+'s terms for sources of its color, a jump of 6 to 11 points of value where C's is about 1. From
  the second pick on, its values spread about as much as C's. It is left in: this tests C+ as it is.

## Limits

- Drafters chose their decks. The controls catch only part of that.
- C and C+ were fit on some of the games that grade here. That favors both arms a little.
- The SEs don't include how much refitting a grader would change it.

## Files

`judge_arms.py`, `judge_read.py`, `judge_report.py`, `D.json` (the frozen judge), `tests/`, `workflow.yml` (copied to
`.github/workflows/draft-for-judges.yml`). Fits and readings use set facts' `games_fit.py` and `set_read.py`; the drafting
is `Tools/Experiments/lab.py`.

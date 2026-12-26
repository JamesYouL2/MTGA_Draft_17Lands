# How good a card should an empty deck slot count as? (registered 2026-12-25)

[Replacement value](../2026-12-25-replacement-value/RESULTS.md) found that an empty slot
should count as an average card for the whole draft, with no value below zero. It tried
levels of 0, 0.3, 0.6, 0.9, 1.2 and 1.8 SDs below the set's mean; the higher the level, the
better. Nothing above average was tried, nothing between 0 and 0.3 below, and no level below
average together with the floor at zero.

## What fills a slot

[`fill_level.py`](fill_level.py), on 18,885 drafters' own picks, takes a deck as the best 23
spells of one color pair ([table](reports/fill_level.md)). The cards that later fill a slot
still empty are:

- **above average:** about +0.18 SDs until 27 cards are taken, then about 0.04 less with each
  pick (-0.20 after 37);
- **better in a better pool:** 0.10 SDs higher for each above-average card more in the pool's
  best color pair after 7 picks, 0.06 after 28 (r 0.5 to 0.6);
- **different by set:** -0.2 to +0.4. No head uses this.

This is one of two arguments. The other says a new card replaces the *worst* card of the
final deck, 0.55 SDs below average. That level lost. So the figures only suggest what to try.

## Heads

The app is main with #330 and the deck value PR (`exp/replacement-level-app`, a7c5f0c). Each head
changes only the rating of the 23 stand-in cards:

| head | SDs from the set's mean |
|---|---|
| base | 0 |
| down15, up15, up30, up45 | -0.15, +0.15, +0.30, +0.45 |
| picks-left | +0.18, falling by 0.04 a card after 27.5 taken |
| pool | picks-left, plus the per-card figure above times the above-average cards in the pool's best pair over the usual number at that point |
| gihwr-only | overall win rate alone: known worse, power check |

## Run

19 sets, 1,000 drafts each, salt `level1`. Drafts used by runs 51207799580, 51847190142 and
51883648951 are left out. Advisor and Suggest Deck use rating half A, the judges half B. Judges,
checks and power checks are those of replacement value's stage 2; base and pool are repeated
without shared deck values.

## Rules

One run decides, so the bar is higher: "surely better" is 2.9 SEs or more on **both** deciding
judges (deck score and C, each plus fit and lands), about 5% over the 14 or so comparisons.

A head **qualifies** if it
1. passes stage 2's rules: 95% lower bound above -0.05 on both deciding judges, rank regret
   under +2 SE, no set clearly worse than -0.05 on both, above -0.10 on C+ and D, and decks not
   further short of 23 spells (upper bound under 0.05);
2. is surely better than base;
3. beats base (95% lower bound above 0) on the frozen deck score and C.

What is ported:
- **Fixed level:** of those that qualify, the best mean of the frozen deck score and C. None: the
  average stays. If it is up45, higher levels are tried before a port.
- **picks-left** replaces that if it qualifies, is surely better, and adds at least 0.03 points
  (mean of the frozen deck score and C). A curve is more to explain and maintain.
- **pool** replaces the result of that on the same terms.

## Known before registering

- Stage 1's and stage 2's readings, on other drafts.
- A smoke run of four drafts in each of TDM and MSH, from another sample, whose readings were
  shown. All heads read below base there on the frozen deck score (-0.03 to -0.42, SEs 0.02 to
  0.25). Heads, levels and rules were set before it and not changed.
- The curves were fitted on drafters' picks from another sample; some of those drafts may be in
  this one. They use which cards were picked, not how the decks did.

## Limits

- Models grade the decks; these are not game results.
- The curves describe drafters' picks, and the advisor's own drafts may fill slots with other
  cards.

## Files

`heads.py`, `level_report.py`, `fill_level.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/replacement-level.yml`).

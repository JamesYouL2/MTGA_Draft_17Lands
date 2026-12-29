# How strongly to count a card's fit to the color pair (registered 2026-12-29)

## Question

[Pair value](../2026-12-29-pair-value/RESULTS.md) added a card's fit to the color pair to its overall GIH WR in the deck score, point
for point. It read a gain (+0.16 luck, +0.30 names) but was not settled. A point of fit turned out to be worth 0.19 a copy and a
point of overall GIH WR 0.34, so fit was weighed too heavily. **Does it work at about that ratio?**

## Arms

The app is main at 12fe15e. Fit is defined as before. It counts in value to the deck while drafting, and when Suggest Deck builds
the deck.

| arm | a point of fit counts as |
|---|---|
| shipped | 0 |
| **fit-55** (the main arm) | 0.55 points of GIH WR |
| fit-35 | 0.35 |
| fit-75 | 0.75 |
| gihwr-only | picks by overall GIH WR alone (known worse, power check) |

## Data, graders, checks

As before, on 500 new drafts a set (salt `pairstrength1`), 19 sets. Luck and names decide, facts is shown. If a check fails, no
reading is shown.

## Verdict (fixed now), each arm less shipped

- **Works:** +0.30 or more on both graders, with both intervals above 0.
- **Real but small:** both intervals above 0, but not +0.30 on both.
- **Drop it:** neither of those, and an upper bound is under 0.30.
- **Not settled:** anything else.

The interval is 1.96 SEs for fit-55. For fit-35 and fit-75 it is 2.39 SEs, because three arms get three chances to look good by luck.

**Which to offer.** fit-55, if it works or is real but small. Another strength replaces it only if that one passes too and beats fit-55
with its 2.39 SE interval above 0 on both graders. If fit-55 doesn't pass, a strength that does is offered. If both others pass, it is
the one whose lower reading against fit-55 is higher. Nothing is ported without a yes.

## Limits

- 0.55 comes from the last run's grading. The drafts are new, but the game results that grade them are the same ones, so this is not a
  fully independent test. It is one number over 19 sets, so there is little room to fit luck.
- The three strengths draft much alike, so the run may not tell them apart.
- KTK, TDM and SNC read little or no worth for fit last time. They are kept in, and the verdict is on all 19 sets.

# Average picks from the last week or two, win rates from the whole set (registered 2026-12-25)

## Why

The recent-window run kept win rates on every day so far, but found that the last week's
average picks predict later picks much better (typical miss 0.2 picks against 0.5). It
changed win rates and average picks together. This run changes only the average picks.

## What average picks do in the app

- **Picks and decks:** only through the estimated win rate of a card 17Lands doesn't rate.
  Three weeks in, that is 3 to 60 cards of a set, mostly rare ones.
- **The open-colors panel** (`src/signals.py`): how late good cards of each color come.
  It is only shown; the advisor doesn't read it.
- **Display:** the ATA column, the tooltip and the recap.

So decks can hardly change, and the panel is where a gain could show. Both are measured.

## Options

Snapshots at day 21, 28 and 35 (35 in the 8 sets with enough later games). Win rates always
from day 1 on.

| option | average picks from |
|---|---|
| all (base) | every day so far (`ALL_TIME`) |
| 1 week | the last 7 days (`LAST_WEEK`) |
| 2 weeks | the last 14 days (`LAST_TWO_WEEKS`) |

17Lands shows an average pick from 200 picks on (checked on live data the same day: 12
downloads, no exception). A card below that in the window keeps its whole-set average pick.
Basic lands get none, as in 17Lands' data. The recent-window run gave them one in every
option alike, so this run simulates its own base.

## Decks

15 sets as in the recent-window run, 400 drafts each (numbers 1,800 to 2,199 of the
composition run's 3,000), app 15c1d86, same judges: the deck score, C, C+ and D on ratings
from after the day. The recent-window run used the same drafts, on another question. Option
minus base, paired by draft, averaged over days, then over sets; 95% intervals from the
spread between sets.

## Open-colors panel

All of the 3,000 drafts that began after the day; none is in any rating. As the app does,
the panel's score for each color is added up over pack 1. The truth is the quality of each
color seen in pack 3, picks 2 to 8, which comes from the same side: win rate above the set's
mean, on ratings from after the day. A draft's reading is the correlation of the two over
the five colors. A draft where either is flat is left out in every option.

Descriptive: the same with each color's set average taken off both sides, so that only
what is special to this draft counts.

## Checks (R0: if one fails, no reading is shown)

- Every set and cell is there, with 400 drafts, the same ones simulated in each.
- Day 28, 2 weeks, repeated on 2 drafts in each part, matches exactly.
- At most 2% of a cell's decks are left ungraded.
- Win rates are the same in all three options of a day.
- At least 100 panel drafts in every set and day.

No known-worse copy is run: on these drafts, judges and app, the recent-window run read
-1.66 (0.18) for one.

**Amendment (same day, blind).** Run 51862842420 failed the last check alone: BLB, DFT and
TDM have 36, 26 and 78 panel drafts after day 35, since most of the 3,000 began earlier. The
report stopped there, so no reading was seen. Set-days with under 100 panel drafts are now
left out of the panel part and named in the report. Every set keeps days 21 and 28, and the
deck part is unchanged. The report is rerun on the same simulations.

## Rules

An option may be ported if both hold:

1. **Decks no worse:** the 95% lower bound is above -0.05 points on all four judges.
2. **Panel no worse:** the 95% lower bound on the correlation is above -0.005.

If both options may, the one with the better panel is taken when their difference is clear
(95% interval without 0), otherwise 1 week, whose average picks were the most accurate. If
none may, nothing changes. A pass means "more accurate numbers shown, nothing lost", not
better decks; that claim needs a lower bound above 0.

**Descriptive:** the average-pick miss for all cards and for unrated ones; share of decks
that move by more than 0.005 points on any judge; single days and sets.

## Looked at before registering

A smoke run on TMT and KTK (2 drafts each for decks, 60 for the panel) to see that it works.
The rules were written before it and not changed after.

## Files

`pick_ratings.py`, `cells.sh`, `pick_report.py`, `tests/`, `workflow.yml` (copied to
`.github/workflows/recent-picks.yml`).

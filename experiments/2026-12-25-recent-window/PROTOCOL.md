# Late in a set, should the app read only the last weeks? (registered 2026-12-25)

## Why

The app reads 17Lands' numbers for a set's whole run (`ALL_TIME`). Players and decks
change, so in week five the first week may mislead. A shorter window follows the change
but has fewer games, so its rates are noisier and fewer cards have one.

## Options

Each option's win rates and average picks both come from its own days. The app's code is
the same everywhere: 15c1d86, main with #330 (pair rates shrunk by their games). It
estimates a win rate from the average pick for cards the window leaves unrated.

| option | day 21 | day 28 | day 35 | from 17Lands today |
|---|---|---|---|---|
| all (base) | 1-21 | 1-28 | 1-35 | `ALL_TIME` |
| 1 week | 15-21 | 22-28 | 29-35 | `LAST_WEEK` |
| 2 weeks | 8-21 | 15-28 | 22-35 | `LAST_TWO_WEEKS` |
| 3 weeks | | 8-28 | 15-35 | no |
| 4 weeks | | | 8-35 | no |
| no week 1 | 8-21 | 8-28 | 8-35 | `ALL_EXCEPT_FIRST_WEEK` |

17Lands ignores custom dates. Three or four weeks would need the daily all-time numbers
to be kept and subtracted. "No week 1" has no cells of its own.

## Data

- **15 sets:** BLB DFT DMU EOE FDN FRA KTK LTR MSH NEO OTJ SNC TDM TLA TMT. DSK, FIN,
  HOB and SOS were looked at first (`sizing/`) and are left out.
- **Day 35** needs 10,000 later games in the dump: BLB DFT DMU LTR OTJ SNC TDM TLA. So
  "4 weeks" rests on 8 sets.
- **Drafts:** the last 1,200 of each set's 3,000 in the composition run (51207799580).
  Some were in earlier runs, on other questions. All 3,000 drafts' games and picks are
  left out of all ratings. The advisor drafts the packs and Suggest Deck builds the deck.
- **Judges:** the deck score, C, C+ and D as frozen, reading ratings (and average picks)
  from after the snapshot day only, so no judged number was seen by any option.

## Readings

Option minus base on the same day, paired by draft, averaged over the option's days in a
set, then over sets with equal weight. Errors and 95% intervals come from the spread
between sets (Student's t).

## Checks (R0: if one fails, no reading is shown)

- Every set and cell is there, with 1,200 drafts, the same ones simulated in each.
- Day 28, 2 weeks, repeated on 2 drafts in each part, matches exactly.
- At most 2% of a cell's decks are left ungraded.

**Power.** The app on overall win rate alone (`gihwr-only`, day 28, all) must read worse
than base by 3 SEs on the deck score judge and on C, or the run is void.

## Rules

**Win rates.** An option passes if all hold:

1. The deck score judge and C each gain at least 0.05 points, with the 95% lower bound
   above 0.
2. The lower bounds on C+ and D are above -0.05.
3. On no single day is the upper bound below 0 on either of the first two.

If any preset (1 week, 2 weeks, no week 1) passes, the one that gains most on C is
ported. Otherwise the best of 3 and 4 weeks, if one passes. Otherwise nothing changes.
Five options get a try, so a pass that only just clears the bar is to be read with that
in mind.

**Average picks.** These hardly touch decks: the app uses them for the lane signals and
for unrated cards. So they are judged by how well they predict the picks after the
snapshot day, over cards with 500 copies in hand in the last week. An option passes if
its error is smaller in 12 of 15 sets (the same share of 8) and 20% smaller on average.
If win rates don't pass and picks do, taking only average picks from the best passing
preset is offered to the user as its own change.

**Descriptive only:** the win rates' prediction error, at the dump's number of games and
projected to twice that; cards rated; single days and sets.

## Known before registering

On the four sizing sets, all-time win rates miss later ones by about 0.5 points of real
change, where cards differ by about 2.5. A shorter window removes most of that and adds
about as much noise, so little may be left to gain; leaving out week 1 looked best. Recent
average picks missed later ones by about half as much. One week was added at the user's
request before anything ran. On HOB, the smoke test's set (4 and 6 drafts), its win rates
missed by more than all-time ones on two of three days.

## Limits

- **The dumps hold about half of 17Lands' games.** Live windows are less noisy than here,
  so the test is harder on short windows than real use.
- The snapshots are at three to five weeks. Older sets that come back are not covered.
- The judges read later ratings, not game results. KTK, TMT, NEO and MSH have only
  12,000 to 24,000 games after day 28, so their readings are noisier.
- Average last-seen picks (ALSA, used for the wheel chance shown) aren't rebuilt.
- TLA and TMT have no rows for first picks, so average picks read a little late there.

## Files

`window_ratings.py`, `cells.sh`, `window_report.py`, `tests/`, `sizing/`, `workflow.yml`
(copied to `.github/workflows/recent-window.yml`).

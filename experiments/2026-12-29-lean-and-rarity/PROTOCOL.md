# Lean on colors early, and correct win rates for color and rarity (registered 2026-12-29)

## Questions

1. **lean.** The advisor has no off-color penalty in pack 1. Strong players stay in their colors far more, and staying went with
   winning more ([draft strategy](../2026-12-29-draft-strategy/RESULTS.md) on `exp/draft-strategy`). Does marking off-color
   cards down in pack 1 draft better decks?
2. **correct.** GIH WR is too kind to commons and blue cards, and too harsh on rares, red and gold cards
   ([blind spots](../2026-12-28-blind-spots/RESULTS.md)). Does correcting it draft better decks?
3. **The ladder** (descriptive). The owner expects castability, GIH WR and GIH WR in the color pair to do most of the work.
   How much does each part of the advisor add?

## Arms

The app is main at 12fe15e.

| arm | what changes |
|---|---|
| shipped | nothing |
| **lean** | in pack 1, a card outside the main colors is multiplied by 0.30, as it already is from pack 2 on. No double-pip rule in pack 1. With no main color yet, nothing is marked down |
| **correct** | every spell's win rate moves by its color and rarity (`correction.json`), for the picks and for Suggest Deck |
| both | both |
| no-deck-value | shipped without value to the deck |
| no-pair-rate | that, and GIH WR over all decks in place of the pair's: overall GIH WR and castability are left |
| gihwr-only | overall GIH WR alone |

**Where 0.30 comes from.** In drafters' results, leaving starts to pay when the outside card is about 2.9, 4.5 and 5.6 points
of GIH WR better (picks 2-3, 4-6, 7-10). `calibrate.py` ran 720 first packs in 12 sets at eight multipliers and looked at
picks only. With 0.30, the advisor leaves half the time at 3.1, 3.7 and 5.3 points. As shipped, it is 1.3, 2.0 and 1.2.

**Where the correction comes from.** Each set's comes from the other 18: worth by the luck of the draw, fit on GIH WR, color and
rarity (`make_correction.py`). On average: rare or mythic +2.1 points, red +1.3, gold +1.0, green +0.9, white +0.7, black +0.4,
uncommon +0.4, blue -0.1, against a colorless common. Lands don't move.

## Data

19 sets, 500 drafts each (salt `lean1`). Each draft is played on the ratings of its own half of the set's games and graded on
the results of the other half.

## Graders

Points of game win rate from each set's own results, equal weight for each set, with the larger of the two SEs (the sets' own
errors, or how much the sets differ).

- **facts**: the deck's facts, with player controls.
- **names**: those, the two main colors, the copies of each card and, new here, the count of each color and rarity.
- **luck**: the sum of what the deck's spells are worth by the luck of the draw. It can't see casting trouble or curve.

| arm | decided by | why |
|---|---|---|
| lean | facts and names | luck can't see the casting trouble that leaning avoids |
| correct | luck and names | facts rates cards by the GIH WR that is under test, so it would count every correction as a loss |

All three are shown for every arm. The frozen judges rate cards by GIH WR too, and don't decide.

## Checks (if one fails, no reading is shown)

- All 19 sets, with at least 90% of the drafts read.
- With results dealt at random, each grader reads zero (mean z under 0.25) and its SEs aren't too small (spread under 1.2).
- gihwr-only is worse than shipped by 3 SEs on facts and names.
- Worth by the luck of the draw rises with GIH WR by 3 SEs.

## Verdict (fixed now), for lean and for correct against shipped

- **Works:** 0.30 or more with the 95% interval above 0, on both of its graders.
- **Drop it:** the 95% upper bound is under 0.30 on either.
- **Not settled:** anything else.

The correction was first proposed with a bar of 0.5, which was also its expected size. A bar there fails a true effect of that
size half the time, so this run uses the 0.30 of the last ones. If both work, both are ported unless "both" is worse than either
alone by 2 SEs on names. Nothing is ported from this run directly.

## Known before registering

- Both ideas came from these 19 sets' data. The correction for a set never saw that set. The lean's readings did use all sets.
- A trial on HOB, 20 drafts, with results dealt at random for facts, names and luck: I saw deck facts, SEs, and by accident the
  frozen judges' readings (the deck score fell for lean, correct and both; C and C+ rose for correct). Nothing was changed after.
- Rough sizes expected: at most 0.7 for lean, about 0.5 for correct.

## Limits

- Drafters chose their decks. The controls catch only part of that. Blue decks are played by better players, so what
  is left favors blue, against the correction.
- The luck grader is the method the correction was learned with, though in other sets.
- The other seven drafters don't react to the advisor's picks.

## Files

`arms.py`, `arms_kinds.py`, `correction.json`, `make_correction.py`, `calibrate.py`, `luck_fit.py`, `lean_read.py`,
`lean_report.py`, `tests/`. The workflow is `.github/workflows/lean-and-rarity.yml`.

## Amendment 1 (2026-12-29, before any reading was seen)

Run 52448928505 drafted and graded everything, but the reading step stopped in KTK and TMT and no report was made. No rare had
enough copies there to be read by the luck of the draw, so the luck grader's fit had an empty column. It now uses a
pseudo-inverse: such a kind gets no credit of its own, which works against "correct" in those sets. Where every kind is read,
the numbers don't change. KTK and TMT are read again from the run's own files; the other 17 readings are the run's.

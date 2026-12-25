# Results: keep reading the whole run; recent average picks are better (2026-12-25)

Run [51831977759](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/51831977759),
every job passed. Full tables: [`reports/report.md`](reports/report.md).

**Win rates: nothing changes.** No window passes rule 1, so the app stays on `ALL_TIME`.
**Average picks: every window passes**, so taking only those from a recent window goes to
the user as an offer.

Checks passed. Power is there: win rate alone reads -1.66 (0.18) on the deck score and
-1.61 (0.16) on C.

## Decks

Points against every day so far, 95% interval over sets.

| option | sets | deck score | C |
|---|---|---|---|
| 1 week | 15 | -0.40 (-0.67 to -0.13) | -0.49 (-0.80 to -0.17) |
| 2 weeks | 15 | -0.10 (-0.26 to +0.07) | -0.16 (-0.32 to +0.01) |
| 3 weeks | 15 | +0.00 (-0.10 to +0.11) | -0.04 (-0.16 to +0.08) |
| 4 weeks | 8 | +0.05 (-0.08 to +0.17) | +0.02 (-0.15 to +0.18) |
| no week 1 | 15 | -0.00 (-0.14 to +0.13) | -0.04 (-0.15 to +0.06) |

- One week is clearly worse, on all four judges.
- Two weeks leans worse on all four, not clearly.
- Three weeks, four weeks and no week 1 make no difference that shows. A gain above about
  0.2 points is unlikely for any of them.
- LTR gains about 0.4 with every window, KTK loses with every one. With 15 sets and five
  options some sets will stand out, so no rule is drawn from them.

## Why recent win rates don't help

They do predict later win rates slightly better, except for one week: the squared error
falls by 0.07 to 0.09 points² for three weeks, four weeks and no week 1. That is too
little to improve the decks. One week's noise costs more than the change it follows.

At twice the dump's games, nearer to what the live app gets, one week is about even with
all days (+0.02, SE 0.06) and two weeks a little better (-0.08, SE 0.04). That is a
projection of the prediction error only; no decks were built on it. So live, the loss from
one week is probably smaller than the table's.

## Average picks

Typical miss (root mean square, in picks) against the picks after the day:

| day | sets | every day so far | 1 week | 2 weeks | 3 weeks | 4 weeks |
|---|---|---|---|---|---|---|
| 21 | 15 | 0.52 | 0.22 | 0.32 | | |
| 28 | 15 | 0.48 | 0.17 | 0.21 | 0.30 | |
| 35 | 8 | 0.51 | 0.16 | 0.19 | 0.24 | 0.34 |

Better in every set with every window. One week is best: 61% less error. This covers only
cards seen in at least 500 opening or drawn hands in the last week, so rarely played cards
are not covered.

**Not measured:** what recent average picks do to decks on their own. Here each window
changed win rates and average picks together. Being tested in
`../2026-12-25-recent-picks/` (branch `exp/recent-picks`).

## Corrections (same day)

- The protocol says average picks feed the lane signals. Those are only the open-colors
  panel on screen: the advisor doesn't read them. Average picks reach picks and decks only
  through the estimated win rates of unrated cards.
- The rebuilt ratings gave basic lands an average pick, so the app estimated a win rate for
  them, about 47%. 17Lands' data has none. All options had it alike, so the comparison
  between them stands.

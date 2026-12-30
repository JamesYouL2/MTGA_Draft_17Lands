# One card rating in every step (registered 2026-12-29)

## Question

The app rates a card in a color pair four ways: the pair's GIH WR for the card's own score, 70% of that and 30% overall for choosing a
deck's cards, and overall alone for value to the deck and for the score of finished decks. Counting 0.55 of a card's
[fit to the pair](../2026-12-29-pair-value/PROTOCOL.md) in the last two [gained about 0.3 points](../2026-12-29-pair-strength/RESULTS.md).

1. **Can one rating, overall GIH WR plus 0.55 of the fit, replace all four?** It is simpler, and the pair's GIH WR as it is also
   carries how well the pair does as a whole.
2. **Should fit also count three-color decks?** In KTK, TDM and SNC, pair decks hold only 15 to 32% of the copies seen.

## Arms

The app is main at 12fe15e.

| arm | own score, choice of a deck's cards | value to the deck, deck score | fit from |
|---|---|---|---|
| shipped | as shipped | overall | |
| deck-score (last run's fit-55) | as shipped | overall + 0.55 fit | decks of the pair |
| **one-rating** | overall + 0.55 fit | overall + 0.55 fit | decks of the pair |
| **one-rating-trios** | overall + 0.55 fit | overall + 0.55 fit | decks of two or three colors that hold the pair |
| gihwr-only | overall GIH WR alone picks (known worse, power check) | | |

Trio fit pools a card's rate over the pair and the three three-color combinations around it, by copies seen. The rest is as for fit: less
the overall rate, less the average over cards, times n / (n + 1000).

## Data and graders

19 sets, 500 new drafts each (salt `onerating1`). Luck and names decide, facts is shown, as before. Each grader now sees both kinds of
fit side by side, so neither arm is graded by a measure made for the other. The checks are the same as before.

## Verdict (fixed now)

Each arm less shipped is WORKS, REAL BUT SMALL, DROP IT or NOT SETTLED by the [earlier rule](../2026-12-29-pair-value/PROTOCOL.md).
Which arm to offer, on both graders, with 95% intervals:

1. **one-rating**, if it works or is real but small, and is not worse than deck-score by 0.10 or more (lower bound above -0.10). One
   rule in place of four is worth having at no loss.
2. **one-rating-trios** in its place, if that passes against shipped, is not worse than one-rating by 0.10 or more over the 19 sets, and
   either beats it over the 19 sets or beats it over KTK, SNC and TDM (interval above 0).
3. Otherwise **deck-score**, if it passes again. Otherwise none.

Nothing is ported without a yes.

## Known before registering

- What a point of fit is worth a copy by the luck of the draw, the mean of the two halves: KTK pair +0.03, trio +0.28. TDM pair +0.04,
  trio +0.22. HOB pair +0.27, trio +0.26. So trio fit sees something in the three-color sets that pair fit doesn't.
- The steps were tried on HOB and KTK drafts with results dealt at random.

## Limits

- The drafts are new, but the game results that grade them also gave the 0.55.
- With three sets, the KTK, SNC and TDM reading is rough. The app drafts two colors there, and this doesn't change that.

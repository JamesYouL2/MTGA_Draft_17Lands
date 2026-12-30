# Fit, color and rarity, and the drawn gap in one rating (registered 2026-12-29)

## Question

Three changes to how the app rates a card each looked worth having. Do they still add up when the app has all of them?

1. **Fit to the pair** in value to the deck and the deck score: +0.29 to +0.39 ([last run](../2026-12-29-one-rating/RESULTS.md)).
2. **Color and rarity** (PR #345): +0.5, measured without fit ([run](../2026-12-29-lean-and-rarity/RESULTS.md)).
3. **The drawn gap and the opening gap**: new. How much better a deck does when it draws the card than when it doesn't, and how much better
   when the card is in the opening hand. GIH WR also carries how good the card's decks and players are; these mostly don't.

And one open question from the last run: should fit count three-color decks too, now in the deck score alone?

## Arms

The app is main at 12fe15e, which has none of these.

| arm | card's win rates | value to the deck, deck score |
|---|---|---|
| shipped | as shipped | overall |
| **fit** (last run's deck-score) | as shipped | overall + 0.55 fit to the pair |
| **fit-trios** | as shipped | the same, fit from every deck of two or three colors that holds the pair |
| **fit-kinds** | corrected for color and rarity | overall + 0.55 fit |
| **fit-kinds-gaps** | corrected for color, rarity and both gaps | overall + 0.55 fit |
| gihwr-only | overall GIH WR alone picks (known worse, power check) | |

A correction moves all of a card's win rates by the same points, so its fit to a pair stays. The average spell doesn't move. Lands and
estimated win rates aren't corrected, as in PR #345.

**Amounts** come from the other 18 sets: [correction.json](../2026-12-29-lean-and-rarity/correction.json) for fit-kinds,
[ratings.json](ratings.json) for fit-kinds-gaps. On average the second is 0.60 x GIH WR + 0.54 x drawn gap + 0.31 x opening gap, plus
color and rarity. It is scaled so that a point is worth what a point of the fit-kinds rating is. The gaps are pulled to the average by few
games, n / (n + 500) and n / (n + 1500), set from how well the two rating halves agree.

## Data and graders

19 sets, 500 new drafts each (salt `combined1`). Luck and names decide, facts is shown, as before. All three now also see both gaps:
as two more deck facts, and in what luck expects of a card. Checks are the same as before.

## Rules (fixed now)

All on luck and names, both of them, with 95% intervals, mean of 19 sets.

- **Fit:** yes if fit less shipped is above 0.
- **Color and rarity:** yes if fit-kinds less fit is above 0. If no, PR #345 is held back until I know why.
- **Gaps:** yes if fit-kinds-gaps less fit-kinds is above 0 and at least +0.10. It is more to explain and maintain, so it must earn more.
- **Fit from three-color decks:** yes if fit-trios less fit is above -0.10, and above 0 over the 19 sets or over KTK, SNC and TDM.

Nothing is ported without a yes.

## Known before registering

- The gaps were found on these sets' results. On top of GIH WR, color and rarity they tell a card's worth by the luck of the draw better in
  19 of 19 left-out sets, and decks with higher gaps win more (drawn gap in 18 of 19 sets, opening gap in 19).
- **The drawn gap alone fails a stricter check.** With worth from opening hands only, it has the wrong sign in 6 of 8 sets. Next to the
  opening gap it is positive in all 8. That reading leaves out what a card is worth late.
- Late draws could flatter the drawn gap in luck too. Names has no draws in it, which is why both must agree.
- The steps were tried on a few HOB and KTK drafts with results dealt at random.

## Limits

- The drafts are new, but the game results that grade them also gave the amounts, in the other 18 sets.
- fit-trios isn't tried together with the corrections. If both pass, the pair is a guess until measured.
- The average pick was to be an arm. After color and rarity it adds almost nothing, so it was dropped before registering.

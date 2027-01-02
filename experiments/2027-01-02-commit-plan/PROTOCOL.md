# A higher off-color multiplier, and a plan for the deck ahead (registered 2027-01-02)

## Questions

From pack 2 on, the advisor counts a card outside its top two colors for 0.3 of its score. The user asked for two tests:

1. **Is 0.4 or 0.5 better?** Earlier tests compared 0.02, 0.10 and 0.30, and nothing above.
2. **Does it help to commit by what the pool holds and what usually still comes?** The [last test](../2027-01-01-third-color-value/RESULTS.md) priced a third color one pick at a time.
   It lost, mostly in drafts that took such cards and then played two colors.

## The plan

At each pick from pack 2 on, for each pair of colors, each pair with a splash of 1 to 3 cards, and each trio: take the best 23 spells by GIH WR among those held and those still to
come, and subtract what Suggest Deck charges for the colors (splash 1.1, 0.3 a card, 3.3 for three colors, 0.36 a missing fixer). What is still to come is the best
card of those colors in each pack that **150 other drafts of the set** were shown at the same picks (packs/). A card's worth is how much it raises the best of these decks.

A card outside the two colors then scores as the best-scored card of the two does, moved by how much more it is worth, 15 points a standard deviation. This replaces the 0.3 and the
double-pip rule. Cards of the two colors and pack 1 stay as they are. Nothing is fitted or tuned.

- **settled** keeps to the deck that is best on average. A card for another deck counts only if that deck overtakes it.
- **open** takes the best deck of each of the other drafts, as if the drafter knew what comes. It values staying open too much.

## Arms

On 4510b547, the 4.42 release: shipped; **x0.4**; **x0.5**; builds (lower splash charges and a deck for each trio, as before); **settled** and open, both on top of builds;
gihwr-only (known worse, a check).

## Data and graders

19 sets, 2,000 new drafts each (salt `plan1`). As in the last tests: every arm sees the same packs, drafts on one half of a set's games and is graded on the other, by **luck** with colors paid
for and by **names**. Facts and the frozen judges are shown.

## Rules (fixed now)

For **x0.4 less shipped** and **x0.5 less shipped** with 97.5% intervals (2.24 SEs, as two are tried), and for **settled less builds** and **settled less shipped** with 95% (1.96):

- PASSES if over all 19 sets luck and names are both wholly above 0 and facts isn't wholly below 0, and both are above -0.10 in KTK, SNC and TDM (by their own SEs) and in the other 16.
- HURTS if it doesn't gain and either is wholly below 0 over all sets or in either group.
- NO HARM, NO GAIN SHOWN if both stay above -0.10 in both groups. Otherwise NOT SETTLED.

If both multipliers pass, the one with the higher mean of luck and names is offered. settled is offered if it passes against both. Otherwise the 0.3 stays. open is shown only. If a check
in the report fails, no reading is shown. Nothing is ported without a yes.

## Trials before this

14 drafts each in KTK, SNC, TDM and FDN, looking only at picks and colors. No grader was looked at.

- x0.4 changes 0 to 0.4 picks a draft, x0.5 0.2 to 0.9, settled 1 to 3.5, open 2 to 6. None of the new versions' 224 drafts went beyond two colors.
- At the start of pack 2 the plan's value is off from that of the final pool by -0.04 to +0.08 SDs of GIH WR a spell on average in the four sets, and by about 0.1 in a single draft.
- settled played 41 of the 49 off-color cards it took, open 59 of 110. The price of the last test got 45% to 50% of them played in KTK, SNC and TDM.

## Limits

- It plans by GIH WR alone. A drafter that did so for every pick lost to the app before, so it only prices leaving the two colors.
- The plan uses real packs of other drafts, which the app doesn't have. If settled passes, a port needs a table of what comes at each pick, and its own check.
- A splash's cards and the pair's may come from the same pack in the plan, which makes splashes look slightly better than they are.

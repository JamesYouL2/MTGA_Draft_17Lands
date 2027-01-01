# Can the advisor draft three colors when they pay? (registered 2027-01-01)

## Question

Suggest Deck builds better decks from players' pools with [lower splash charges](../2027-01-01-splash-refit/RESULTS.md) and
[a deck for each three-color family](../2027-01-01-more-families/PROTOCOL.md). The advisor itself stays at two colors: from pack 2 on, a card
outside the top two counts for 0.3 of its score, whatever the pool looks like. **What does it draft, and how well, if the limit comes from the
decks the pool could become and not from a fixed rule?**

## Arms

Drafted with 4510b547, the 4.42 release. Each arm adds one thing to the one before.

| arm | what it is |
|---|---|
| shipped | 4.42 |
| **builds** | splash charges 1.1, 0.3 and 0.36, and a deck for each of the ten families, kept only if it really has three colors. For Suggest Deck and for value to the deck, which share the list |
| **modeled** | builds, and the chance that the final deck can cast the card in place of the 0.3, of the double-pip rule and of no penalty in pack 1 |
| **cheap** | modeled, with a third main color at 0.5 deck score points, not 3.3 |
| gihwr-only | picks by GIH WR alone (known worse, a check) |

### The chance that the final deck casts a card

With the card in the pool, score every deck the pool could become (pairs, pairs with a splash, three colors, four or more), filled up with average
cards for the picks still to come. The chance that each is the final deck is a softmax of those scores. A card's multiplier is the summed chance of the
decks that cast it. Five numbers are fitted, on 200 players' drafts a set: how many average cards a pick to come is worth, how wide the softmax is at the
end and at the start, and how much the packs to come favor a splash, three colors and more. The target is whether the best deck of the player's final pool, as
Suggest Deck ranks them, casts each card of the pack. **Each set uses a fit on the other 18 sets.**

### Why a cheap third color

The graders disagree about what a third color costs. With three or more fixing cards, [the third color test](../2027-01-01-third-color/RESULTS.md) had it
at about 17 points of GIH WR in all on names and 3 to 4 on luck. The app's 3.3 is above both. A trial of 10 drafts in KTK and SNC ended in two
colors every time under modeled, and at no charge at all in two drafts out of ten in three colors. So modeled may hardly draft three colors, and cheap is there to have such drafts to grade. 0.5
is luck's price on the deck score's scale.

## Data and graders

19 sets, 1,000 new drafts each (salt `picks1`; the fit has its own, `lanes1`). Every arm sees the same packs, drafts on one half of a set's games and is graded
on the other. The graders are those of the splash drafts run, on the same copy of the app (d799321d): **luck** with colors paid for, and **names**. Facts
and the frozen judges are shown. DMU pays the other sets' price for a mulligan.

## Rules (fixed now)

All on luck and names, 95% intervals (1.96 SEs). The three-color sets are KTK, SNC and TDM, by their own SEs.

**builds, less shipped**, mean of the 19 sets: NO HARM if both intervals are above -0.10.

**modeled, less builds; cheap, less modeled**:

- PASSES if in the three-color sets both are wholly above 0 and facts isn't wholly below 0, and in the other 16 both are above -0.10.
- HURTS if it doesn't gain and either is wholly below 0 in either group.
- NO HARM, NO GAIN SHOWN if both stay above -0.10 in both groups. Otherwise NOT SETTLED.

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| modeled passes | builds and modeled together |
| cheap passes too | the cheap third color with them, after a test of it on players' pools |
| modeled does no harm but shows no gain | the choice is the user's: it takes out three fixed rules and puts in a fitted model |
| neither, and builds does no harm | the lower charges and the families' decks |
| builds hurts | both for Suggest Deck only |

Also shown: how many decks have a splash or a third color, next to the players' own, and how often the fitted chances came true.

Nothing is ported without a yes.

## Limits

- The fit learns from players, who end in three colors more often than the app.
- Cheap uses the fit made at today's price of a third color.
- The drafts are new, the games that grade them are those of earlier runs. Names learned three colors from players who chose them.

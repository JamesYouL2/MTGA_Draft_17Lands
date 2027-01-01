# When does a third color pay? (registered 2027-01-01)

## Question

[The three-color test](../2027-01-01-three-colors/RESULTS.md) didn't settle three colors against two. Split afterwards by the colors drafted,
three colors looked good in one family of a set and mostly not in the others: green-white-blue in SNC (+4.3 on luck, +1.3 on names),
white-black-green in KTK (+3.8, +0.7). Those are also each set's best families on 17Lands. **How much must a third color add to pay for its mana, and does a rule
designed on SNC pick the right decks in other sets?**

Nothing is drafted. Every deck compared is built from the same pool.

## Sets

| set | what for |
|---|---|
| SNC | designs the rule |
| KTK, TDM | confirm it: 85% and 78% of their games are played with three colors or more |
| FRA | shown: the one other set whose families win about as much as its two-color decks (24% of games) |
| all but those first three | the rule must do no harm |

TDM's split by family hasn't been looked at in our own results. KTK's has, in simulated drafts.

## Decks

The app is d799321d: 4.41 with fit to the pair (#347).

- **Shipped**: Suggest Deck's first deck.
- **Family 1, 2, 3**: the best three-color deck of the pool in each of its three best families. They come from the three-color test's deck builder, by GIH WR
  less what the mana costs, with at least 4 cards of each color. It knows nothing of how strong a family is.
- **Two** and **weaker** are the splash test's check.

## Pools and graders

As in [the splash refit](../2027-01-01-splash-refit/PROTOCOL.md): up to 2,000 players' pools and 500 of the app's a set. Players' pools decide. Luck with colors
paid for, names and facts, each fit on the half of a set's games the deck wasn't built on.

## The price and the rule

Over the three-color decks of players' pools where Suggest Deck has two colors or a splash, and 17Lands has a win rate for both:

    points of game win rate = worth x (GIH WR added, summed over the cards)
                            + strength x (the family's win rate on 17Lands less the pair's)
                            - a price by fixing cards (0 to 2, 3 or 4, 5 or more)
                            - a price for each card of the third color past 4

It is fitted twice, to luck at 0.7 of its charge for stranded spells (nearer the true cost) and to names. **The rule builds three colors when both fits say
more than 0**, in the family with the highest lower one. There are two rules:

- **design**: fitted on SNC alone
- **others**: fitted on all sets but the one it is used in

## Verdicts (fixed now)

For each rule, its decks less Suggest Deck's over every player's pool:

1. **CONFIRMED** if luck (at the full charge) and names are both above 0 in KTK and in TDM, their mean over the two is above 0 by 2.24 SEs
   (95% over two rules), and facts isn't below 0 by 1.96. **HURTS** if luck or names is below 0 by 1.96 SEs. Otherwise **NOT CONFIRMED**.
2. **No harm** if in the other 16 sets luck and names both stay above -0.10 (95% intervals), on players' pools and on the app's.

Where Suggest Deck already has three colors or more, about half of KTK's pools in the trial, the rules keep its deck. The report shows how those
decks do against the best two-color one; it decides nothing.

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| a rule is confirmed and does no harm | three-color decks by that rule in Suggest Deck, and a drafting test of it for the advisor |
| confirmed, but harm elsewhere | the same, only in sets where most games are three colors, after a test of that line |
| neither is confirmed | nothing |

If both rules qualify: others, unless design less others is above 0 on luck and names. Nothing is ported without a yes.

## Limits

- Names learned three colors from players who chose them, and a family's win rate on 17Lands also reflects who plays it.
- 17Lands' win rates by family cover all games of a set, the grading half too.
- One set designs the first rule, and its family strength rests on five families.
- The pools were used in the splash refit, for another question.

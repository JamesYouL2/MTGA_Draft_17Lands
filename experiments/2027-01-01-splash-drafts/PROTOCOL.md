# Do the lower splash charges harm the advisor's drafts? (registered 2027-01-01)

## Question

[The refitted charges](../2027-01-01-splash-refit/RESULTS.md) build better decks from players' pools: +0.27 on luck and +0.12 on names, in
all 19 sets. The deck score also values each card for the advisor's picks, so a port would change drafts as well. **Do drafts get worse?**

## Arms

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | splash | each splash card | each missing fixer |
|---|---|---|---|
| shipped | 1.5 | 0.4 | 2.5 |
| everywhere | 1.1 | 0.3 | 0.36 |

Everywhere changes three numbers in the deck score's weights, for picks and for decks, as the port would. **Gihwr-only** picks by overall GIH
WR alone (known worse, a check).

## Data and graders

19 sets, 1,000 new drafts each (salt `splash1`). Every arm sees the same packs, drafts on one half of a set's games and is graded on the other.

- **Luck** with colors paid for, as in [the three-color test](../2027-01-01-three-colors/PROTOCOL.md). Without that charge it would favor
  splashes. Its full charge is 1.3 to 1.5 times too high, so it is strict here.
- **Names**: the deck model with cards, colors and player.
- Facts and the frozen judges are shown, and decide nothing.

Each set's ratings, games and prices are those of the last runs. DMU pays the other sets' price for a mulligan.

## Rule (fixed now)

Everywhere less shipped, mean of the 19 sets, on luck and names:

- **NO HARM** if both 95% intervals (1.96 SEs) are above -0.10.
- **HURTS** if that fails and either interval is wholly below 0.
- Otherwise **NOT SETTLED**.

The bar is the one that earlier removals had to clear. If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| no harm | the PR: three numbers in the deck score |
| hurts, or not settled | the new charges for Suggest Deck only, or nothing |

Nothing is ported without a yes.

## Limits

- No gain is expected: the app rarely holds off-color bombs, and its own pools changed 1.2% of their decks.
- The drafts are new, but the games that grade them are those of earlier runs.

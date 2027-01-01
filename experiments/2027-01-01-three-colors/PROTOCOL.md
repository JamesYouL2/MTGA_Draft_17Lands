# Three colors or two (registered 2027-01-01)

## Question

The app drafts two colors in every set. **In the sets where most players play three, would it win more by drafting three?**

## Sets

From 17Lands' deck color page (Premier Draft, all dates, splashes counted with the two-color decks), read 2027-01-01:

| set | games with three or more colors | win rate, two | win rate, three or more | gap |
|---|---|---|---|---|
| KTK | **85%** | 55.6% | 54.2% | -1.4 |
| TDM | **78%** | 56.3% | 54.3% | -2.0 |
| SNC | **66%** | 56.3% | 54.9% | -1.4 |
| DMU | 45% | 57.2% | 55.5% | -1.7 |
| FRA | 24% | 54.8% | 53.4% | -1.4 |
| the other 14 | 3 to 23% | | | -2.0 to -6.1 |

**Two colors wins more in all 19 sets**, so no set qualifies on win rate alone. Win rates can mislead here, since who plays what isn't
random. The test uses the three sets where most games are played with three or more colors. Their gaps are also among the six smallest.

## Arms

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | what it drafts |
|---|---|
| shipped | the app |
| two | the simple drafter (drafter.py), kept to two colors |
| three | the same drafter, kept to three: at least 4 cards for each color |
| free | the same drafter, choosing two colors, a splash or three |
| gihwr-only | picks by overall GIH WR alone (known worse, a check) |

The simple drafter picks as the app does, but values each deck by its cards' GIH WR less what its colors cost. So the only difference
between "three" and "two" is the number of colors. Lands that make its colors count too. Everything it knows comes from the half of the
games that don't grade it.

## Data and graders

1,500 new drafts a set (salt `three1`). Every arm sees the same packs, drafts on one half of a set's games and is graded on the other.

- **Luck**: each spell's worth by the luck of the draw, now **with colors paid for**. Earlier runs had no such charge, so this grader read
  +4 to +7 for three colors and couldn't be used. Which of its lands a deck draws is luck too. So a game's spells that lack a color,
  less what that deck averages, say what lacking a color costs, whoever plays and whatever the deck. Mulligans and tapped lands are
  charged as well.
- **Names**: the deck model with cards, colors and player.
- **Facts** and the frozen judges are shown. Facts can only block a pass.

**The mana charge is set high on purpose.** Games that go badly end sooner, so counting at the end overstates the cost. On simulated games
with a known cost ([stopping.py](stopping.py)) it read 1.3 to 1.5 times too much. Luck charges that full price, so a gain for three colors isn't due to cheap mana.
The drafter itself uses 0.7 of it. The report also shows luck at 0.7.

## Rules (fixed now)

1. **Three less two, in each set** (2.39 SEs: 95% over three sets):
   - *three colors win more*: luck and names are both above 0, facts isn't significantly below 0 (1.96 SEs), and three also reads above
     the shipped app on luck and names;
   - *two colors win more*: luck and names are both below 0;
   - otherwise *not settled*.
2. A set is *not settled* whatever the readings if names misjudges three-color decks. Fit on one half of players' decks and tried on the
   other, its error on three-color decks less its error on two-color decks must be within 1 point, or within 1.96 SEs of 0.
3. **Free less two**, mean of the three sets: *passes* if luck and names are both above 0 (1.96 SEs) and facts isn't significantly below.
   The SE is the larger of the one within sets and the one from how much sets differ.

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| free passes | the mana charge in the app's value to the deck, tested on all 19 sets before a port |
| three wins in a set, free doesn't pass | a design for when the app should go three colors, as its own test |
| two wins, or not settled | nothing: the app stays at two colors |

Nothing is ported without a yes.

## One change after the run, before any reading was seen (2027-01-01)

The report stopped at "the three-color drafter's decks are three colors": 4 or more spells outside the top two colors on average, in every
set. KTK had 5.1, SNC 4.7, TDM 3.8. On a quarter of TDM's drafts, 76% of the decks had 4 or more. The drafter mostly takes the 4 it must, so
the pools that can't give 4 of a third color bring the mean under 4.

The bar stays. It now counts set by set: **TDM's three less two gets no verdict**, and its readings are shown. KTK and SNC are judged as
registered, still at 2.39 SEs. Free less two doesn't use those decks, so it is judged on all three sets as registered. Every other check had
passed.

## Known before the run

A rougher try on 2026-12-29 (500 drafts a set, unregistered) read three less two at +1.3 (0.4) in KTK, +1.4 (0.3) in SNC and -0.4 (0.4)
in TDM on names, and +0.5, -0.1 and 0.0 on facts. Mana prices were tried on KTK's games while this was built: about 7.3 points a spell
stranded by the end and 2.3 more in the opening hand. The check in rule 2 was also seen there: both graders are within 0.2 points on
players' two-color and three-color decks. Nine drafts were built and graded to test the code, with results dealt at random, so no
reading of the new drafters has been seen.

## Limits

- Names learned three colors mostly from players who chose them, and in KTK only 5% of games are played with exactly two.
- A mana rock or a creature that makes mana isn't counted as a source, so decks with many are charged too much.
- "Three" must go to three colors in every draft. A drafter that does so only with the right packs should do better.
- The drafts are new, but the games that grade them are those of earlier runs.

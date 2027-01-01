# Does a splash make a better deck? (registered 2027-01-01)

## Question

The app almost never splashes: 0.3% of its decks in simulated drafts, and 17 of 783 off-color bombs in its pools were played. The deck
score charges a splash 1.5 points, 0.4 more for each splashed card, and 2.5 for each fixing card short of two. So a lone bomb has to be
about 3.6 SDs better than the card it replaces. Those charges average over all the splashes players make. **Is a splash worth it when
the card is good enough, and is the charge too high?**

Nothing is drafted here. Every deck compared is built from the same pool.

## Decks

The app is d799321d: 4.41 with fit to the pair (#347).

| arm | deck |
|---|---|
| two | the app's best build of two colors, no splash |
| splash-1, -2, -3 | that deck with its worst 1, 2 or 3 spells swapped for the best splash cards of one color, and the lands the app's own splash build gives |
| shipped | Suggest Deck's first deck |
| half, none | Suggest Deck with half of the three charges, and with none |
| weaker | two without its three best spells (known worse, a check) |

A splash card has one off-color symbol, its color has a source in the pool, and it is rated above the card it replaces. That is the app's
own rule. A pool with no such cards keeps its two-color deck, and doesn't count as a splash. Nor does a pool with fewer than 23 spells in
two colors, where a splash would fill a hole.

## Pools and graders

19 sets, 1,000 drafts each, those of the combined-version run (52940799385). Each gives two pools: the one the shipped app drafted and the
one the player ended with. The app passes most off-color bombs, so the players' pools show more of what a splash can do.

Graded as in [the three-color test](../2027-01-01-three-colors/PROTOCOL.md): built on one half of a set's games and graded on the other.

- **Luck**: each spell's worth by the luck of the draw, less what the deck's colors cost it, also by the luck of the draw. The charge for
  stranded spells is 1.3 to 1.5 times too high, so the report also shows luck at 0.7 of it.
- **Names**: the deck model with cards, colors and player.
- **Facts** is shown, and can only block a pass.

## Rules (fixed now)

Main group: **one splash card, a bomb (GIH WR 1.5 SDs or more above the average card), in a deck with two or more fixing cards**. SEs come
from how much the sets differ.

1. A splash **pays** if luck, at the full charge, and names are both above 0 (1.96 SEs). It **loses** if luck at 0.7 of the charge and
   names are both below 0. Otherwise it is *not settled*. A group needs 200 decks.
2. **Half** and **none**, less shipped, over every pool, mean of the 19 sets: each *passes* if luck and names are both above 0 (2.24 SEs:
   95% over two arms), and facts isn't significantly below.

The other groups, by splash size, best card and fixing, and by the change the deck score sees, use rule 1's words as a guide. There are
many of them, so one that stands out alone is a lead, not a finding.

If a check in the report fails, no reading is shown.

| what happens | what to offer |
|---|---|
| half or none passes | that charge (the better one on its lower grader if both pass), tested in drafts before a port |
| neither, but one bomb pays | a charge that depends on the card and the fixing, fitted to these readings and tested on new pools |
| one bomb loses, or nothing is settled | nothing: the charge stays |

Nothing is ported without a yes.

## The exchange rate (added 2027-01-01, while the run was going and before any reading was seen)

The question behind this one: **how much GIH WR must a splash add to pay for its mana?** [break_even.py](break_even.py) fits, over all the
splash decks:

    points of game win rate = worth x (GIH WR of the splash cards less the cards they replace, summed) - cost

with one worth and a cost for each number of splash cards (1, 2, 3) and of fixers (0 or 1, 2, 3 or more). Break-even is cost / worth. It is
set beside what the deck score asks now. Ranges are 95%, from drawing whole sets again.

This is the main number to report. It decides nothing by itself: rule 2 and the table above still say what to offer. If a fitted charge is
the offer, these costs are it: **the larger of luck at 0.7 and names** in each cell, then tested on new pools.

## One fix after the run, before any reading was seen (2027-01-01)

The report stopped at its check on what a mulligan costs: DMU read -5 and -1 points, the other 18 sets -13 to -16. DMU's public games leave
mulligans out: 0.15% of its first 150,000 games have one, against 10% in SNC and 9% in BRO. So DMU can't price a mulligan, and its splash
decks paid nothing for extra ones. DMU now pays the other 18 sets' average (0.0273 more mulligans for each spell stranded in a random hand,
14.77 points each), and only DMU was read again, on the run's own decks. Every other check had passed.

## Known before the run

The code was tried on 320 KTK pools with results dealt at random for names and facts, and luck's readings blanked. How often the decks
differ was seen: with no charge Suggest Deck changes about two thirds of them, with half about a fifth.

## Limits

- Names learned splashes from players who chose to make them.
- A land is the only source that counts for stranded spells. A creature or Treasure that makes mana isn't, so luck charges decks with
  those too much.
- The app's splash build gives the splash two basics at most. A better split of lands could make a splash cheaper.
- Two pools of a draft, and up to three splash sizes of a pool, aren't independent. SEs by set allow for that.

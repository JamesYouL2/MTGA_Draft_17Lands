# Which judge do drafters' results side with in TDM and SNC? (registered 2026-12-20)

## Question

On fresh pools, judges C, C+ and D rate bestC+ above the app's top-rated deck, and
the deck score judge rates it below (`../2026-12-20-multicolor-confirm/RESULTS.md`).
What do real game results say about that switch?

## Decks

Every 40-card deck in the two Premier Draft dumps from a draft the judges weren't
trained on: 48,476 TDM decks (238,234 games) and 91,298 SNC decks (461,400 games).
Their facts are read as the confirmation run read its decks: ratings from the half
of drafts the deck isn't in, the top two colors main and the rest a splash, missing
spells charged by the pool's own size (`facts.py`).

## Reading

For each set, a logistic regression of every game's result on:

- all 42 deck facts that any of the linear judges reads, the deck score among them;
- play or draw, and the player: 17Lands' win-rate, games-played and rank buckets.

**The reading** is what that model says about the average switch: its slopes times
the mean change in the facts from the top-rated deck to bestC+, over all the
confirmation run's pools (zero where the deck stays), in points of game win rate.
The slopes are fitted here, on these results, not taken from any judge. If the deck
score were right, only its own slope would matter and the reading would be its
−0.52 or −0.38. Standard errors are clustered by draft.

| per pool | deck score says | C says | C+ says | SE expected |
|---|---|---|---|---|
| TDM | −0.522 | +0.393 | +0.548 | 0.066 |
| SNC | −0.384 | +0.335 | +0.441 | 0.045 |

The switches split into **color added** (a splash or a main color added, 15.4% of
TDM pools and 19.8% of SNC's) and **other** (20.2% and 13.5%). The two parts add
up to the whole.

## Rule

- **Results side with bestC+** if, in TDM and in SNC, the reading is at least +0.10
  and its 95% lower bound is above zero.
- **Results side with the deck score** if, in both, the 95% upper bound is below zero.
- Anything else is **not settled**, and the app's ranking stays.

Each part, color added and other, is read by the same rule. A port may only make
the kinds of switch that pass on their own.

**Strong or weak.** Better players may build different decks, and the buckets may
not catch all of it. A pass is **weak** if it wouldn't survive a hidden lean as
large as the one the buckets remove: that is, if the reading less the drop from
adding the player controls is not above zero, in either set. A weak pass supports no
port by itself.

## Reported beside it, with no part in the verdict

- The reading on decks of three or more colors alone.
- **The slope between the judges:** results on the deck score judge's log-odds plus
  g times (C's less the deck score's). g = 1 is C, g = 0 the deck score.
- The reading without player controls.

## Checks before any reading

1. The number of decks and games is as above, and every deck has its result.
2. With results dealt at random between decks, 100 times a set, the readings average
   zero and spread as widely as their standard error says, both within about three
   standard errors (`calibrate.py`, run before the real reading).

   This check was first written as one deal within 3 SEs. The first of three deals
   read 3.2 SEs in TDM, so before any real reading it was replaced by the whole
   distribution: mean z −0.13 and −0.08, spread 1.07 and 0.99 (TDM and SNC). The
   standard errors hold, and that deal was chance.

## Known before registering

- The facts, how many games each deck played, the switches and both judges'
  readings. The results file was written with the facts but has not been opened.
- One deck in four of these with three or more colors was in the mana outcome check,
  which related results to lands, not to this switch. It found better lands going
  with better players.
- C was trained on other drafts from these same two sets, and beat the deck score
  judge there. Agreement on new drafts is expected to some degree.

## Limits

- Drafters weren't assigned their decks. This is the main limit: the sample is large
  enough that the standard error is not.
- The model is linear in the facts, as C and C+ are. bestC+ was also picked by such a
  model, so the test favors neither judge's slopes but does share C's form.
- The facts are averages over a deck. Two decks with the same facts count as equal.

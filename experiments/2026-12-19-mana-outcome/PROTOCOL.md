# Do better lands win more? Outcome check of the protected land search (registered 2026-12-19)

## Question

The protected land search (M3, `../2026-12-19-mana-allocation-guarded/`) makes
the app's decks of three or more colors easier to cast: their spells are payable
1.76 points more often. How much game win rate is that worth?

## How it is measured

Drafters' decks with the same kind of spells have better and worse lands. For
each deck, its **shortfall** is the payable share after M3's search, started from
the drafter's own lands and pool, less the payable share before it. A logistic
regression of each game's result on the shortfall holds fixed:

- the set, and play or draw;
- the player: 17Lands' win-rate, games-played and rank buckets;
- the spells: the 24 spell facts of judge C, the second judge's 9 composition
  terms, the land count. Card ratings come from the half of drafts the deck
  isn't in;
- how good M3 can make the deck's lands, and its square, so a deck isn't marked
  down for being hard to cast at all.

**The gain** is the slope times 1.757 points, what M3 adds to the app's decks in
the E3 rerun, in points of game win rate. Standard errors are clustered by draft.

## Data

One deck in four by the hash of its ID (salt `mana-outcome`), from all 19
Premier Draft dumps: decks of exactly 40 cards whose spells have three or more
colors. About 308,000 decks and 1.4 million games. The search, hands and seeds
are those of the E3 rerun; the app copy is `41df69d` (4.36 with the simulator
fixes).

## Rule

**Pass** if the gain is at least **0.2 points** and its 95% lower bound is above
zero. Otherwise the app keeps its current land allocator, recorded as

- *below the bar*, if the 95% upper bound is under 0.2;
- *undecided*, if not. An undecided result isn't rerun on more decks without a
  new registration.

With the expected standard error of 0.07, the chance of a pass is:

| true gain | 0 | 0.1 | 0.2 | 0.3 | 0.4 |
|---|---|---|---|---|---|
| passes | 0.2% | 8% | 50% | 92% | 99.8% |

A pass allows a small PR that runs the search on the decks the app shows, checked
to pick the same lands as the version measured here. It needs the two simulator
fixes merged first.

## Checks before any reading

If one fails, the report shows no reading:

1. every shard of every set is present;
2. between 250,000 and 370,000 decks, none twice;
3. at most 5% of any set's decks skipped;
4. decks also in the power run (`reference.json`) read the same to 1e-6.

## Reported beside it, with no part in the verdict

- **Balance:** how much better, by their own win rate, players with better lands
  are. The gain holds that win rate fixed, but what the buckets miss could lean
  the same way. If this is more than half the gain, a pass is written up as weak.
- The gain without the player controls, without the ceiling control, and on
  turn-3 castability.
- Win rate by size of shortfall, to see whether it falls steadily.
- Each set alone, and the gain with each set left out.

## Known before registering

- The spread of the shortfall on 2,850 of these decks' kind
  (`../2026-12-19-mana-outcome-power/`), read without results.
- Phase 1: land facts improve a judge of real games, so lands do matter. How much
  M3's changes are worth was not looked at.
- A trial of this code on 268 TMT decks, with results shuffled between decks.
- The bar and the size were set with the user before any result.

## Limits

- Drafters weren't assigned their lands. Those who build better mana may also
  play better in ways the controls miss.
- A point of payable share is taken to be worth the same at every size, and the
  same in the app's decks as in drafters'.
- The player's win-rate bucket includes these games, which can hide a little of
  the gain.

## Run

`workflow.yml` is copied to `.github/workflows/mana-outcome.yml` once the
off-color run has finished, so the two don't compete for runners.

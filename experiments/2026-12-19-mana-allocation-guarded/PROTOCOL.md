# The land search with expensive spells protected (E3 rerun, registered 2026-12-19)

## Why

E3 (`../2026-12-19-mana-allocation/`) searched for better lands with the spells
and land count fixed. Its wider search, M2, raised turn-3 castability by 1.48
points on decks with three or more colors. It failed because spells of mana
value 5 or more got harder to pay for (-0.35 points, limit 0.25). This reruns
it with that cost ruled out inside the search.

## Variants

| | lands |
|---|---|
| M0 | what 4.36 built |
| M3 | M2's search, but a change is passed over for the next best if it takes the payable share of 5+ spells below the starting deck's |
| M2 | E3's search unchanged, for comparison only |

The 5+ share is checked on 10,000 hands with its own seed. Everything else is
E3's: the app copy, one-land changes worth at least 0.1 points, at most 8, the
readings on 20,000 separate hands.

## Data

Decks E3 didn't use, from the same random order: the next 400 a set with three
or more colors and the next 200 with two colors. Six sets (BLB, EOE, FDN, HOB,
NEO, TLA) have no unused deck with three or more colors, so that part rests on
13 sets. Sets with fewer than 30 are left out of a group, as before.

## Rule (E3's, for M3 against M0)

1. on decks of three or more colors, turn-3 castability is at least +0.5
   points, at 3 SEs or more;
2. on those decks, no other reading is worse by more than 0.25 points;
3. on two-color decks, turn-3 castability is at most 0.1 points lower.

As in E3, a pass is not a port. It goes on to an outcome check on human decks,
with its own registration. A fail ends this line: the allocator stays.

## Known before registering

E3's results on other decks of the same sets. They chose this variant, which is
why the decks are new. No reading of M3 was looked at.

## Limits

- E3's: one simulator drives the search and the judging.
- The 5+ floor is checked on sampled hands, so a small loss can slip through.

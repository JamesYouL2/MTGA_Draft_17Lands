# Better lands with the spells fixed (E3, registered 2026-12-19)

## Question

Suggest Deck picks basics with hand-written source targets
(`calculate_dynamic_mana_base`) and takes nearly every on-color nonbasic in
the pool. With the spells and the number of lands fixed, can a search find
lands that cast the same spells more reliably?

## Variants

| | lands |
|---|---|
| M0 | what 4.36 built |
| M1 | M0 with basics exchanged for other basics |
| M2 | M0 with any land exchanged for a basic or an unused nonbasic from the pool |

M1 and M2 take the best one-land change, again and again, until none adds 0.1
points (at most 8 changes). Basics are limited to colors the spells use.

**What the search maximizes is not what it is judged on.** It maximizes the
payable share: over turns 2 to 6, the share of spells in hand with mana value
up to the turn that the mana in play could pay for. The app's castability looks
only at 2- to 4-drops on curve, so maximizing that would starve a late splash.

## Data

Each pool's top-rated deck from the corrected 2A (run 50419793772): the first
400 decks with three or more colors and the first 200 with two colors per set,
in a fixed random order, all 19 sets. No judge is used, so KTK and TMT count.
Most sets have few three-color decks; sets with fewer than 30 are left out.

The app copy is 4.36 plus the two simulator fixes (fork branch
`fix/simulator-tapped-lands`, 41df69d). The allocator in it is 4.36's.

The search uses 1,000 hands with one seed. All readings use 20,000 hands with
another.

## Readings

From the app's simulator: castability on turns 2, 3 and 4, curve-out, turn-3
color screw. From the payable share at the test seed: all spells, removal
spells, and spells of mana value 5 or more. Paired by deck, equal weight per
set. Screw, flood and removal drawn can't change with the land count fixed.

## Rule (fixed now)

A variant passes if, against M0:

1. on decks of three or more colors, turn-3 castability is at least **+0.5
   points**, at 3 SEs or more;
2. on those decks, no other reading is worse by more than 0.25 points;
3. on two-color decks, turn-3 castability is at most 0.1 points lower.

M2 is chosen over a passing M1 only if it adds another 0.25 points at 3 SEs.

## What a pass means

Not a port. The simulator says how often spells can be cast, not how much that
wins. A pass goes on to an outcome check on human decks: with the spells held
fixed, did decks whose lands scored higher on this measure win more? That gets
its own registration, with the size of gain that would be worth shipping.

## Known before registering

A smoke run on 18 MSH decks, for timing only; its readings weren't looked at.

## Limits

- The same simulator drives the search and the judging, with a different
  measure and seed. A fault in how it reads lands would flatter both.
- M2 may drop a land kept for its ability; how many nonbasics it adds or drops
  is reported.
- The search takes about half a second a deck, so a port would run it only on the
  decks shown.

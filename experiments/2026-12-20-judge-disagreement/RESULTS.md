# Which judge do drafters' results side with in TDM and SNC? Results

**Verdict: with bestC+, strongly, in both sets and for both kinds of switch.** On
fresh drafters' decks, real results say the switch from the app's top-rated deck to
bestC+ is worth **+0.59 points** of game win rate per pool in TDM and **+0.54** in
SNC. The deck score judge had said −0.52 and −0.38.

2026-12-20, run locally: 48,476 TDM and 91,298 SNC decks, 699,634 games, none from a
draft the judges were trained on. Every check passed. Tables:
[reports/report.md](reports/report.md).

| switch | set | deck score says | C says | **results say** (SE) | 95% |
|---|---|---|---|---|---|
| all | TDM | −0.522 | +0.393 | **+0.588** (0.063) | +0.464 to +0.713 |
| all | SNC | −0.384 | +0.335 | **+0.535** (0.042) | +0.453 to +0.618 |
| color added | TDM | −0.312 | +0.192 | **+0.298** (0.042) | +0.215 to +0.382 |
| color added | SNC | −0.262 | +0.237 | **+0.401** (0.040) | +0.322 to +0.479 |
| other | TDM | −0.210 | +0.202 | **+0.290** (0.032) | +0.227 to +0.354 |
| other | SNC | −0.122 | +0.098 | **+0.134** (0.026) | +0.083 to +0.186 |

These are per pool, with zero where the deck stays. Where the deck changes, about a
third of pools, the reading is some +1.6 points.

## How strong this is

- **Not explained by the player controls.** Adding them takes TDM from +0.651 to
  +0.588 and SNC from +0.593 to +0.535. A hidden lean as large as that drop would
  still leave about +0.5. In the mana outcome check the same controls removed two
  thirds of the gain.
- **It holds on decks of three or more colors alone:** +0.729 (0.078) in TDM and
  +0.462 (0.055) in SNC.
- **Between the two judges, results sit at C.** On a line where 0 is the deck score
  and 1 is C, they read 1.04 (0.04) in TDM and 1.24 (0.03) in SNC. C is a little too
  cautious in SNC.
- The standard errors were checked on 100 random deals of the results a set.

## What it does not show

- Drafters weren't assigned their decks, and something the buckets miss could still
  lean the same way. It would have to be about nine times what they remove.
- The reading is an average over the switches, from a model linear in deck facts. It
  doesn't say that every switch is good, or where adding a color stops paying.
- TDM and SNC only. Other sets' gaps for bestC+ were smaller, and in some the first
  experiment read about zero on C.
- The app's mana simulator still shows more color screw for these decks, +7 points
  on turn 3 where SNC adds a main color. The results include what that costs.

## What follows

The disagreement is settled for these two sets: the deck score charges too much for
extra colors there, or credits too little of what they bring. That allows a port to
be designed for both kinds of switch. It is not one: shipping C+ as a second ranking
would be one way, and correcting the deck score's color terms a simpler one. Either
needs its own registration, with the other 17 sets as a guard against harm.

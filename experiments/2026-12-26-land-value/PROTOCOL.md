# What is a nonbasic land worth? (registered 2026-12-26)

The judges that grade simulated decks can't price lands well. The credit used since December,
0.428 x (the land's IWD + 1.84) win-rate points a copy, gives an average dual +0.6 to +0.7.
IWD compares games where a card was drawn with games where it wasn't, so it mixes in how long
games last and who plays the card. That credit decided how the [replacement
level](../2026-12-25-replacement-level/RESULTS.md) run read, and the advisor drafts about one land
fewer than it did before value to the deck, which nobody could say was good or bad.

## Method

Which of a deck's lands are in the opening hand is chance. Among one deck's opening hands with L
lands, the number of duals averages L x duals / lands, whoever plays it and whatever else is in
it. So the wins are regressed on the number **above that average**, and likewise for the lands
drawn later, given how many were drawn and what the hand left in the deck. Nothing about player
or deck needs controlling. Each kind of land is measured against the deck's basics.

**Value a copy** = share of copies in the opening hand x effect there + share drawn later x
effect there. It is what replacing one basic with that land does to the deck's win rate, with the
spells unchanged.

Games: all of a set's Premier Draft games, 14 to 20 lands, no mulligan. Win rate is first
adjusted for the player's bucket, play or draw and the number of lands in hand (only noise). SEs
are clustered by draft; sets get equal weight.

Kinds, by what the land makes for that deck: **dual** (both main colors), **fetch** (searches for
either), **one** (one main color, with some other use), **splash** (one main color and the splash),
**none**. Decks: two colors; two and a splash; three.

**Check of the method** ([tests](tests/test_value.py)): in simulated games where the leader can
end the game early, it recovers the true value a copy, also when a land is good early and bad late.

## Known before registering

HOB and TMT were used to build it: a dual is worth +1.4 (0.3) in the opening hand and -1.5 (0.3)
drawn later, -0.10 (0.10) a copy. Those two sets are left out of the means. The other **17
sets** haven't been read.

## What is decided

On the 17 sets, two-color decks without a splash:

1. **Judge.** If the 95% interval of a kind's value a copy, widened upward by the keep bound (below),
   leaves out today's average credit for those lands, the new value replaces it. The credit becomes
   one number a kind; if lands of a kind differ beyond chance *and* the slope on IWD is 2 SEs
   from zero, it is the kind's mean plus that slope times the land's IWD over the kind's mean.
2. **Advisor.** If a dual's interval, widened the same way, is below +0.20 points, deck value needs no
   land term: a dual isn't worth a playable (one SD of one card's win rate is about 0.65 points).
   If it is above +0.20, a term with the measured value gets its own test. Otherwise undecided.
3. **Re-read.** With a new credit, replacement value's stage 2 and the replacement level run are read
   again on their saved drafts, with their own rules and only the credit changed.

**Amended 2026-12-26, before any of the 17 sets was read:** the user set the advisor's bar at 0.20
points (it was 0.15). The re-read is also done with a flat +0.20 for every dual and fetch, as a second
reading that decides nothing.

Splash and three-color decks are reported; the deck score already prices their fixing.

## Limits known now

- **Kept hands.** A hand is kept more often when it has a dual, so weak hands with a dual are in the data
  and weak ones without aren't. That understates duals. The **keep bound** is the most it could be: every
  hand saved would have cost a full mulligan.
- Lands fetched out of the deck shift what is left to draw. Decks without a fetch are read as a check.
- The number of lands and the split of basics are the drafters'. A land that lets a deck play better
  *spells* isn't credited for them; the judges grade the spells.

## Files

`hands.py` (game dump to arrays), `value.py` (method), `land_value.py` (estimates and report),
`tests/`. Run locally on the public 17Lands dumps.

# What ranking could still gain in multicolor sets, once the promotion is gone (registered 2026-12-19)

## Why

The corrected 2A (`../2026-12-18-pool-size-reread/RESULTS.md`) says the general
ranking gap no longer counts, but leaves large gaps in TDM and SNC. Those are
against the **first** deck, which the Safe Core promotion had sometimes moved
up. The promotion is being removed, so the deck a user will then see first is
the **top-rated** one. This asks how much is left against that deck.

Known before registering: the gaps against the first deck by set, and the
all-set means against the top deck (bestC − top +0.229 on C, bestC+ − top
+0.106). Not looked at: any set's gap against the top deck.

## Data

The saved outputs of the re-read run 50419793772 (2A's pools, 10,000 a set,
graded on the other rating half, missing spells charged by the pool's own
size). Nothing is rebuilt or regraded. Headline: the 17 sets with kept-out
pools. KTK and TMT overlap the judges' training and are descriptive.

## Readings

`bestC − top` and `bestC+ − top`, paired by pool, on C, C+, D and the deck
score judge, by set, on all pools and on pools of 42+ cards. Where the two
decks differ, also split by:

- **Colors:** same colors; a splash color added; a main color added; a color
  dropped or changed. Main and splash are the builder's own.
- **Lands:** same land count, or not.
- **Facts:** colors, duals, fixing spells, source shortage, cheap double-pip
  spells, off-color pips, card quality, lands.
- **Castability:** both decks through the app's mana simulator (10,000 hands).

## Rule (fixed now)

A targeted multicolor ranking experiment goes forward only if one selector,
the same in both sets, passes all of this in TDM **and** in SNC, on all pools:

1. at least +0.25 points, at 3 SEs or more, on C and on C+;
2. positive at 2 SEs or more on D;
3. where the decks differ, turn-3 castability is at most 2 points lower and
   turn-3 color screw at most 2 points higher. (V3's same-land switches cost
   about 1 point of each, which was called small.)

The deck score judge is reported but not in the rule. If the rule passes, the
next step is a registration on fresh pools, not a port.

## Limits

- bestC and bestC+ pick with the same judges that grade them. The other rating
  half removes luck in the ratings, not a judge's lean toward its own form.
- The simulator's handling of tapped and conditional lands hasn't been
  validated. That is due before the mana experiment (E3).
- TDM and SNC were named because they had the largest gaps, so their readings
  are somewhat flattered.

## Amendment 1 (2026-12-19, while the sets were running, before any reading)

A look at 4.36's mana simulator found two faults that matter for rule part 3:

- It ignores "enters tapped", so tapped duals look better than they are.
- A land that fetches a basic (Evolving Wilds, SNC's five family lands such as
  Maestros Theater) counts as making no colored mana, so decks that use them
  look worse than they are. SNC is the set this touches most.

The rule stays as written. The castability part is marked provisional in the
results: if it alone decides a set, that is not a finding until the simulator
is fixed.

## Amendment 2 (2026-12-19, before reading the rerun)

The castability part is rerun on the same decks with the same limits, using
the fixed simulator (fork branch `fix/simulator-tapped-lands`, 5d45c3f): fetched
basics, "choose a color" lands and paid-for colors are read correctly, and
tapped lands are counted. The win-rate parts don't use the simulator and must
come out unchanged.

This reading decides rule part 3 and replaces the provisional one. Color screw
no longer includes spells held up only by a tapped land; those still lower
castability. TDM and SNC are also run with the land colors fix alone, to show
which fix moved what; that run decides nothing.

# A better Auto-Optimize swap (E4, registered 2026-12-19)

## Question

Auto-Optimize swaps the deck's lowest-rated spell for the best castable
sideboard spell, by win rate alone. On drafters' decks that gains about 0.46
points. On the deck the app itself suggests it loses about 0.11, because it
undoes choices the builder made (2A re-read, run 50419793772). Can a checked
swap keep the first and stop the second?

## Variants

| | the swap |
|---|---|
| P0 | the current button |
| P1 | P0's swap, made only if the app's deck score rises |
| P2 | P1, and the protections below hold |
| P3 | the 5 lowest-rated spells against the 5 best castable sideboard spells; the swap that raises the deck score most among those that pass the protections |
| P4 | P3 without the protections |

P4 isn't in the plan. It separates what the wider search does from what the
protections do. "Lowest" and "best" use the button's own rating (the color
pair's win rate, or else the overall one). The deck score takes the top two
colors as main and the rest as a splash.

**Protections.** A swap is refused if it:

- takes out an early play (creature or removal, mana value 2 or less) from a
  deck with 7 or fewer;
- adds a spell of mana value 5+ to a deck that has 4 or more;
- takes out removal from a deck with 6 or fewer;
- adds pips outside the two main colors;
- brings in a card the lands support less than the one it replaces: 3 sources
  for a color needed once, 7 for a color needed twice.

## Data and grading

Every main pool of the corrected 2A in the 17 sets the judges weren't trained
on, about 167,000. Each variant runs on three decks:

- the drafter's deck;
- the app's first suggestion;
- the app's top-rated deck, which is the first suggestion once the Safe Core
  promotion is gone.

Swaps are chosen on the pool's own rating half and graded on the other by the
deck score judge and the frozen C, C+ and D. Equal weight per set. A deck that
isn't 40 cards isn't changed, as now.

**Checks before any reading:** the current button rebuilds 2A's deck in at least
99.5% of cases, and 2A's decks regrade to within 0.001 points.

## Rule (fixed now)

A variant passes if, on 95% lower bounds:

1. on drafters' decks it keeps at least 95% of P0's gain on each of C, C+ and D;
2. on the app's first suggestion and on its top-rated deck, it costs at most
   0.05 points on C and on C+.

Among those that pass, the simplest wins (P1, P2, P4, P3), unless a more complex
one gains 0.02 points more on drafters' decks (mean of C and C+).

A pass is ported as a small PR off main, checked to make the same swaps as the
measured variant. If none passes, the button stays.

## Known before registering

P0's readings, from 2A. For the new variants only a timing run on 60 FDN pools;
no reading was looked at.

## Limits

- P1 to P4 choose by the deck score, so the deck score judge favors them. It
  isn't in the rule. C, C+ and D also read the deck score, among other facts.
- The protections use the same kind of facts as the judges do (early plays,
  heavy spells, removal, pips), which favors P2 and P3 on them.
- Only the first press is measured.

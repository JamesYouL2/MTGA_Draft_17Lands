# Does the pair-rate shrink still help on a whole format's ratings? (2026-12-24)

**Verdict: passes. The port leaves the shrink on always.** Run 51677531080, 15 sets,
960 fresh drafts, four rotations. All checks passed.

Shrink minus base, win-rate points (SE between sets) [95% interval]:

| ratings | deck score | C | C+ | D |
|---|---|---|---|---|
| **most** (three quarters of the games; decides) | +0.100 (0.022) [+0.052, +0.147] | +0.100 (0.017) [+0.064, +0.136] | +0.093 (0.016) [+0.058, +0.127] | +0.080 (0.021) [+0.035, +0.124] |
| quarter | +0.147 (0.022) [+0.099, +0.196] | +0.152 (0.025) [+0.098, +0.206] | +0.139 (0.023) [+0.090, +0.187] | +0.114 (0.023) [+0.065, +0.162] |

The rule needed lower bounds above −0.02 on the deck score and C, and above −0.05
on C+ and D. All four are above 0.

- **Power:** win rate alone read worse by 1.55 points on the deck score and 1.43 on C.
- **Sets:** on `most`, all 15 are above 0 on the deck score and on C. All four
  rotations agree.
- **Decks keep their shape:** creatures, removal, colors and lands don't change.
- **Fewer games, more gain:** the gain is larger on a quarter of the games, as it
  should be if the shrink takes out luck.

## The judges lean this way

This was found after the run was registered and before its results were seen. All four
judges rate a card by its overall win rate, never the pair's. They can't see what a
deck loses if its cards suit its pair less, so they favor anything that pulls pair
rates towards the overall one, as the shrink does. Part of the +0.10 may be that.

A check without a judge doesn't have the problem ([no_judge/](no_judge/README.md)). On
DSK, FIN, HOB and SOS, shrunk pair rates from half the days predicted the other half
better: an error of 0.73 points against 0.98, and lower at every sample size,
including cards with 8,000 games or more. It wasn't in the protocol, and those four
sets also gave the constant.

So the direction is well supported. The size isn't: read +0.10 as an upper figure.

## What follows

`feat/shrink-pair-rates` is the port. It gave the measured head's picks and decks on
30 of 30 drafts. Tables: [reports/report.md](reports/report.md).

# Two fixes to the strong lands bonus (registered 2026-12-28)

Review of #340 found two lands that got a bonus they shouldn't:

1. a land that makes only colors the deck's spells don't ask for, and
2. a land that fetches a basic, when only one of the colors it finds is the deck's.

Both now add nothing. Colorless utility lands, and duals in a deck of one of their colors, count as before. The
change only takes points away. It is a bug fix, so this run checks that it does no harm, not that it gains.

## Heads

| head | app |
|---|---|
| base | `feat/strong-lands` merged with main, before the fix (7a6d12e) |
| fix | the same with the fix (dcb1112) |
| gihwr-only | overall win rate alone: known worse, power check |

## Run and judges

As in [the bar run](../2026-12-26-land-bar/PROTOCOL.md): 19 sets, salt `fix1`, that run's drafts and those of the
five before it left out, ratings half A drafts, half B grades. 480 drafts a set instead of 1,000: that run's error
for a change of this size was 0.003 points, so half the drafts is plenty for a margin of 0.05.

## Rule

The fix stays as it is if it passes the land bonus run's four rules: 95% lower bound above -0.05 on both deciding
judges, rank regret under +2 SE, no set clearly worse than -0.05 on both, above -0.10 on C+ and on D with lands.
If it fails one, the PR says so and the fix is looked at again before it is merged.

## Known before registering

- The number of lands whose points change, by set (1 to 17), and by how much. No draft was run.
- The judges lean against the fix. A land of other colors with no measured value of its own there is priced as a
  colorless land, by its IWD, which is the very mistake that the fix removes from the advisor.

## Limits

Models grade the decks; these are not game results.

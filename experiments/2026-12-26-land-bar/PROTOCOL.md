# The bar for a strong land (registered 2026-12-26)

[Land bonus](../2026-12-26-land-bonus/RESULTS.md) found that the advisor should pay only for what a land adds beyond
0.20 win-rate points. That 0.20 was the user's figure, and only it and 0 were tested. The user asked whether 0.05,
0.10 or 0.15 is better.

## Heads

The app is 4.40 with the deck value and strong lands PRs (`feat/strong-lands`, cd0e16e).

| head | bar |
|---|---|
| base | 0.20 |
| b0.05, b0.10, b0.15 | the user's three |
| b0.30 | added, so that 0.20 is tested from above too |
| gihwr-only | overall win rate alone: known worse, power check |

An average dual adds 0.177 over a basic, so it gets 0.127, 0.077 and 0.027 points at the three lower bars, and
nothing at 0.20 and 0.30.

## Run and judges

As in the land bonus run: 19 sets, 1,000 drafts each, salt `bar1`, that run's drafts and those of the four before
it left out; ratings half A drafts, half B grades. The deciding judges are the deck score and C, each plus pair fit
and the lands' own measured values ([`lands.json`](../2026-12-26-land-bonus/lands.json)). Base and b0.10 are repeated
without shared deck values.

## Rule

A head replaces 0.20 if it passes the land bonus run's four rules and the spells-short check, now against base, and
is surely better than base: 3 SEs or more on **both** deciding judges. If several do, the one with the highest mean
of the two. Otherwise the bar stays at 0.20. If no bar is surely better or worse, the results say that the exact
bar doesn't matter.

## Known before registering

- 0 gained +0.130 and +0.132 over no land value, 0.20 gained +0.147 and +0.149, on other drafts. Paying in full was
  clearly worse in FIN and HOB. So a small difference between neighboring bars is expected.
- A trial of three drafts in each of TLA and LTR, from an earlier sample, to check that everything works. Its readings
  were shown and say nothing; nothing was changed after it.

## Limits

Models grade the decks; these are not game results. Land values and IWD share half of the games. The lands' values
have errors of their own, which a different bar would not fix.

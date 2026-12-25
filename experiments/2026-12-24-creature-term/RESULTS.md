# Should the deck score count creatures and removal? (2026-12-24)

**Verdict: no port.** Game results don't show that more creatures and removal would help
the advisor's decks. Runs 51713173294 (void on one check) and 51733511204 (its registered
extension, [EXTENSION.md](EXTENSION.md)). All checks passed on the second.

Game results on 1.32 million fresh decks (6.5 million games) in 15 sets. Points of game
win rate, head less base (SE, sets as a sample) [95% interval]:

| head | on the facts | on the judges | verdict | guards |
|---|---|---|---|---|
| roles | +0.022 (0.205) [-0.42, +0.46] | -0.020 (0.090) [-0.21, +0.17] | not settled | pass |
| creatures | -0.063 (0.156) [-0.40, +0.27] | -0.135 (0.043) [-0.23, -0.04] | not settled | **fail** both |

The bar was 0.10 or more on both readings, with both intervals above 0.

## Reading

- **The term did what it was built to do.** roles gave 2.2 more creatures and 1.1 more
  removal spells a deck, at a cost of 0.38 deck score points. Results value that trade at
  about zero. The advisor's low creature count is no sign of worse decks on average.
- **creatures alone looks harmful:** below zero on the judges' reading, D reads it
  -0.19 (guard: -0.10), and rank regret is +2.7 SE worse. It buys creatures with removal.
- **Sets disagree by far more than chance.** On the facts, roles reads from +2.0 (SNC) to
  -1.6 (FRA). That spread is nearly all of the uncertainty, so more drafts or games in
  these sets won't settle it. "Not settled" is the formal verdict, not proof of no effect.
- **Player controls matter:** without them both readings of roles are about -0.2.

## Why the fit said 0.26

The weight predicted results best on drafters' decks, beside the deck score. That says
decks with more creatures and removal win more at the same deck score. It doesn't say
that giving up card quality for them pays, which is what the advisor would do.

## Limits

- Four sets were left out for having too few fresh decks: KTK, TMT, HOB and MSH.
- Few drafters build decks as short on creatures as the advisor's, so the slopes stretch.
- The extension was registered after the first run's void, knowing the power check would
  pass. The bar didn't change and no game reading had been seen.

## What follows

Nothing is ported. A bigger run of the same test isn't worth it. A weight for each set
would need its own test, on results it wasn't fit on.

Tables: [verdict](reports/verdict.md), [rank regret](reports/guard.md),
[simulated drafts](reports/sims.md), [the void verdict](reports/verdict-void.md).

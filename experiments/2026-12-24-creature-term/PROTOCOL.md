# Should the deck score count creatures and removal? (registered 2026-12-24)

## Why

The deck score reads card quality, colors, missing fixing and missing spells. The
pick bonuses for creatures, removal and 2-drops went in 4.39, so nothing asks for a
deck's makeup any more. The advisor's decks have fewer creatures than drafters'
decks. In seven sets (KTK, LTR, NEO, TLA, TMT, FDN, DSK), about 500 simulated drafts
each, against 60,000 drafters' decks a set:

| | advisor | drafters |
|---|---|---|
| creatures a deck | 11.2 | 14.1 |
| decks with under 10 creatures | 30% | 6% |
| removal a deck | 6.5 | 6.2 |

The old bonuses didn't prevent it: they were worth 0.01 creatures a deck
(`../2026-12-22-composition-confirm/RESULTS.md`). The tests that called decks "as
good" without them compared two versions with equally few creatures.

## The term

Fit on the judges' training decks (1.1 million drafters' decks, 19 sets), beside the
deck score, with the player's record, games played and rank and play or draw
controlled (`sizing/`). Held-out loss is by leaving out one set at a time; lower is
better.

| terms beside the deck score | held-out loss (1e-6 a game) | weight, in deck score points | above 0 in |
|---|---|---|---|
| none | 48,846.6 | | |
| creatures | 48,835.1 | 0.15 | 16 sets |
| removal | 48,831.6 | 0.17 | 15 |
| each with its own weight | 48,797.0 | 0.26 and 0.28 | 18, 18 |
| **creatures + removal, one weight** | **48,794.6** | **0.26** | **19** |

Alone, a creature looks worth less because a deck with more creatures has less
removal. Counted together, one weight does better than two. A cap on the count
didn't help, so there is none.

## Heads

| head | change to the deck score, and so to picks, builds and Auto-Optimize |
|---|---|
| base | none |
| roles | +0.26 for each creature and each removal spell, against a usual 20. A creature that is removal counts twice, as in the fit |
| creatures | +0.15 for each creature, against a usual 14 |
| gihwr-only | overall win rate alone, value to the deck off: known worse, power check |

**The app** is the one the lane and blend run leaves: its base commit with the ports
its verdict names. That is decided by that verdict alone, before this run starts.

## Data

- **Simulated drafts:** 19 sets, 1,000 newly sampled drafts each (salt `creat1`), none
  of them in the composition run (51207799580) or the lane and blend run. The
  advisor and Suggest Deck use rating half A, and decks are read on half B.
- **Real games:** every 40-card deck in a set's game dump from a draft outside the
  judges' training sample, so outside the sample the weights were fit on. Sets with
  20,000 or more such decks weigh the same; the rest are left out.

## What decides: game results

The method of `../2026-12-23-headroom-results`. Results of the fresh decks are fit
within each set, with the player and play or draw controlled. The fitted slopes times
the mean change in the simulated decks' facts, head less base, give points of game win
rate. Two readings:

1. **On the facts:** the fit is on all the deck facts the judges read.
2. **On the judges:** the fit is on the deck score and judges C and D, and the
   results choose how much of each to believe. This is the harder test: D can bend
   where the facts are straight.

The SE is the larger of the sets' own errors and the spread between sets, so that it
holds for a set not seen here. The earlier check used only the first, and its sets
disagreed by more than chance. Intervals use 2.14 SEs (Student's t, 15 sets).

In both stages every deck is read with the deck score as it is today, without the
heads' own term.

The frozen judges don't decide. The deck score judge can't see creatures or removal,
so it loses by construction, and C counts both, so it gains.

## Checks (R0: if one fails, no reading is shown)

- All 19 sets, 1,000 drafts each, the same drafts and scored picks in every head;
  base and roles repeated on 40 drafts a set match exactly; at most 2% of a set's
  decks ungraded.
- C reads the change as in the simulated drafts' report, within 0.10.
- With results dealt at random, 20 times a set, both readings average zero and
  spread as their SEs say.
- **Power:** gihwr-only reads below zero by 3 SEs on both readings and on C and C+,
  and worse by 2 SEs on rank regret.

## Rules (fixed now)

For each head:

- **Supported:** both readings are 0.10 points or more, and both intervals are above 0.
  It is **weak** if a hidden lean as large as the one the player controls remove, in
  either direction, would bring either reading to 0.
- **Not worth it:** both intervals are under 0.10.
- **Not settled:** anything else.

Guards, on the simulated drafts: rank regret is under +2 SE, and D's 95% lower bound
is above −0.10.

What follows:

- **roles** is ported if it is supported, not weakly, and its guards pass.
- **Otherwise creatures** is, on the same terms.
- **Otherwise nothing is.** If both are "not worth it", work on such a term stops.

0.10 is the smallest gain earlier runs called practical. A port is one weight and one
count, and it changes the Power number shown, so the two constants behind the
estimated record are refit with it.

## Known before registering

- The makeup table and the sizing above.
- Headroom A: drafting for judge C, which counts creatures and removal among 34 facts,
  added about 0.9 creatures and 1.1 removal spells a deck. Results on many of these
  same fresh decks read it at +0.446 and +0.295, "not settled". So the slopes used
  here are partly known, and positive on average.
- Its readings were smaller without player controls (+0.190 and +0.027). Controls
  may miss some of that, in either direction.
- FDN, BLB, OTJ and TLA don't show a loss at the lowest creature counts.
- Smoke runs on HOB, eight drafts of an earlier sample. The judges' readings of the
  simulated decks were shown (SEs of 0.3 and more); results were dealt at random. They
  caught a grading fault, now fixed: the judges read the heads' own term as deck score.

## Limits

- Drafters chose their decks. A deck with few creatures may be a failed draft in ways
  the controls miss, or a good spell deck.
- Few drafters' decks have as few creatures as the advisor's, so the slopes are
  partly stretched to reach them.
- The weights were fit on other decks of these same sets, not on other sets.

## Files

`heads.py`, `role_report.py` (simulated drafts), `results_run.py` and
`results_verdict.py` (game results), `sizing/`, `tests/`, and `workflow.yml` (copied to
`.github/workflows/creature-term.yml`).

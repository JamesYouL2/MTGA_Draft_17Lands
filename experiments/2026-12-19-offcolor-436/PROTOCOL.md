# One off-color multiplier on 4.36 (registered 2026-12-19, before running)

## Why

Run 47950297831 confirmed a simplification on fresh drafts: from pack 2, every
off-color card gets one 0.30 multiplier, in place of the splash, fixing and
double-pip rules. The branch is `feat/offcolor-flat`
(`../2026-11-22-deck-value/wiring/OFFCOLOR2.md` on `exp/deck-value-wiring`).
It was measured against the deck-value wiring (1a41b0d).

4.36 (bb9b8bf) shipped the wiring with one more rule. A card marked
"Uncastable (Double Pip)" (two or more off-color pips, fewer than two fixing
cards) keeps its 0.01 multiplier **and gets no deck value**, so a quick build
that changes colors can't promote it. Two things follow:

- The flat rule was never measured against what is now in the app.
- It removes the label that 4.36's guard keys on, so a plain port would remove
  the guard as well. That has to be decided on a measurement.

## Heads

All are 4.36 with edits to `engine.py` only (`heads.py`).

| head | off-color card from pack 2 | double pip, under two fixers | role |
|---|---|---|---|
| base | 4.36's rules | 0.01, no deck value | baseline |
| flat | 0.30 | 0.30, deck value | candidate, simplest |
| flat-guard | 0.30 | 0.01, no deck value | candidate, keeps 4.36's guard |
| noguard | 4.36's rules | 0.01, deck value | descriptive: what the guard does |
| gihwr-only | win rate alone, deck value off | same | known worse, power check |

Pack 1 has no off-color penalty in any head, and basic lands get no deck value
in any head.

## Data

- 19 sets, 17Lands Premier Draft, new salt `offc3`: 3,000 sampled drafts a
  set, the first 500 run.
- Two rating halves from the games of every other draft (`fold_ratings.py`).
  The advisor and Suggest Deck use half A; judges grade on half B.
- `sim_replay.py` runs each draft two ways: it scores the drafter's own picks,
  and it lets the advisor draft the packs and Suggest Deck build the deck.

## Judges

- **Deck score judge:** the Suggest Deck entry's score moved to half-B card
  quality. It was the primary in the earlier off-color runs.
- **C:** the frozen judge from Phase 1.
- **C+ and D** are reported only.

Missing spells are charged against the pool's own size, as the app does, so
these readings don't have the fault found in
`../2026-12-18-pool-size-reread/`.

## Checks (R0: if one fails, no reading is shown)

- 19 sets, 500 drafts each, the same drafts in every head.
- The same drafter picks are scored in every head.
- Each head's job repeats base on 5 drafts, and they match the base job exactly.
- At most 2% of a set's simulated decks are left ungraded for any head.

**Power.** gihwr-only must read worse than base by 3 SEs on both rule judges
and by 2 SEs on rank regret. Otherwise the run is void.

## Rules (fixed now)

Head minus base, paired by draft, equal weight over sets. A candidate
**passes** if all of these hold:

1. **Not worse.** The 95% lower bound is above −0.05 points on the deck score
   judge and on C. 0.05 is the size 2A's protocol calls free. The earlier
   runs asked for "at least −2 SE", which a noisier run passes more easily; a
   fixed margin doesn't reward noise.
2. **Rank regret** is under +2 SE, as in OFFCOLOR2.
3. **No set is worse:** in no set are both judges' 95% upper bounds below
   −0.05.

Then:

- **flat passes:** port flat, unless flat-guard also passes and flat reads
  below flat-guard by 3 SEs on both rule judges. Then port flat-guard.
- **Only flat-guard passes:** port flat-guard.
- **Neither passes:** 4.36's rules stay.

The port is a small PR off main, checked to give the same advice as the
measured head. noguard, C+, D, the deck facts and the share of off-color top
cards are descriptive and decide nothing.

## Limits

- The judges grade the final deck. They can't see a pick that looks wrong to a
  person, such as a double-pip off-color card on top with no fixing. The
  report counts how often that happens for each head.
- Rank regret compares with drafters' picks and results, not with a
  controlled trial.
- flat read +1.7 and +1.2 SE on rank regret in the earlier runs, so rule 2
  could fail by chance. It is kept as it was, so that this run isn't easier
  than the last one.
- The frozen judges were fit on decks from before these drafts were sampled.
  The two samples can share drafts.

## Files

`heads.py`, `sim_replay.py`, `offcolor_report.py`, `tests/`,
`.github/workflows/offcolor-436.yml`.

## Amendment 1 (2026-12-19, while the simulations were running, before any reading)

**A grader bug, found in review.** `grade.py` remembered a whole deck's grade
by its cards and colors. The same 40 cards can be rated differently in pools of
different sizes, because of the missing-spell charge, and then the first one
graded set the grade for both. It now keeps only what the cards decide, and
adds each entry's own rating. A test grades the same decks in several orders.

- The simulations don't use the grader, so the run goes on unchanged.
- The run's own report job uses the old grader (it checks out c818c32).
  **Its readings are not used.** The report is run again on the same artifacts
  by `offcolor-436-report.yml`, with the fixed grader.
- No earlier result is affected. Only `measurement-freeze.yml`'s smoke run had
  graded whole decks, and it compared 4.36 with itself.

**One more line in the report, descriptive:** OFFCOLOR2's own rule (both rule
judges at least −2 SE, rank regret under +2 SE) is shown beside the registered
one. The registered rule decides.

## Amendment 2 (2026-12-19, after a failed report, before any reading)

The first corrected report (run 50570331673) stopped at R0 and showed no
reading. Its download step lists only the first 100 artifacts of another run.
Run 50518168235 has 115, so 4 of the 19 rating files arrived and no deck of
the other 15 sets could be graded. The report now downloads them with `gh` and
stops if a rating file or a simulation is missing. The simulations, the grader
and the rules are unchanged.

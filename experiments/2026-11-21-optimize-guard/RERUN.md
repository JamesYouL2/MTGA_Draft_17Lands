# Auto-Optimize guard: rerun on main after the splash price

Written 2026-12-01, before the run, before any result was seen.

## Why

Run 44966309428 (RESULTS.md) measured the PR at `6cec498`, 19 commits behind
today's main. Since then #286 priced a splash by its spells in the deck score,
and #288 changed how Suggest Deck and the replay classify splash spells. The
deck score is both what Power Up's swaps are judged by here and part of what the
button's code reads, so the old result can't stand in for the PR as it would
merge today. This reruns the same protocol on the PR merged with current main
(`simplify/optimize-power-up` at its merge of `origin/main` `d55b3e7`).

## What is the same

Everything in PROTOCOL.md: the three heads (`base`, `no-guard`, `guard`), the 19
sets, 100,000 decks sampled a set with the first 20,000 through the button, the
held-out ratings, the deck filters, the measure and the decision rule:

- **Keep the guard** unless `guard` minus `no-guard` is worse by 2 SEs or more.
- **The PR stands** if `guard` minus `base` is better by 2 SEs or more.

`base` is still main's button verbatim: `main_button.optimize_deck` was checked
identical to `origin/main`'s `optimize_deck` on 2026-12-01.

## What changes

- The code under test: the PR merged with main, so every head runs against
  today's deck score, builders and helpers.
- New salt `guard-2026-12-01`. The sampler leaves out run 43815325916's button
  decks (`three:100000:20000`) and the lowest 120,000 hashes under the
  11-21 salt (`guard-2026-11-21:120000`), a superset of run 44966309428's sample,
  so no deck is reused.
- The game data comes from `data.17landscapes.com`, the dumps' new host since
  2026-11-23 (same paths).

## How decks are graded

As before, and as `Tools/AdvisorReplay/replay.py`'s `score_deck` does on main: a
deck's colors are read from its spells' costs and no splash colors are passed,
so a deck with three colors is scored as three main colors. This is the same
for all three heads and for the deck before the button, so the comparisons are
fair. It is harsher than the new splash price on a swap that adds a color.

## Predictions

- `guard` minus `base` near the 11-21 figure, +0.75 points, far above 2 SEs.
- `guard` minus `no-guard` within ±0.01 points, the guard blocking a swap in
  about 1% of decks.

If the PR doesn't stand on this run, the link is not handed over.

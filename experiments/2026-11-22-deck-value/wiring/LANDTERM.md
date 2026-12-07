# Deck value wiring: a land credit in deck value (registered 2026-12-07, before running)

## Why

The land check (LANDS.md, run 46782062870) priced the nonbasic lands the
wiring skips. The wiring's decks play 1.11 nonbasic land copies per draft
against main's 1.93, and on half B's game results that costs 0.272 points of
game win rate, a third of the wiring's +0.803. The cause: the deck score gives
a nonbasic land nothing in a deck of one or two colors, so deck value never
prefers a land to a spell. This run adds that credit to deck value and asks
whether the wiring then gets the land value back without losing more on its
spells.

## The land credit

The credit uses only what the app has at a draft. For every nonbasic land copy
in a quick build of one or two colors (score_build's colors), V gains

    SEEN x (IWD of the land - BASIC_IWD) x points per win-rate point

- **IWD of the land:** from the dataset, in the build's color pair (17Lands'
  pair groups, splash decks included), else in All Decks. A land with no rated
  win rate in either gets nothing.
- **BASIC_IWD, SEEN:** 17Lands publishes no ratings for basics, so these are
  constants: the IWD of the five basics pooled, and the share of nonbasic land
  copies seen in a game, both in two-color decks with no splash, per set on
  **half A** (the advisors' half), then the equal-weight mean over the 19 sets.
  They are computed in the run's first stage (landterm_consts.py), before any
  draft is replayed. If this is adopted, real code ships the two constants.
- **Points per win-rate point:** the deck score's own slope at an average deck,
  1 / (100 × w(1 − w) × WIN_LOG_ODDS_PER_POINT) with w the win rate at
  BASE_SCORE, about 0.80. A land worth one point of game win rate is worth what
  the deck score says one point of win rate is worth.
- **Where:** V only (deck_value._best_score). Suggest Deck, the deck score and
  the advisor's blend stay the wiring's. Decks of three colors or more get no
  credit; the deck score prices their lands as fixing.

## Design

- **Head:** the wiring at 1a41b0d with the credit added (landterm_heads.py
  asserts each edit matches once). Same drafts and halves as runs 46782062870
  and 47402320882: salt wire1, the first 500 per set, 19 sets. The drafter's
  picks are replayed, for the guard.
- **Bases:** main and the wiring with their decks' lands from run 46782062870;
  the wiring and gihwr-only, replayed, from run 47402320882. Both runs gave
  every draft the same deck and grade.
- **Input check:** each job also simulates main at 8125d6a. Every draft's grade,
  deck win rate and lands must match run 46782062870's main; if not, the report
  says the pairing isn't valid.
- **Judge:** LANDS.md's primary, unchanged: deck win rate on half B plus the land
  credit on half B (p × (IWD land − IWD of the deck's basics), two-color decks
  with no splash, pair then "2c").
- **Combining:** paired by draft, equal-weight mean over sets,
  SE = √(Σ SE²) / sets.

The head's credit and the judge's are the same idea, measured on different
halves, with the judge's using the real basics of the deck's colors, each
land's own seen share and only decks with no splash. That is the same kind of
circularity as the deck score being both V and the judge's base, and the same
split into halves guards against it.

## Outcomes

- **Primary:** land head minus wiring of (deck win rate on half B + land credit).
- **Guard:** rank regret, land head minus wiring (run 47402320882's replay),
  with gihwr-only minus wiring as the power check.
- **Also reported, no rule:** the deck win rate and the land credit apart; the
  share of the wiring's land cost recovered; land head minus main on the
  primary; missed top; top card changed; nonbasic lands per draft in pool and
  deck; the constants and the per-set primary; process hours.

## Decision

- **adopt:** the primary is at least +3 SEs and the rank regret is under +2 SEs.
- **drop:** the primary is under +2 SEs.
- **mixed:** anything else.

## What each outcome means

- **adopt:** the land credit goes into src/advisor/deck_value.py as a PR stacked
  on the wiring, with the constants, docs and tests, citing this run.
- **drop:** deck value stays as it is; the wiring PR keeps its land caveat.
- **mixed:** the result is reported; a variant needs its own registration.

## Result (run 47858854299): drop

| reading | land head minus wiring, win-rate points (SE) |
|---|---|
| **primary: deck win rate on half B plus land credit** | **−0.908 (0.025), −36.9 SEs** |
| deck win rate on half B alone | −1.206 (0.018), −67.7 SEs |
| land credit alone | +0.298 (0.016), +18.3 SEs |
| rank regret (guard) | −0.3 SEs (power check: gihwr-only +3.1 SEs) |

- **Reading:** the primary is far below +2 SEs, and negative in 18 of 19
  sets (NEO +0.35 is the exception; TDM and TMT lose 2.7). Drop.
- **Constants (half A):** basics' IWD −1.84 points (LTR −0.49 to KTK −4.47),
  seen share 0.428. A land rated like a basic's IWD + 1.84, i.e. an IWD of 0,
  is worth about 0.63 deck-score points per copy in V.
- **What happened:** the credit does what it was built to do: it gets back
  110% of the wiring's land cost (+0.298 against −0.272), with decks
  playing 2.57 nonbasic land copies per draft (wiring 1.11, main 1.93) from
  pools of 5.2. But the spells it gave up cost four times as much: −1.21 on
  the deck win rate, more than the wiring's whole gain over main. The land
  head is −0.38 against main on the primary.
- **Check:** main here matched run 46782062870 on 9464 of 9464 drafts (grade,
  deck win rate and lands). Process hours: land head 136.0.

Per the rule: deck value stays as it is and the wiring PR keeps its land
caveat (−0.27 points, a third of its gain). Full report: reports/landterm.md.

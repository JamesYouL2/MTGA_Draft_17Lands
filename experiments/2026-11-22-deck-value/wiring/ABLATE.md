# Deck value wiring: which advisor rules does deck value make redundant? (registered 2026-12-04, before running)

## Why

The wiring (feat/deck-value-wiring, 1a41b0d) adds each card's value to the deck
to the advisor's score. Deck value builds the pool's best decks per color pair
and prices splashes and extra colors with the deck score's fitted terms, so it
already sees color fit. Some of the advisor's older rules may now count the same
thing twice. This run removes them one at a time from the wiring.

Only rules whose target the judge (the deck score on half B) prices are tested.
The deck score has no creature, removal, curve or two-color land terms, so the
composition rules (Needs Creatures, Removal, 2-Drops, Curve Foundation), Needs
Fixing and the archetype weight are not tested here: removing them would read as
free by construction.

## Heads (wiring/abl_heads.py; each is the wiring's src/ with these edits to engine.py)

1. `no-offcolor`: `_calculate_castability_v5` returns 1.0 (no Off-Color,
   Splashable, Bomb / Premium Removal / Greedy Bomb Splash, Uncastable Double Pip).
   `no-offcolor-w2`: the same with `DECK_VALUE_WEIGHT` 2.0, in case deck value
   needs more weight to do those rules' job.
2. `no-onlane`: no 1.1x on-lane bonus. `no-offcolor-onlane`: heads 1 and 2
   together, weight 1.
3. `no-power`: no power bonus (and so no IWD premium, which only scales it). The
   TRUE BOMB reason and is_elite stay (display only).

## Design

As WIRING.md: salt `wire1`, half-A ratings drive the advisors, half B judges
the simulated decks, 19 sets; the first 250 drafts per set (half of WIRING.md's
500, for cost: each head costs about what the wiring does). The base (the
wiring, main, gihwr-only) is run 47402320882's results on the same drafts,
which reproduced 46734820138 draft for draft. Every reading is head minus the
wiring, paired by draft (abl_report.py).

Input check: every job also replays main (cheap) on its 250 drafts. If any
draft's half-B grade or deck win differs from run 47402320882's main, the 17Lands
inputs changed and there is no reading; the run is repeated with the wiring as
a head.

## Rule

Per head: **remove** if the primary (simulated deck win rate judged on half B)
is no worse than -2 SE and rank regret is less than +2 SE worse; otherwise
**keep**.

- Item 1: if `no-offcolor` reads remove, propose it at weight 1, unless
  `no-offcolor-w2` also reads remove and beats `no-offcolor` head to head by at
  least 2 SE on the primary without rank regret 2 SE worse: then weight 2. If
  only `no-offcolor-w2` reads remove, propose it with weight 2.
- Item 2: if `no-offcolor-onlane` reads remove, propose items 1 and 2 together.
  Otherwise `no-onlane` is read on its own; two heads that each pass alone are
  not proposed together without a joint reading.
- Item 3: `no-power` read on its own.
- Power: gihwr-only minus the wiring on rank regret, on the same drafts. Under
  +2 SE, the guard is noted as weak; the reading stands.

"Remove" means no detectable harm on these measures, not proof of none (the
regret guard missed 20% score noise in earlier power checks). Before any PR, the
proposed removal set gets its own confirmation run on a fresh salt with 500
drafts per set, under the same rule.

## Result (run 47440808268, 2026-12-05)

Input check passed: main matched run 47402320882 on 23,670 of 23,670 drafts.
Power check: gihwr-only reads +2.8 SE worse on rank regret. Head minus the
wiring, half B:

| head | primary | rank regret | top card changed | reading |
|---|---|---|---|---|
| no-offcolor | -0.383 (0.021), -18.3 SE | +1.7 SE | 15.0% | keep |
| no-offcolor-w2 | -0.403 (0.023), -17.5 SE | +1.4 SE | 15.5% | keep |
| no-onlane | -0.018 (0.009), -1.9 SE | -0.4 SE | 1.2% | remove (at the line) |
| no-offcolor-onlane | -0.517 (0.023), -22.4 SE | +1.7 SE | 16.8% | keep |
| no-power | -0.054 (0.015), -3.6 SE | -1.0 SE | 4.2% | keep |

- Item 1: keep the off-color rules. Removing them gives back about half the
  wiring's gain, worse in all 19 sets; weight 2 does not help (-1.1 SE against
  weight 1). Without them the pools hold about 3 fewer on-color spells and the
  decks splash more (+0.95 splash spells) and have more colors (+0.27).
- Item 2: `no-onlane` passes by the letter of the rule, at -1.9 SE on half B
  (-2.4 SE on half A). The combined head fails, so nothing is proposed together.
- Item 3: keep the power bonus.

Per the rule, `no-onlane` alone would need a fresh-salt confirmation at 500
drafts per set before a PR.

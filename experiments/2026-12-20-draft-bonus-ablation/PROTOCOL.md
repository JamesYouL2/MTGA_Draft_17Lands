# Are the draft advisor's power and composition bonuses still needed? (registered 2026-12-20)

## Why

Since 4.36, each card's draft score also counts the card's value to the deck:
how much it raises the deck score of the pool's best quick build
(`DECK_VALUE_WEIGHT`, #294). Two older parts of the score may now count the same
things twice:

- **Power bonus** (step 2 of `evaluate_pack`): a card more than 0.5 SD above
  the pack's mean win rate gains 10 points an SD, ×1.15 with a high IWD. The
  deck value already credits a strong card through card quality.
- **Composition multipliers** (step 5, `_calculate_composition_bonus`): ×1.25
  for a creature when the pool is on course for fewer than 13; ×1.4 for fixing
  when there are off-color playables; ×1.3 for removal under 3; up to ×1.5 for
  2-drops. The deck score has terms for creatures, removal, fixing and the curve.

If the advisor drafts decks as good without one of them, or both, removing it
leaves less to explain and tune.

## Heads

All are 4.37 (71ef332) with edits to `engine.py` only (`heads.py`). The engine
is the same as 4.36's. Only the score changes; the reasons shown with a card
stay as they are.

| head | power bonus | composition multipliers | role |
|---|---|---|---|
| base | on | on | baseline |
| neither | off | off | candidate, removes most |
| no-composition | on | off | candidate |
| no-power | off | on | candidate |
| gihwr-only | win rate alone, deck value off | | known worse, power check |

## Data

As in `../2026-12-19-offcolor-436/` (the same scripts, copied):

- 19 sets, 17Lands Premier Draft, new salt `abl1`: 3,000 sampled drafts a set,
  the first 500 run.
- Two rating halves from the games of every other draft (`fold_ratings.py`).
  The advisor and Suggest Deck use half A, and the judges grade on half B.
- `sim_replay.py` runs each draft two ways. It scores the drafter's own picks,
  and it lets the advisor draft the packs and Suggest Deck build the deck.

## Judges

- **The deck score judge:** the Suggest Deck entry's score, recomputed with
  half B's card quality.
- **C:** the frozen judge from Phase 1.
- **C+ and D** are reported only.

Missing spells are charged against the pool's own size.

## Checks (R0: if one fails, no reading is shown)

- 19 sets, 500 drafts each, with the same drafts in every head.
- The same drafter picks are scored in every head.
- Each head's job repeats base on 5 drafts, and they match the base job exactly.
- At most 2% of a set's simulated decks are left ungraded for any head.

**Power.** gihwr-only must read worse than base by 3 SEs on both rule judges,
and by 2 SEs on rank regret. Otherwise the run is void.

## Rules (fixed now, as for the off-color rules)

Head minus base, paired by draft, with equal weight for each set. A candidate
**passes** if all of these hold:

1. **Not worse.** The 95% lower bound is above −0.05 points on the deck score
   judge and on C.
2. **Rank regret** is under +2 SE.
3. **No set is worse:** in no set are both judges' 95% upper bounds below −0.05.

**The port is the first candidate that passes, in the order neither,
no-composition, no-power.** That order removes the most code first: the
composition step is about 50 lines, the power bonus one. If none passes, both
bonuses stay.

The port is a small PR off main, checked to give the same advice as the
measured head. It also removes the reasons the deleted step shows. C+, D, the
deck facts and the share of top cards that change are descriptive, and decide
nothing.

## Known before registering

- Nothing about these heads. The off-color run measured the same harness on 4.36.
- A smoke run of 2 TMT drafts per head (rating half A of the prep run
  47858854299, not this run's) to test the plumbing on 4.37. Its report printed
  "smoke", and no reading was looked at.

## Limits

- The judges grade the final deck. They can't see a pick that looks wrong to a
  person, such as a bomb passed for a filler 2-drop.
- Rank regret compares with drafters' picks and results, not with a
  controlled trial.
- `abl1` can share drafts with earlier samples (such as `offc3`) and with the
  judges' fitting sample.
- 4.37's off-color rules are measured, not those of the off-color PR
  (`feat/offcolor-one-multiplier`), which isn't merged. If it merges first,
  the port is checked again on top of it.

## Files

`heads.py`, `sim_replay.py`, `ablation_report.py`, `tests/`,
`.github/workflows/draft-bonus-ablation.yml`.

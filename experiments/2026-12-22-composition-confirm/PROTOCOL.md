# Can the draft advisor drop its composition multipliers? (registered 2026-12-22)

## Why

The ablation (`../2026-12-20-draft-bonus-ablation/RESULTS.md`) was void: win
rate alone, known worse, read only +1.3 SE worse on rank regret, and the rule
asked for 2. Of its three candidates, only no-composition would have passed.
Its readings picked this candidate, so they can't confirm it. This run tests it
alone, on drafts that run didn't use, with twice as many drafts a set.

The multipliers are step 5 of `evaluate_pack` (`_calculate_composition_bonus`):
×1.25 for a creature when the pool is on course for fewer than 13, ×1.4 for
fixing with off-color playables, ×1.3 for removal under 3, up to ×1.5 for
2-drops. The card's value to the deck (#294) may already count these.

## Heads

The app is main at 397c3b7. Its draft engine is 4.37's; since then only a Suggest
Deck label fix (#308) and the mana simulator (#310) changed. `heads.py` is the
ablation's, unchanged.

| head | change | role |
|---|---|---|
| base | none | baseline |
| no-composition | composition multipliers off | the only candidate |
| gihwr-only | win rate alone, deck value off | known worse, power check |

## Data

- 19 sets, 17Lands Premier Draft, new salt `comp1`. 4,000 drafts are sampled a
  set. `fresh.py` drops the 500 the ablation ran, and at most 3,000 are kept.
  The first **1,000** run.
- The rest is the ablation's harness: rating halves from the games of every
  other draft, the advisor and Suggest Deck on half A, the judges on half B,
  each draft both scored on the drafter's picks and drafted by the advisor.
- Each head and set runs as two jobs of 500 drafts, to stay under the 6-hour
  limit.

## Checks (R0: if one fails, no reading is shown)

- 19 sets, 1,000 drafts each, the same drafts and the same scored picks in
  every head.
- Each job of a head repeats base on 5 of its drafts, which must match the base
  job exactly.
- At most 2% of a set's simulated decks are left ungraded for any head.

**Power.** gihwr-only must read worse than base by 3 SEs on both rule judges
and by 2 SEs on rank regret. Otherwise the run is void.

The SE of rank regret for gihwr-only was about 0.021 with 500 drafts a set, so
expect about 0.015 here. It read +0.082 and +0.029 in the last two runs. At
their average, +0.055, the check passes about 95% of the time. **If it fails
again, the question closes and the multipliers stay.** There is no third run
of this design.

## Rules

no-composition minus base, paired by draft, equal weight for each set. It
**passes** if all of these hold:

1. The 95% lower bound is above −0.05 points on the deck score judge and on C.
2. Rank regret is under +2 SE.
3. In no set are both rule judges' 95% upper bounds below −0.05.
4. **C+ guard (new):** the 95% lower bound on C+ is above −0.10.

Rules 1 to 3 are the ablation's. Rule 4 is added because C+ counts creatures
and removal directly, which is what the multipliers push for, and it read
−0.045 (0.010) in the ablation. Holding C+ to −0.05 would nearly settle the
question from a reading already seen. −0.10 is the bound the multicolor port's
guard used.

**A pass** is ported as a small PR off main that deletes the step and the
reasons it shows, checked to give the same scores as the measured head. If #309
(one off-color multiplier) has merged by then, the port is checked again on top
of it. **A fail** keeps the multipliers.

D, the deck facts and the share of top cards that change are descriptive.

## Known before registering

- A smoke run of 2 TMT drafts a head from the ablation's sample tested the
  plumbing. Its readings weren't looked at.
- All of the ablation's readings, for no-composition: deck score +0.051
  (0.007), C +0.014 (0.009), C+ −0.045 (0.010), D +0.010 (0.011), rank regret
  −0.5 SE, 0.02 fewer creatures and 0.04 fewer removal spells a deck.

## Limits

- The judges grade the final deck. They can't see a pick that looks wrong to a
  person.
- Rank regret compares with drafters' picks and results, not with a controlled
  trial.
- `comp1` can share drafts with samples older than the ablation and with the
  judges' fitting sample.

## Files

`heads.py`, `sim_replay.py`, `fresh.py`, `confirm_report.py`, `tests/`,
`workflow.yml` (copied to `.github/workflows/composition-confirm.yml`).

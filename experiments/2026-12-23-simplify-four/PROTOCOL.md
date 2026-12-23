# Can the draft advisor drop four more rules? (registered 2026-12-23)

## Why

Value to the deck (#294) let the composition multipliers go
(`../2026-12-22-composition-confirm/RESULTS.md`). Four older rules may be
unnecessary too. This asks whether decks stay as good without them, not whether
they get better.

## Heads

The app is main at 4.38 with #309 (one off-color multiplier) and #320 (no
composition multipliers) merged: 98cb4f5 on the fork's
`exp/simplify-four-app`. Both were still open at registration.

| head | change |
|---|---|
| base | none |
| no-ramp | a card counts at its win rate in the lane's pair at every pick, in place of a weight that grows from 0.65 to 1.3 over a pack |
| no-iwd | the ×1.15 on the power bonus for IWD over 4.5 is gone |
| no-onlane | the ×1.1 for cards castable in the lane is gone |
| no-curve | the 24-spell "curve" build is gone from value to the deck (Suggest Deck keeps its own) |
| all-four | all of these |
| gihwr-only | win rate alone, value to the deck off: known worse, power check |

## Data

- 19 sets, **1,000** drafts each: numbers 1,257 to 2,256 of the composition run's
  samples (51207799580), with its rating halves. The composition run used the
  first 1,000 and headroom A the next 256.
- The harness is the composition run's: the advisor and Suggest Deck use half A,
  the judges half B. Each draft is scored on the drafter's picks and drafted by
  the advisor.
- **Shared deck values:** a card's value to the deck doesn't depend on the three
  engine rules, and it is most of the running time. Heads with the same deck
  value code share it for the same pool and pack (`shared_replay.py`). Every 50th
  shared value is worked out again and must be equal.

## Checks (R0: if one fails, no reading is shown)

- 19 sets, 1,000 drafts each, the same drafts and the same scored picks in every
  head.
- base and all-four, repeated without sharing on 40 drafts a set, match exactly.
- At most 2% of a set's simulated decks are left ungraded for any head.

**Power.** gihwr-only must read worse than base by 3 SEs on the deck score judge
and on C, and by 2 SEs on rank regret. Otherwise the run is void. Rank regret
read +4.4 SE for it with 1,000 drafts a set in the composition run.

## Rules

Each head minus base, paired by draft, equal weight for each set. A head
**passes** if all of these hold:

1. The 95% lower bound is above −0.05 points on the deck score judge and on C.
2. Rank regret is under +2 SE.
3. In no set are both of those judges' 95% upper bounds below −0.05.
4. The 95% lower bound is above −0.10 on C+ and on D.

These are the composition run's rules, plus D in rule 4. Headroom A's
game-result check found that results side with D more than with the other judges
(`../2026-12-23-headroom-results/RESULTS.md`).

What follows:

- **all-four and every single head pass:** all four rules go, as small PRs.
- **Otherwise** only heads that pass alone can go. If one passes, it is ported.
  If several do, the first in the table's order is ported and the rest need a
  test together with it first.
- **No single head passes:** all four rules stay, even if all-four passes.

Ports are checked to give the same scores as the measured head, on main as it is
by then. If #309 or #320 is turned down, the ports need a new check.

D's reading on its own, the deck facts, the share of top cards that change and
the single sets are descriptive.

## Known before registering

- no-curve read +0.007 (0.007) on C and +0.005 (0.005) on the deck score in
  headroom A, on 256 other drafts a set.
- no-onlane read −0.018 at −1.9 SE in December, on 4.35 with the older off-color
  rules.
- Dropping the IWD bonus was neutral or better on pick regret in November, before
  value to the deck. It was worse in the sets with many three-color decks.
- The ramp was chosen on drafters' picks in 4.2x, before value to the deck.
  Changing its start or its slope made no difference in November.
- One spare draft (number 2,991) in each of three sets tested the code. All seven
  heads gave identical records with and without sharing. The report was run on
  them with its readings hidden.

## Limits

- The judges grade the final deck. They can't see a pick that looks wrong to a
  person, and no-iwd also drops the "TRUE BOMB" label's meaning.
- Five heads are tested, each at the 95% level. That matters little here: a head
  must show it isn't worse, and all-four must pass by itself.
- Rank regret compares with drafters' picks and results, not with a controlled
  trial.

## Files

`heads.py`, `shared_replay.py`, `four_report.py`, `tests/`, `workflow.yml` (copied
to `.github/workflows/simplify-four.yml`), and the composition run's
`sim_replay.py`.

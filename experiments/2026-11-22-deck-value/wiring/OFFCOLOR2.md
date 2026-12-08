# Off-color confirmation: flat-0.30 on fresh drafts (registered 2026-12-07, before running)

## Why

OFFCOLOR.md (run 47903990839) made flat-0.30 the candidate: in packs 2 and 3
every off-color card gets a 0.30 multiplier, replacing the dozen rules of
engine._calculate_castability_v5's off-color branch. It qualified at +0.012
(+1.4 SE) with rank regret +1.7 SE, near the +2 line. The rule asks for a
fresh-salt confirmation at 500 drafts per set before a PR.

## Design

- Salt `offc2` (new): 3,000 sampled drafts per set, rating halves by
  fold_ratings.py, the first 500 replayed. 19 sets.
- Heads: main (8125d6a), gihwr-only (power check), the wiring (1a41b0d), and
  flat-0.30 (the wiring with abl_heads.py's edit). Half-A ratings drive the
  advisor, half-B ratings judge.
- The flat-0.30 job replays main as an input check that must match the base
  job's main draft for draft.
- Workflow deck-value-offcolor-confirm.yml; report abl_report.py
  (--heads flat-0.30) and judge2_apply.py with the second judge of run
  47905228999.

## Decision

All readings are flat-0.30 minus the wiring, paired by draft.

- **Confirmed (a simplification):** primary (half-B deck win) at least −2 SE,
  rank regret under +2 SE, and the second judge at least −2 SE. Input check
  must match and the power check must have power; otherwise the run is void.
- **Confirmed as an improvement:** as above, with the primary at +3 SE or more.
- **Not confirmed:** otherwise. The off-color rules stay as they are.

The second judge is added here as a further guard (JUDGE2.md made it a second
primary for composition decisions; this one is not, so adding it can only make
confirmation harder).

## If confirmed

A small PR stacked on the wiring (#294): the off-color branch in packs 2 and 3
becomes one multiplier, 0.30, reason "Off-Color". It is tested only with deck
value in the score, so it must not land without the wiring: without deck
value, the off-color rules carry color discipline alone.

## Result (run 47950297831, 2026-12-08)

**Confirmed, as a simplification.** Input check 9,461 of 9,461; power check
gihwr-only +3.8 SE (has power).

| reading, flat-0.30 − wiring | value |
|---|---|
| primary, half B | −0.002 (0.006), −0.3 SE |
| half A, same drafts | +0.002 (0.005), +0.4 SE |
| rank regret | +0.0048 (0.0039), +1.2 SE |
| second judge | +0.001 (0.005), +0.1 SE |
| top card changed | 1.76% of picks |

Not an improvement (−0.3 SE < +3). Per set the primary runs −0.065 (DSK) to
+0.070 (BLB), 9 of 19 positive. Deck facts barely move (on-color spells in the
pool +0.05; splash −0.005).

Also on these fresh drafts, wiring − main: +0.819 (48.1 SE) on the deck score
judge, +0.654 (41.1 SE) on the second judge: a fresh-salt replication of the
wiring (run 46734820138: +0.803).

Next: the PR stacked on #294.

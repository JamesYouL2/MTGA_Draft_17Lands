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

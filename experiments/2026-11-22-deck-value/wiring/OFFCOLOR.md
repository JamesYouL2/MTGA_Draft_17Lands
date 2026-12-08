# Deck value wiring: simpler off-color rules (registered 2026-12-07, before running)

## Why

The ablation (ABLATE.md, run 47440808268) kept the off-color rules: without
them the wiring loses 0.38 points of half-B deck win rate, and neither filler
check (FILLERS.md, QUALITY.md) found a way for deck value to take their place.
But the rules are a dozen hand-set numbers (engine._calculate_castability_v5):
in packs 2 and 3 an off-color card gets 0.01 (two off-color pips, little
fixing), 0.45 / 0.35 (a bomb or premium removal splash with fixing), 0.30
(greedy two-pip bomb splash; or one pip with specific fixing), else 0.05 in
pack 2 and 0.01 in pack 3. Deck value now prices splashes and colors itself
(the deck score's splash, splash-spell and color terms), so the splash
exceptions may no longer be needed. The judge prices exactly these things, so
it can read this.

## Heads

Each is the wiring (1a41b0d) with one edit (abl_heads.py): in packs 2 and 3,
every off-color card returns at once with

- **flat-0.02:** 0.02. Close to today's default, without any exception.
- **flat-0.10:** 0.10.
- **flat-0.30:** 0.30, as lenient as today's "Splashable".
- **pips:** 0.30 for one off-color pip, 0.01 for two or more.

Pack 1 keeps no off-color multiplier, as today. On-color cards are unchanged.

## Design

As ABLATE.md: the first 250 wire1 drafts per set, 19 sets, half-A ratings drive
the advisor, half-B ratings judge the decks, the drafter's picks are replayed.
The wiring, main and gihwr-only come from run 47402320882 on the same drafts
and halves; each job replays main again as the input check, which must match
that run draft for draft. Report: abl_report.py with these heads.

## Outcomes

- **Primary:** head minus wiring, deck win rate judged on half B.
- **Guard:** rank regret, head minus wiring (power check: gihwr-only).
- **Also reported, no rule:** half A on the same drafts, missed top, top card
  changed, deck facts (on-color spells, splash spells), per-set primary.
- **Second judge:** if the composition-aware judge (JUDGE2.md) is registered
  before this report is read, its reading is reported beside the primary. It
  doesn't change this rule.

## Decision

- A head **qualifies** if its primary is at least −2 SEs and its rank regret is
  under +2 SEs.
- If any head qualifies, the one with the highest primary is the candidate. It
  gets a fresh-salt confirmation at 500 drafts per set (ABLATE.md's rule for a
  removal) before a PR. A candidate at +3 SEs or more is an improvement, not
  only a simplification, and the confirmation says which.
- If none qualifies, the rules stay as they are.

## Result (run 47903990839, 2026-12-07)

Input check 18,936 of 18,936; power check gihwr-only +2.8 SE (has power).

| head | primary (half B) | rank regret | second judge (run 47949970589) | reading |
|---|---|---|---|---|
| flat-0.02 | −0.002 (−0.3 SE) | +1.0 SE | −0.010 (−1.2 SE) | qualifies |
| flat-0.10 | +0.002 (+0.2 SE) | +1.5 SE | −0.006 (−0.7 SE) | qualifies |
| flat-0.30 | +0.012 (+1.4 SE) | +1.7 SE | +0.011 (+1.3 SE) | qualifies, **candidate** |
| pips | +0.002 (+0.2 SE) | +2.8 SE | −0.001 (−0.2 SE) | fails the guard |

Any single number from 0.02 to 0.30 drafts decks as good as today's dozen
rules: every flat head is within 0.012 points of the wiring, against the 0.38
lost with no multiplier at all (ABLATE.md). With deck value in the score the
exceptions (bomb and premium-removal splashes, specific fixing, double pips)
add nothing a judge can see. What matters is that off-color cards are marked
down hard in packs 2 and 3, not by how much within this range. The lower flat
numbers keep about 0.3 more on-color spells in the pool (pool_on_color +0.30 at
0.02, +0.04 at 0.30) but the decks come out the same. Every head splashes a
little less (−0.03 to −0.05 splash spells).

Rank regret rises in every head (+1.0 to +2.8 SE): the replays agree a little
less often with the drafters' picks. pips crosses the line. flat-0.30 is at
+1.7.

By the rule, flat-0.30 (highest primary) is the candidate. It is not an
improvement (+1.4 SE < +3). It gets the fresh-salt confirmation (OFFCOLOR2.md)
before any PR.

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

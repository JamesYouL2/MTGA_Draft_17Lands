# Deck value wiring: the real code against main (registered 2026-12-01, before running)

## Why

P3CONFIRM.md confirmed the phase 3-lite blend on an independent judge. Run
45468963568 gave +0.810 points of simulated deck win rate (46 SEs), with rank
regret flat (+0.2 SEs). That run tested the prototype head
(p3_heads.py, blend-1). It ran on the app as it stood before 4.34. It
said what a confirmed result means next: "The wiring PR still needs its own
measurement with the real code."

The real code is two commits on the fork:

- `feat/deck-value` (c463041): src/advisor/deck_value.py, the helper. The
  port check (port-check/) found the same builds as the prototype on 3,150
  states.
- `feat/deck-value-wiring` (37bf979): DraftAdvisor adds
  `1 × SD(pack scores) × z(value)` to each score. Nothing outside the advisor
  changes.

It differs from the prototype in three ways, and each could move the result:

1. **V's splash term.** The prototype took 0.229 points off V per
   splash-color spell. The helper uses the 4.34 deck score as Suggest Deck
   scores a build, with its own splash price (−1.5 a splash, −0.4 a splash
   spell).
2. **The base.** Main is now 4.34 (d55b3e7): its deck score and Auto Lands
   changed after the confirmation. The base and the head share that code.
3. **Rounding.** The blend is applied inside the advisor, after main's score
   is rounded to 0.1, and the blended score is rounded to 0.1 again.

## Design

Same as P3CONFIRM.md except for the heads and the drafts.

- **Drafts:** a fresh salt `wire1`, the first 500 per set, all 19 sets.
  fold_ratings.py splits each set's other games by draft into half A (the
  advisors' ratings) and half B (the judge).
- **Heads:** each is a copy of src/ run through p3_decomp.py's `main` head.
  So the advice is exactly what the app computes:
  - **main:** src/ at d55b3e7 (main, 4.34);
  - **wiring:** src/ at 37bf979 (feat/deck-value-wiring, stacked on
    feat/deck-value; d55b3e7 is its base);
  - **gihwr-only:** main with gihwr-only.patch, the reference that should
    read worse on the guard.
- **Harness:** this branch's Tools/AdvisorReplay and p3_decomp.py, unchanged
  from the confirmation. p3c_report.py gains `--head` and `--title` so that
  it can name the head, plus a timing line. The judge grades every head's
  decks the same way, with the 4.34 deck features.
- **Combining:** as in P3CONFIRM.md (paired by draft, equal-weight mean over
  sets, SE = √(Σ SE²)/19; regret by compare.change's method with a
  draft-bootstrap SE).

## Outcomes

- **Primary:** wiring minus main, simulated deck win rate on half-B ratings.
- **Guard:** rank regret change, wiring minus main. Positive is worse.
- **Also reported, no rule:**
  - the half-A reading;
  - missed top and SD regret;
  - gihwr-only on every measure;
  - the deck facts;
  - seconds per advisor call for main and wiring.

## Decision

- **holds:** primary ≥ 3 SEs AND rank regret change < 3 SEs.
- **does not hold:** primary < 2 SEs.
- **mixed:** anything else.

If gihwr-only does not read at least +2 SEs worse on rank regret, the report
says the guard lacked power. The decision stands as written.

The size of the gain is not part of the rule. The report compares it with the
prototype's +0.81. A gain well under that (for example, under half) is a
reason to look at the three differences above, not a reason to change the
reading.

## What each outcome means

- **holds:** the helper PR (feat/deck-value) and the wiring PR
  (feat/deck-value-wiring) are handed over, citing this run.
- **does not hold:** the wiring is not handed over. The first thing to check
  is the splash term (difference 1), with a registered follow-up.
- **mixed:** hold, and say which part failed.

Time per call is reported, not ruled on. The port check measured a mean of
0.26 s per pick locally. If the CI figure is over 1 s, the PR says so and a
speed fix comes before the hand-over.

## Result (run 46734820138): holds

The report script prints the P3CONFIRM word "confirmed". By this file's
rule, the reading is **holds**.

| reading | wiring minus main |
|---|---|
| primary: judged on half B, 19 sets | +0.803 points (0.018), +44.9 SEs |
| judged on half A, same drafts | +0.798 (0.017), +47.5 SEs; 101% survives on B |
| rank regret (guard) | −0.011 (0.009), −1.2 SEs: slightly better, not worse |
| missed top | −1.4 SEs |
| SD regret | +1.2 SEs |

- **Per set:** the gain on half B is positive in all 19 sets, from +0.51 (DSK)
  to +1.67 (TDM).
- **Against the prototype:** the gain matches the prototype's +0.81, so the
  splash term, the 4.34 base and the rounding did not change it.
- **Power:** gihwr-only reads +2.3 SEs worse on rank regret, so the guard had
  power.
- **Time:** 0.616 s per advisor call on a CI runner against main's 0.004, so
  the blend adds 0.61 s, under the 1 s line. The process ran 4 copies at
  once, so this overstates a desktop; the port check measured 0.26 s locally.
- **Lands:** the wiring's pools hold 0.87 more spells (0.014), so it drafts
  about 0.9 fewer land cards per draft. The deck score values a nonbasic land
  at zero in a deck of two colors or fewer, and so does the judge, so this run
  can't price that. The open blind spot from P3DECOMP.md remains.

Full report: reports/wiring.md.

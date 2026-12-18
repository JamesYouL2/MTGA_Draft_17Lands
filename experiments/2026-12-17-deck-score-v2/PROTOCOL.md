# A refit deck score for Suggest Deck's ranking (2B, registered 2026-12-17, before running)

The same-pool run ([RESULTS.md](../2026-12-17-same-pool/RESULTS.md), run
50217460472) found ranking headroom. Picking among the builds Suggest Deck
already makes by C, instead of by the deck score, gains 0.46 points on C, 0.39
on D and 0.31 on the deck score judge itself. The rule pointed to 2B: refit the
deck score.

This run fits a sequence of candidate scores, V1 to V5. Each one replaces the
deck score where Suggest Deck ranks its builds. Each is graded by judges fit on
other drafts, and the run checks how each treats deliberately bad decks. It
chooses at most one candidate for a later production port. It changes nothing
in the app.

## Data and independence

- **Fit data.** The Phase 1 decks: run 50149580802's deck facts, 1,071,539
  decks, with the wire1 simulation drafts left out. Each deck's facts are on
  the other rating half, as before.
  - The decks are split by draft hash (salt `v2fold`) into a **development
    half**, where V1–V5 are fit, and an **evaluation half**.
- **Evaluation judges** are refit on the evaluation half only, with the frozen
  judges' own specifications. They are named C_e, C+_e and D_e (D_e:
  LightGBM, 762 rounds as frozen D).
  - The deck score judge, which is never fit, is the fourth grader.
- **Pools.** The same fresh pools as the promotion experiment: salt `pool2`,
  up to 10,000 a set, with the same-pool run's drafts left out.
  - Sampled by the same code with the same arguments, so they are identical.
  - Nothing here or in the promotion experiment is fit on them.
  - HOB, KTK and TMT take their pools from inside Phase 1's sample, so they
    are flagged and left out of the headline (16 sets).
- **Confirmation comes later.** It uses a third fresh sample (`pool3`) and
  whole simulated drafts, for the chosen V only.

## The candidates

Each V is the current deck score plus deck facts, fit by ridge logistic
regression (ridge 10, standardized columns) on game results. The controls
(set, play or draw, player buckets, rank) are fit alongside and not kept. The
sequence is nested:

| V | adds | columns |
|---|---|---|
| V0 | the current deck score, unfit | score |
| V1 | color concentration and pips | n_colors, pips_top2, off2_spells, off2_pips, cheap_double, max_pips, fixing_spells |
| V2 | V1 + card quality distribution | q_mean, q_sd, q_top3, q_bottom3, q_max, q_min, q_bombs, q_weak, q_unrated |
| V3 | V2 + creatures and interaction | creatures, creatures_short, removal, removal_short, removal_past_6, early, early_short, heavy, heavy_past_4, noncreature |
| V4 | V3 + mana curve | cmc1–cmc6, cmc_mean |
| V5 | V4 + mana sources | lands, basics, nonbasics, duals, src_small, src_large, src_off2, src_short |

V4 has C's columns and V5 has C+'s, so they test whether optimizing C's own
form is safe.

**Signs are fixed in the fit (guardrails).** A coefficient that comes out with
the wrong sign is dropped and the model refit, until none does. The dropped
columns are reported.

| sign | columns | why |
|---|---|---|
| ≥ 0 | score, q_mean, q_top3, q_bottom3, q_max, q_min, q_bombs, removal, lands, src_small, src_large | better cards, more removal, more lands and sources never hurt |
| ≤ 0 | q_sd, q_weak, q_unrated, cmc_mean, creatures_short, removal_short, early_short, src_short | no reward for weak cards or quality spread, expensive decks, or shortfalls |

The other columns are free.

**Where V plugs in.** V replaces `score_build`'s score where Suggest Deck ranks
its builds. Its facts are on the builder's own half, with the builder's colors. Like the fit's facts, they take a full pool (45 cards), so a
deck short of spells is charged as in grading; on 17Lands pools (42 cards or
more) that is score_build's own charge.
It is put on the deck score's point scale: rating = 75 + (part − part's
development mean) / 0.05048.
- So the filter (25 and 50 points) and the Safe Core promotion (6 points; 4.36
  still has it) mean the same as before.
- How each build is made, deck value in drafting and the displayed breakdown
  are unchanged.

## Readings

On the pools, Suggest Deck runs once per V on the 4.36 copy. V0 is the
unchanged app.

- **E2, ranking.** first(V_k) − first(V0), paired by pool, graded on the other
  half by C_e, C+_e, D_e and the deck score judge, under the three colorings.
  - Reported by set and on pools where the first deck changes.
  - Also reported: what changes (colors, splash, spells, lands, the facts),
    and the typical-deck shares (same-pool K5).
- **E1, prediction (report only).** Each V's held-out log-loss gain over the
  controls on the evaluation half, with its slope.
- **E3, deliberately bad decks.** In the first 500 pools of each set, the
  first deck is changed four ways, keeping 40 cards. Each change uses the
  builder's half and the deck's own castable sideboard spells:

  | change | how |
  |---|---|
  | 15 lands | 2 basics out, the 2 best castable sideboard spells in |
  | 19 lands | the 2 weakest spells out, 2 basics in |
  | weak filler | the 2 best spells out, the 2 weakest castable sideboard spells in |
  | top-heavy | the 2 cheapest spells out, the 2 most expensive castable sideboard spells in |

  For each change, E3 reports the share of pools where V_k rates the changed
  deck above the original, on the builder's half. Beside it are the same
  shares for C+_e and the deck score judge, on the grading half.

## Checks (P0: the report fails and shows no reading if any fails)

- Every V has all 19 sets, and the same-pool run's K0 passes for each.
- All Vs have the same pools.
- In every pool all Vs build the same decks (V changes only their ratings and
  order).
- The fit converged and dropped columns are listed. The development and
  evaluation halves share no draft.

## Rules (fixed now)

A V_k **qualifies** if all of these hold:

1. first(V_k) − first(V0) is positive by 3 SEs or more on C_e and on C+_e, and
   by 2 SEs or more on D_e.
2. The deck score judge doesn't read it as clearly worse: its 95% upper bound
   is not below −0.05.
3. C_e and C+_e have the same sign under all three colorings.
4. **E3 passes.** For every change, V_k's share is at most max(10%, 2 × the
   larger of C+_e's and the deck score judge's shares).

Then:

- **Chosen V.** Among the qualifying Vs, the smallest k whose gain (mean of
  C_e and C+_e) is at least 80% of the largest qualifying gain. It also needs
  a gain of at least 0.10 points on C_e; otherwise there is "no practical
  gain".
- **No V qualifies.** The linear refit fails here, and the report says which
  rule each V failed.

No production change is decided from this run. The chosen V goes to a
production port, a fresh-sample confirmation (pool3, same readings) and a
whole-draft run (2C), each registered.

## Limits

- **V and the evaluation judges share their facts and are fit on the same
  kind of data.** The evaluation judges are fit on other drafts, so V's noise
  doesn't grade itself. A shared bias, such as the dual-land association, can
  still survive. D_e (a different form) and the deck score judge (never fit)
  are the checks on that, and E3 is the check on exploitation.
- **E3's ceiling is only as strict as the judges beside it.** If C+_e itself
  prefers a bad change (on the smoke data it rated the 15-land deck above the
  original in 93% of pools, the fewer-lands association), the ceiling for that
  change is loose. The deck score judge's share is shown beside it.
- Selecting among five Vs on the same pools inflates the chosen one's gain a
  little. The confirmation on pool3 is the unbiased reading.
- V changes ranking only. Builds, deck value and the drafting effects are 2C.

## Files

`v2_fit.py` (fits and the eval judges), `guard.py` (E3), `v2_report.py`;
`same_pool.py --scorer/--guard` in `2026-12-17-same-pool`; workflow
`.github/workflows/deck-score-v2.yml`.

## Implementation notes (before the first run)

- E3 takes the first 500 main pools of each set that build, in the pools
  file's order; V0's E3 rates the changes by V0 (the deck score), unpatched.
- V0 needs no fit: part = 0.05048 × (score − 75). Its E1 row is the deck
  score's own held-out reading.
- The smoke check (local, HOB and TMT, 30 pools each) ran the whole chain and
  only checked that it runs; its readings are too small to mean anything.

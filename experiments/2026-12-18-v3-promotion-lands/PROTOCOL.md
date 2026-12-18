# V3 with and without the Safe Core promotion, and where V3's land switches come from (registered 2026-12-18, before running)

Two results are headed for production:

- V3 ranks Suggest Deck's builds
  ([confirmation](../2026-12-18-deck-score-confirm/RESULTS.md), run
  50338127481: +0.232 on C_e against V0).
- Removing the Safe Core promotion
  ([promotion experiment](../2026-12-17-safe-promotion/RESULTS.md): +0.108 on
  C).

They were measured one at a time, each against 4.36, and need not add up.
Part A measures them together on the confirmation's pools.

The confirmation also found:

- V3 rates a deliberately built 15-land deck above the original in 95% of
  pools, against 3% for the deck score judge.
- In the 4.2% of pools where V3's first deck has a different land count than
  V0's, every judge reads a large gain, the deck score judge included.

Part B describes those land switches without the learned judges. It decides
nothing; it is for designing a land experiment. This run changes nothing in
the app.

## Pools and heads

- **Pools:** the confirmation's (salt pool3, 15 headline sets; HOB, KTK, MSH
  and TMT flagged).
- **Graders:** C_e, C+_e, D_e and the deck score judge, as there.

| head | app copy | ranks by | source |
|---|---|---|---|
| V0 | 4.36 (bb9b8bf) | deck score | the confirmation's V0, reused |
| V3 | 4.36 | V3 | the confirmation's V3, reused |
| V0np | no promotion (ce8b393, the PR branch) | deck score | built here |
| V3np | no promotion | V3 | built here |

ce8b393 changes only the promotion. The grader's files must be byte-identical
between the two copies, as in the promotion experiment.

## Checks (P0: the report fails and shows no reading if any fails)

- Every head has all 19 sets and passes the same-pool K0.
- All four heads have the same pools and build the same decks in every pool.
- V0np shows the same decks as V0, and V3np as V3, in any order.
- V0np's first deck is V0's top-rated deck, and V3np's is V3's. The two
  allowances from the promotion experiment apply: a label collision that
  hides the top deck, or an exact tie for the top rating. Both are counted.

## Part A: readings and rules

All readings are first deck minus first deck, paired by pool, on the
headline sets.

| reading | what it is |
|---|---|
| V3np − V0 | the combined change against 4.36 |
| V0np − V0 | removing the promotion under the deck score (the promotion experiment, on new pools) |
| V3np − V3 | removing the promotion under V3 |
| V3 − V0 | V3 under the promotion (the confirmation, reproduced) |
| V3np − V0np | V3 without the promotion |
| interaction | (V3np − V3) − (V0np − V0), per pool |

Each is read under the three colorings, also by set, and where the first deck
changes.

**Rules (fixed now):**

1. **The combined change is confirmed** if V3np − V0 passes the
   confirmation's four ranking rules:
   - positive by 3 SEs or more on C_e and C+_e, and 2 SEs or more on D_e;
   - the deck score judge's 95% upper bound not below −0.05;
   - C_e and C+_e one sign under all three colorings;
   - no headline set with a 95% upper bound below −0.05 on C_e or C+_e.
2. **Removing the promotion still holds under V3** if V3np − V3 passes the
   promotion experiment's rule:
   - every judge's 95% lower bound above −0.05;
   - C_e and C+_e above it under every coloring;
   - no headline set with a 95% upper bound below −0.05 on C_e or C+_e.

**What follows:**

| 1 | 2 | what to port |
|---|---|---|
| holds | holds | V3 on the app without the promotion |
| holds | fails | V3 alone; the promotion PR is held and the interaction reported |
| fails | either | nothing combined; the report gives the failed rules |

The interaction is reported, not ruled on: how much the two gains overlap.

## Part B: V3's land switches (descriptive)

On the V0 and V3 heads (4.36), in the main pools of the headline sets where
V3's first deck differs from V0's:

- **B1, transitions.** Pools by V0's land count → V3's land count (15–19 and
  others), with the judges' readings for each transition. Also each
  transition's mean change in spells, mean card quality (q_mean), curve
  (cmc_mean), colors and duals.
- **B2, the app's mana simulator.** It is independent of the learned judges.
  - V0's and V3's first decks are run through Suggest Deck's own Monte Carlo
    (`simulator.simulate_deck`, 10,000 hands, fixed seed), as cards on the
    builder's half.
  - It reports mulligans, mana screw on turns 3 and 4, flood on turn 5,
    castable plays on turns 2–4, curving out, and color screw on turn 3.
  - Each is read as V3 − V0, paired by pool, for each transition and for
    pools where the land count doesn't change.
  - The simulator is a model of mana, not of winning. It is the app's own
    mana model, so it isn't independent of the app, but it uses no game
    results.

Matched 15/16/17/18-land builds and a V3 with its reward for extra spells
neutralized need their own design, informed by Part B. They are not in this
run.

## Limits

- **Part A reuses V0 and V3 from the confirmation.** Their pools and outputs
  are those files, checked by P0.
- **Readings are on win-rate points from offline judges.** Every judge but
  the deck score judge is fit on 17Lands game results.
- **Ranking only.** Deck value in drafting uses other builds: a 24-spell
  curve build that Suggest Deck doesn't show. That is 2C's question.

## Files

- `combo_report.py` (Parts A and B1, and B2's tables).
- `land_sim.py` (B2, run in the pools jobs).
- `tests/`.
- Workflow: `.github/workflows/v3-promotion-lands.yml`.

## Addendum after the run (2026-12-18): pool size

Run 50355763074's verdict stands as registered: port V3 on the app without
the promotion.

Part B showed V0 picking first decks of 19–22 lands. In TDM, all 422 of them
came from pools of 39–41 cards. 38% of TDM's pools have fewer than 42 cards,
because the dumps' pools are the deck plus sideboard without basics.

On a short pool, Suggest Deck charges for missing spells against the pool's
own size: about 21 spells at 40 cards, so it fills with basics. The graders,
and V3's score column, charge against a full 45-card pool. So on short pools
the judges, and V3, mark V0's basic-padded decks down by up to 22 points. In
the live app a finished draft's pool is full and the two charges agree.

A sensitivity reading on pools of 42 cards or more is added after the run, as
the estimate of the app's gain. It is labeled as such and decides nothing new:
`combo_report.py --min-pool 42`, workflow `v3-promotion-lands-report.yml`.

**Addendum result.** On pools of 42 cards or more, V3 − V0 reads +0.084 on
C_e and −0.270 on the deck score judge, against +0.232 and +0.163 on all
pools. Removing the promotion holds (+0.123 under V0, +0.251 under V3). See
RESULTS.md.

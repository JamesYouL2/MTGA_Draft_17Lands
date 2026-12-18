# Keep the Safe Core deck in score order? (registered 2026-12-17, before running)

The same-pool run ([RESULTS.md](../2026-12-17-same-pool/RESULTS.md), run
50217460472) found that Suggest Deck's Safe Core promotion costs about a point
of game win rate on every judge where it fires (6.8% of pools). The rule called
for a separate registered change. This is that change, measured on fresh pools.

## The change

`feat/no-safe-promotion` (fork, ce8b393, off upstream main bb9b8bf = 4.36):

- **What goes.** Suggest Deck no longer moves the best deck of at most two
  identity colors to first place when it rates within 6 points of the top deck.
- **What stays.** That deck is still built, shown and labeled Safe Core; it
  keeps its place in score order.
- **Nothing else changes.** Deck value in drafting uses the pool's best quick
  build (`src/advisor/deck_value.py`), not Suggest Deck, so no pick changes.
  Only the first deck Suggest Deck shows changes, and with it the deck that
  simulations play (`simulate.first_deck`).

## Pools

- Fresh pools, salt `pool2`, up to 10,000 a set in the 19 sets, by
  `pools.py`'s rules (2026-12-17-same-pool).
- Drafts with a pool in the same-pool run (pool1, run 50217460472) are left
  out.
  - HOB had only 6,994 drafts outside Phase 1's sample, and the same-pool run
    used them all. So HOB, like KTK and TMT, takes its pools from inside that
    sample, and is flagged and left out of the headline.
- The deck score refit (2B) reads the same pools. Nothing here is fit, so they
  stay untouched for it.

## Heads

All three build every pool with `same_pool.py` and grade it as the same-pool
run did, with the frozen C, C+ and D and the deck score judge.

| label | app copy | what it is |
|---|---|---|
| base | upstream bb9b8bf (4.36) | the promotion at 6 points |
| head | fork ce8b393 | no promotion (the PR) |
| gap3 | 4.36 with the allowance set to 3 points | descriptive only, not eligible |

The grading code is pinned. The run fails unless the files the grader reads are
byte-identical in the two copies: `src/advisor/deck_scorer.py`,
`mana_base.py`, `src/mana_cost.py`, `src/card_utils.py`, `src/dataset.py`,
`src/set_metrics.py` and `src/utils.py`.

## Checks (P0: the report fails and shows no reading if any fails)

- Every head has all 19 sets, and the same-pool run's K0 passes for each.
- base and head have the same pools.
- In every pool:
  - they build the same decks, and Suggest Deck shows the same decks, in any
    order;
  - head's first deck is base's top-rated deck;
  - where base's promotion fires, base's first deck is its Safe Core deck.

## Reading

**head first − base first, paired by pool**, in win-rate points, on all four
judges and under the three colorings.
- The headline uses the 16 sets with kept-out pools.
- Also reported:
  - the reading on the pools where the two first decks differ;
  - the reading by set;
  - what head shows first there (soup, splash) and how its facts differ;
  - the typical-deck shares (same-pool K5).
- gap3 − base is shown beside it.

## Rule (fixed now)

The change removes code and is expected to help. So it is held to the
simplification rule, with the improvement rule reported beside it. The margin
is the plan's 0.05 points.

- **Remove the promotion (hand over the PR)** if all three hold:
  - on all four judges, the 95% lower bound of head − base is above −0.05;
  - C and C+ also stay above it under the registered and builder colorings;
  - no headline set has a 95% upper bound below −0.05 on C or C+.
- **Improvement**, reported beside it: positive by 3 SEs on C and C+.
- **Fail:** any judge's 95% upper bound is below −0.05.
- **Inconclusive:** anything else.

## Limits

- Only the order changes. Whether drafters would rather see a two-color deck
  first, whatever its rating, is a product question this can't answer.
- The judges grade every deck as an average player would play it. A soup deck
  may be harder to play well than its facts say.

## Files

`promo_report.py` here; `pools.py`, `same_pool.py` and `same_pool_report.py`
in `2026-12-17-same-pool`; workflow `.github/workflows/safe-promotion.yml`.

## Amendment after P0 failed (2026-12-17, before any reading was seen)

Run 50223562448 built every pool; its report job ran out of memory (it loaded
all 57 outputs whole). The report now checks each output whole as it loads,
then keeps only what it reads; the rerun is
`.github/workflows/safe-promotion-report.yml`.

On a local check of two sets (HOB, MSH), P0 failed in two HOB pools: head's
first deck was not base's top-rated deck. The cause is a separate,
pre-existing Suggest Deck bug, in both heads. It keys its entries by display
label ("G Splash U [Est: 3.5 wins] (Power: 77)"). When two builds share a
label, the later one takes the earlier one's place and the earlier one isn't
shown. In both pools the dropped deck was the top-rated build (76.98 against
the 76.54 shown in its place).

So that P0 check now passes a pool where a better deck that isn't shown has the
first deck's variant name and rounded power (a label collision), and the
report counts these pools. Any other mismatch still fails P0. Readings keep
every pool: this is how the app behaves. The collision bug goes to its own
change.

**Second amendment (2026-12-17, still before any reading was seen).** The
report-only rerun (run 50232024264) passed every check but this one in three
pools (LTR, OTJ, SOS). In each, the Safe Core deck and a soup deck have exactly
the same rating. Base's promotion (gap 0) puts Safe Core first, and head's
stable sort keeps the soup deck first. Both are top-rated, so the check was
too strict: a first deck with base's top rating now passes, and the report
counts these ties.

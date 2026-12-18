# How much better could the app build decks from the same pool? (registered 2026-12-17, before running)

Phase 2A of the cycle: before changing the deck score or writing a new deck
search, find out where the current deck builder loses value. For each pool, it
compares the deck the drafter built with the decks the app's Suggest Deck
builds, using the judges frozen in step 1. Nothing has been graded yet.

Before this was written, 30 TMT pools were run through Suggest Deck to time it
(0.03 s a pool), and TMT pools rebuilt from the game dump were checked against
the draft dump (see Pools). No deck was graded.

Amended the same day after a review, still before any code ran: hard
validation failures (K0), the deck score judge rebuilt from the saved cards
with the pinned 4.36 scorer, the builder's own colors as a second sensitivity
(K3), staged runs, the mana split (R7), and outcome rows for the promotion and
mana.

## Why

The answer decides what gets built next:

| finding | next step |
|---|---|
| better decks are among the builds the app already makes, but rank below the one it shows first | improve the deck score (2B) |
| drafters build better decks than any the app makes | improve candidate generation |
| the Safe Core promotion often replaces a better deck | change the promotion rule |
| most of a gap that counts is in the land facts | put the effort into mana |
| the app's first deck is about as good as the best build and the drafter's deck | put the effort into drafting |

On the deck score's own calibration, the promotion's 6-point allowance is
7.1–7.6 points of game win rate (scores 70–85). That's large, but whether the
judges read the promoted decks as that much worse is what R2 measures.

## Pools

- **Source.** 17Lands Premier Draft game dumps (data.17landscapes.com), the 19
  Phase 1 sets. A pool is one draft. The pool is the `deck_` and `sideboard_`
  cards of the draft's lowest `build_index` in the dump, basics left out. The
  human deck is that build's `deck_` cards, basics included.
  - In TMT this pool is complete except for drafted basics. Those never appear
    in the `sideboard_` columns, and the builder adds its own basics.
  - The draft dump (`drafts.json.gz`) starts at pick 2, so it doesn't give the
    pool.
  - Names with a lost letter ("Bespoke B?") are matched as in Phase 1
    (`meas_features.wildcard_names`).
- **Kept out of the judges' training.** Pools come only from drafts with no
  deck in the Phase 1 sample (salt `meas1`, the 60,000 lowest-hash decks a set,
  which the frozen judges were fit on).
  - KTK (42.9k decks) and TMT (35.8k) were sampled whole in Phase 1, so they
    have no such drafts. Their pools come from the Phase 1 sample instead and
    are reported apart (check K4).
- **Sample.** Up to 10,000 pools a set, the lowest draft hashes with salt
  `pool1`. A pool with fewer than 15 spells gets no Suggest Deck and is counted
  and left out.

## Ratings

Each pool's draft falls in rating half A or B (salt `p3fold`, prep run
47858854299).

- **The builder** (Suggest Deck, Power Up, and the selections by C and C+
  below) uses the pool's own half.
- **Every judge** grades on the other half, the same convention the judges
  were fit with.

So the grading ratings are independent of both the builder's ratings and the
pool's own games:

- A build that won by chasing noise in its own ratings gets no credit.
- The pool's own games leak into the builder's ratings only, where a grader
  that never saw them can't reward the leak.
- The cost: the builder works from half the data, so it is a little weaker
  than in production.

## Decks compared

All builds come from one `suggest_deck` call on the 4.36 app (bb9b8bf). A
progress callback collects every variant the builder makes, so the builds
include the ones Suggest Deck later filters out. The run sets PYTHONHASHSEED=0.

| deck | what it is |
|---|---|
| human | the drafter's build |
| first | Suggest Deck's first entry: what the app shows on top and what simulations play |
| top | the highest-rated entry: the first entry without the Safe Core promotion |
| safe | the Safe Core entry: the best deck of at most two identity colors, promoted to first if within 6 points of the top |
| splash | the best-rated entry labeled "Splash …" (pools that have one) |
| soup | the "Good Stuff (Soup)" entry (pools that have one) |
| first+P | `optimize_deck` (Power Up) on the first deck, as Auto-Optimize calls it: the sideboard is the pool minus the deck, and colors are read from the spells |
| human+P | Power Up on the human deck |
| bestC, bestC+ | the build C (or C+) rates best among all the builder made, rated on the builder's half |
| bestC/shown, bestC+/shown | the same, among the entries Suggest Deck shows |

Promotion "fires" when `first` is not `top`. The Safe Core label also goes on
the top deck when it already has two colors. So the label alone doesn't show
whether the promotion changed anything; in 30 TMT pools every first deck
carried it.

## Grading

- **Judges.** The deck score judge plus the frozen C, C+ and D
  (`2026-12-17-measurement/frozen/`, commit 07f4fb1). Each gives a game win
  rate in points for a deck played by an average player.
- **The deck score judge is rebuilt from the saved cards.** It uses the 4.36
  scorer from a pinned app copy (bb9b8bf), on the grading half. No builder's
  own rating is reused, as `grade.py` does for simulated decks. So when a
  later experiment changes the production score, the score being tested can't
  grade itself; the 2B refit keeps this pin.
- **One color rule for every deck, the drafter's included.** Main colors are
  the top two of `active_deck_colors(mana_color_demand(spells))`, and the
  others are splash colors.
  - 17Lands' registered colors don't match the deck's cards in about 23% of
    decks. A phantom registered splash would price the drafter's deck
    differently from the builder's.
- **Other inputs.** The pool size given to the deck score is 45, as in
  Phase 1, so a deck short of 23 spells is charged the same whatever the pool's
  size. Facts come from `judge3` and `judge2.terms`, as `grade.py` computes
  them.
- **Readings.** Head minus base, paired by pool, in win-rate points. Sets get
  equal weight, with SE = sqrt(sum SE²) / sets.
  - The headline uses the 17 sets with pools kept out of training.
  - Tables by set show all 19.
  - Expected precision is about 0.01 points overall and 0.03–0.04 a set, so
    the practical size rules below matter more than the SEs.

Readings, each on all four judges:

1. **R1, first vs. human:** first − human, and the share of pools where the
   human deck rates higher.
2. **R2, the promotion:** first − top, on all pools and on the pools where it
   fires, plus how often it fires.
3. **R3, strategies:** safe − first, splash − first and soup − first, on the
   pools that have each.
4. **R4, Power Up:** first+P − first and human+P − human, plus how often it
   swaps a card.
5. **R5, ranking headroom:** bestC − first and bestC+ − first, over all builds
   and over the shown entries.
6. **R6, generation gap:** human − bestC+ and human − bestC, plus the share of
   pools where the human deck rates above every build the app made.
7. **R7, mana split.** C+ is linear, so each of its readings splits exactly
   into four blocks: the land facts, the score, composition, and the spell
   facts. R7 gives that split for R1, R2 and R5. It shows whether a gap comes
   from mana or from the spells. It also tests whether the promotion pays for
   itself in mana consistency: if it does, R2's land block is positive while
   the total isn't.

For R2 the run also reports:
- the score gap between top and first when the promotion fires;
- how often top is a splash or soup deck then;
- how often safe would have been first without the promotion.

## Runs

1. **Smoke:** 100 pools in each of DSK, FDN and TMT. Checks only.
2. **Screen:** 1,000 pools in each of the 19 sets. Checks K0–K5 and timing.
   Readings are computed but no rule is applied to them.
3. **Full:** 10,000 pools a set. The rules apply to this run only.

The screen's pools are the full run's lowest hashes, so they are part of it.
The rules are fixed here first, so seeing the screen doesn't change them.

## Checks (before any reading is read)

- **K0, hard failures.** The report job fails, and no reading is reported, if
  any of these is true:
  - a set is missing (the full run expects 19);
  - a deck in the table is missing a pool that should have it;
  - a builder deck doesn't have 40 cards;
  - a judge fails to read a deck;
  - more than 5% of a set's sampled drafts are left out for any reason;
  - the decks compared on a pool weren't built from that pool. Every deck's
    nonbasic cards must come from the pool, with copies, and every builder
    call gets the same pool.

  A deck that some pools lack by design (splash, soup) is checked against
  the count of pools that have one.
- **K1, pools.** The run reports drafts sampled, pools rebuilt, pools with
  every card known to the ratings, pools left out (fewer than 15 spells), the
  pool-size distribution, and human decks that aren't 40 cards (kept: the
  judges were fit on them). Every builder deck must have 40 cards. If one
  doesn't, the run stops and the cause is found.
- **K2, determinism.** 200 pools a set are built under PYTHONHASHSEED 0 and 1.
  Identical decks are expected. Any that differ are reported, and the run uses
  seed 0.
- **K3, colors.** Two sensitivity gradings beside the color rule:
  - human decks under their registered colors (what the judges were fit with);
  - builder decks under the builder's own colors and splash.

  The run reports how often each agrees with the color rule. R1–R6 are shown
  under all three. A row whose sign differs between them is inconclusive.
- **K4, pools in training.** In the 17 sets, 1,000 pools a set are also drawn
  from inside the Phase 1 sample. If R1 there is within 2 SEs of R1 on the
  kept-out pools, KTK and TMT enter the by-set tables unflagged. Otherwise
  they are flagged. Either way they stay out of the headline.
- **K5, typical decks.** C and C+ were fit on drafters' builds, so a builder
  deck unlike any human deck is graded by extrapolation.
  - **What counts as atypical.** Per set, each of C+'s facts (spell, land,
    composition, score) gets the 1st-to-99th percentile range of the human
    decks. A deck is "atypical" if it has more facts outside those ranges
    than 90% of human decks do. So 10% of human decks are atypical by
    construction.
  - **What is reported.** For each deck in the table, the share that is
    atypical and which facts put it there.
  - **When a row's reading is not trusted.** The row is labeled extrapolated
    if more than 25% of the deck's builds are atypical. Each reading is also
    shown on pools where both decks are typical. If the sign differs between
    the two, that row is inconclusive.

## Rules (fixed now)

A gap "counts" if it is at least **0.25 win-rate points** and 3 SEs on C and
C+ alike, and at least 2 SEs in the same direction on D and the deck score
judge. 0.25 is about a third of the deck-value wiring's reading on C (+0.77).

- **Ranking (→ 2B).** R5 counts, over all builds, for bestC+ or bestC. The
  selector rates the builds on the builder's half, and the gap is graded on
  the other.
  - What's left of the optimism is the selecting judge's own form.
  - That is also why the rule asks for D and the deck score judge, which have
    a different form.
- **Generation (→ candidate generation).** R6 (human − bestC+) counts, and K5
  doesn't label bestC+ extrapolated. Humans then build better decks than any
  build the app makes, by the judges' account.
- **Close (→ drafting).** Neither counts, and the 95% intervals of bestC+ −
  first and human − first both stay below 0.25 on C and C+.
- **Inconclusive.** Anything else, such as the judges disagreeing in sign or
  K5 labels.

- **Promotion (→ change the promotion rule).** first − top, on pools where
  the promotion fires, is −0.25 or worse on C and C+ (3 SEs), with the same
  sign at 2 SEs on D. The deck score judge is left out of this rule because
  it ranked those decks in the first place. A change is then a separate
  registered experiment.
- **Mana (→ mana optimization).** In a gap that counts (ranking, generation
  or promotion), R7 puts half or more of the C+ reading in the land block.

Ranking and generation can both count, and then both are reported. Neither
rule is applied at a lower size: the rules are what next cycle's work is
chosen on, and 0.25 is the size worth an engineering cycle.

**No production change is decided from this run.** Every change it points to
is a separate registered experiment.
- **The promotion is called free** if first − top on the pools where it fires
  has a 95% interval inside ±0.05 on C and C+.
- **Power Up** (first+P − first and human+P − human) counts as a gain or a
  loss at 0.25 points or more, either sign, by the same size and SE rules. It
  is called neutral if the 95% interval is inside ±0.05.

## Breakdowns (descriptive, no rule)

For first vs. human, and for bestC+ vs. first:

- **Color changes:**
  - how often the main color pair differs;
  - how often a splash is added or removed.
- **Card changes:**
  - spells changed (23 minus the shared spell copies);
  - lands changed, basics and nonbasics;
  - land count.
- **Fact differences:**
  - cheap plays (`cmc1`, `cmc2`), creatures, removal, `noncreature`;
  - color demands (`pips_top2`, `off2_pips`, `n_colors`, `max_pips`);
  - card quality (`q_mean`, `q_sd`, `q_bottom3`);
  - the land facts.
- **Readings by group:**
  - by set;
  - by the human deck's color pair (pairs with at least 500 pools);
  - by experience (`user_n_games_bucket`) and skill
    (`user_game_win_rate_bucket`);
  - on pools where the judges disagree: C+ and the deck score judge give
    human − first opposite signs (with the share of such pools).

## Limits

- **The judges are observational.** They were fit on drafters' decks, and
  their weights describe those decks, so builds unlike them are read by
  extrapolation (K5). C+'s land facts carry the 16-land selection: drafters
  who play 16 lands have low curves.
- **Drafters pick their deck with more information.** They know the set,
  their own play style, and sometimes the format's speed. The judges grade
  every deck as played by an average player.
- **The builder works from half the data.** It also runs on the first build
  only; later builds after games aren't used.
- **Selection by C and C+ is not a deck builder.** It picks among builds the
  app already makes, so it bounds only what re-ranking those builds could
  gain.

## Files

`pools.py` (sample and rebuild pools), `same_pool.py` (build, select, grade,
one set), `same_pool_report.py` (checks, readings, rules, breakdowns),
`tests/`; workflow `.github/workflows/same-pool.yml`: one job a set, then the
report. Every deck list is saved as an artifact, so other builders can be
tried on the same pools later.

## Implementation notes (2026-12-17, before the smoke run)

Choices the code had to make, all before any run:

- **safe is treated like splash and soup.** A pool with no deck of at most two
  identity colors has no Safe Core entry, so K0 counts pools without one
  instead of failing.
- **A deck short of spells is charged, not dropped.** Its deck score keeps the
  missing-spell charge. Phase 1 dropped such decks; here every deck in the
  table must be graded.
- **R7 also splits R6**, because the mana rule needs the generation gap's land
  block.
- **K2 size.** The smoke run rebuilds all 100 pools a set under the second seed;
  screen and full rebuild 200, as registered.
- **K4 size.** The smoke run's in-training pools are 100 a set.

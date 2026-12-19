# Re-reading 2A and 2B with the missing-spell charge on the pool's own size (registered 2026-12-18, before running)

## Why

Suggest Deck charges a deck for missing spells against the pool's own size:
`expected_spells = int(23 × min(42, pool size) / 42)`, charged when the deck
has fewer than `expected_spells − 1` spells (`src/advisor/deck_scorer.py`).
Our graders charge against a 45-card pool instead (`same_pool.POOL_SIZE`). The
same is true of the score column of 2B's candidate scores V1–V5, which
`same_pool.Builder.rating` computes with the same grader.

17Lands pools are deck plus sideboard, without basics, so many are short.
38% of TDM's pools have fewer than 42 cards, and so do all of BLB's and EOE's.
On those pools the graders charge decks that Suggest Deck itself doesn't. The
V3 × promotion run (`../2026-12-18-v3-promotion-lands/RESULTS.md`, addendum)
found that most of V3's measured gain came from this. Its switches from
basic-padded 19- and 20-land decks to 17-land decks gained a lot on short
pools and nothing on full ones. On pools of 42 cards or more, V3 − V0 read
+0.08 on C_e, not +0.23.

The step fixes the grader and re-reads the two experiments that set the
deck-score agenda:

- 2A: `../2026-12-17-same-pool/`, run 50217460472.
- 2B: `../2026-12-17-deck-score-v2/`, runs 50225092772 and 50247040782.

## The change

`same_pool.py --charge pool` charges missing spells, in every grader, against
the pool's own card count (basics not counted, as in Suggest Deck). This
covers:

- the facts every judge reads (all of them take the deck score `score` as a
  column);
- the deck score judge;
- the selectors' ratings for bestC and bestC+;
- E3's guard ratings;
- a candidate V's score column, as Suggest Deck ranks by it.

The default, `--charge full`, is the old behavior. On a pool of 42 cards or
more the two charges are the same number, since the formula caps the pool
size at 42.

Nothing else changes:

- the app copy (bb9b8bf);
- the rating halves (prep run 47858854299);
- the judges: 2A's frozen C, C+ and D; 2B's eval C_e, C+_e and D_e, plus
  V0–V5 from the `v2-fit` artifact of run 50225092772. None of them is refit;
- the pools: 2A's pool1 from run 50217460472, and 2B's pool2 from the
  `v2-SET` artifacts of run 50225092772;
- the seeds, E3's 500 guard pools, and every other argument.

## Runs

Workflow `.github/workflows/pool-size-reread.yml`:

- **2A.** For each of the 19 sets, `same_pool.py --charge pool` on the pool1
  pools: seed 0 in full, then K2's seed-1 build of the first 200 pools of each
  kind, as in 2A.
- **2B.** For each set, V0 (`--guard-spec V0.json`) and V1–V5 (`--scorer`),
  each with `--guard 500 --charge pool`, on the pool2 pools.

## Checks

**R0 (`reread_check.py`, per set and run, against the original outputs).** No
reading is read unless all of these hold:

- the pools are the same, and so are the builds in every pool;
- where Suggest Deck ranks the builds (2A's roles and 2B's V0), the first
  deck, the top deck and the shown decks are the same;
- on pools of 42 cards or more, every deck and every grade is identical to
  the original's;
- the original ran with the old charge and the re-run with the pool's own.

Then each report's own checks apply as registered: 2A's K0–K5, and 2B's P0.

## Readings and rules

Both reports run unchanged on the re-run outputs:

- `same_pool_report.py --stage full`, with 2A's frozen C+ for K5;
- `v2_report.py`, with 2B's fit.

Their registered rules apply as written:

- **2A.** Ranking, Promotion, Generation, Close, Mana, Power Up
  (`../2026-12-17-same-pool/PROTOCOL.md`, "Rules").
- **2B.** Qualification and the chosen V
  (`../2026-12-17-deck-score-v2/PROTOCOL.md`, "Rules").

The registered population is all pools, as in the original runs. Each report
is also run with `--min-pool 42`. That reading is descriptive: by R0 it
equals the original runs' own 42+ reading, and it shows how much of each
reading is on full pools.

**What the re-read decides, fixed now:**

- **The corrected readings replace the originals.** 2A's and 2B's verdicts
  are then the ones the rules give on them. Each RESULTS.md gets a pointer
  to this re-read.
- **If 2B's chosen V is unchanged (V2), or the rule now chooses V3:** the
  pool3 confirmation (run 50338127481) is re-read the same way before any
  port. It was also graded with the old charge.
- **If no V qualifies, or another V is chosen:**
  - the original confirmation no longer supports a port;
  - the next step is a new registration, for example the V3 repair
    (a missing-spell guard), or a V refit whose score column uses the new
    charge.
- **2A's ranking headroom.** If ranking no longer counts, the deck-score
  refit loses its reason to come next, and 2A's other verdicts set the
  agenda.

No production change is decided here.

## Limits

- **The judges were fit with the old charge.** 2A's frozen judges and 2B's V
  fits took `score` from drafters' decks graded against 45 cards.
  - Drafters rarely register basic-padded decks, so the charge almost never
    applied to them, and their fits barely depend on it.
  - The builder's decks are the ones it touched, so the fix moves the data
    the judges are applied to, not the data they learned from.
  - A refit with the new charge is out of scope.
- **"The pool's own size" is the app's convention, not a fact about play.**
  A short 17Lands pool is short because its basics were left out, so
  charging as Suggest Deck does is what makes the grader agree with what the
  app shows. Whether those decks really are short on playables is not tested
  here.
- **The same-pool, promotion and V3 × promotion verdicts that rest on the
  same grading are not re-read here**, apart from 2A. The promotion's removal
  already held on 42+ pools (+0.12 C_e under V0).

## Files

- `reread_check.py`: R0.
- `tests/`.
- `../2026-12-17-same-pool/same_pool.py`: `--charge`.
- `../2026-12-17-same-pool/same_pool_report.py` and
  `../2026-12-17-deck-score-v2/v2_report.py`: `--min-pool`.
- `.github/workflows/pool-size-reread.yml`.

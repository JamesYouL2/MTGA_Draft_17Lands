# Should one Auto-Optimize press make several swaps? (registered 2026-12-20)

## Question

Since #303 (4.37), one Auto-Optimize press tries the deck's 5 lowest-rated spells
against the 5 best castable sideboard spells, and makes the one swap that raises
the deck score most. E4 measured only the first press
(`../2026-12-19-auto-optimize/RESULTS.md`): +0.64 points on drafters' decks
and +0.09 on the app's first suggestion. Pressing again can find another swap.

Would the button do better making several swaps at once, or does further
swapping only chase the deck score on its own ratings?

## Arms

The app's own `optimize_deck`, called as the Custom Deck window calls it
(`presses.py`). Each press starts from the previous press's deck and sideboard,
and pressing stops at the first press that makes no swap.

| arm | presses |
|---|---|
| **one press** (base) | 1: the button as it is |
| no press | 0: the deck unchanged (reported, not a candidate) |
| three presses | up to 3 |
| until no swap | until a press makes no swap (cap 40, never expected: each swap raises the deck score) |

Each arm runs on two kinds of deck:

- **drafters' decks** (`drafters.py`): the drafter's deck of the draft's first
  build in the game dump, with its basics, where it has exactly 40 cards. No
  scoring context, as for a deck typed or imported into Custom Deck.
- **the app's first suggestion** (`suggested.py`): the first deck Suggest Deck
  shows, with its own scoring context, as when it is sent to Custom Deck.

The replay app stubs out the sideboard function (Suggest Deck doesn't rank by
it), so the sideboard is computed here as the pool's cards that the deck doesn't
use, which is what the app gives. A test checks the two match.

## Pools

17Lands Premier Draft game dumps, the 17 sets that still have unused drafts.
KTK and TMT have none left. Left out: every draft in the five earlier pool
samples, `pool1` to `pool5` (pool5 is the multicolor port, run 50703365652).
E4 chose its variant on `pool1` pools, so none of them is reused here. The
judges' training drafts are allowed, as in the guards of 2B and the multicolor
port. Every arm starts from the same deck, so whatever a judge remembers of a
draft falls on both sides of a comparison.

In each set, `pools.py` samples 6,000 drafts (salt `opt1`). `units.py attach`
then keeps the first **5,000** whose drafter's deck has 40 cards and whose pool
no other kept draft has. That gives 85,000 pools, each built and graded in both
experiments. A set with fewer than 5,000 such pools stops the run.

## Method

- **App:** 4.37 (71ef332). The tests job checks that `src/` is unchanged.
- **Builds:** each pool uses the rating half its draft is in, from prep run
  47858854299, as in every earlier experiment. Suggest Deck and Auto-Optimize
  both see this half.
- **Grades:** judges C and C+ (the kit's), D (`judges/D.json`, the frozen copy),
  and the deck score, all on the other half. Missing spells are charged by the
  pool's own size.
- **Casting:** 4.37's simulator, 10,000 hands, where the decks differ. It doesn't
  count tapped lands; it is reported only.

## Rule

Each candidate minus one press, in points. A pool where the decks don't differ
counts as zero. Sets count equally, and both parts are read on the mean of the
17 sets.

1. **Drafters' decks** (`drafters.py`): **C** and **C+** each at least +0.05,
   at 3 SEs or more, and **D**'s 95% interval above 0.
2. **The app's first suggestion** (`suggested.py`): the 95% lower bounds of
   **C** and of **C+** above −0.05. This is E4's limit for how much the button
   may cost the app's own decks.

The deck score judge is reported but has no part in the rule: every arm
chooses its swaps by the deck score.

**Why +0.05:** pressing the button again already makes another swap. Building
that into the button is worth it only if the gain is clearly real, and 0.05 is
the size 2A's protocol treats as negligible.

## Choosing

An arm **passes** if it passes both parts (`verdict.py`). If both pass, three
presses wins, because it changes at most three cards a press, unless until no
swap gains 0.02 points more on drafters' decks (mean of C and C+). That is E4's
margin for preferring the more complex variant. If neither passes, one swap per
press stays.

A pass is ported as a small PR off main, checked to make the same swaps as the
measured arm, with a note that names every swap.

## Checks before any reading

If one fails, no reading is shown:

1. the tests pass, and `src/` is 4.37's;
2. no pool was in an earlier sample, and every set has its 5,000 pools;
3. the kit's checks: every set and pool present once, at most 5% left out,
   every deck 40 cards from its pool with a grade from every judge, the same
   pool and rating halves for every arm;
4. the same decks for every arm under another hash seed, on the first 200 pools
   of each set's first shard, in both experiments.

## Reported beside it, with no part in the verdict

The deck score judge, the no-press arm (which shows the button's own gain
again, now on 4.37), turn-2 to turn-4 castability and color screw, the share of
decks each arm changes, the readings set by set, and how many swaps each arm
makes (none, 1, 2, 3, 4+, and decks at the cap).

## Chance of a pass

E4's first press had SEs of 0.002 or less on 167,000 pools. Here the difference
between arms is smaller per deck, and there are 85,000 pools, so the SEs should
be about 0.002 to 0.003. The +0.05 bar, not the SE, decides part 1. Nothing is
known about the size of the gain.

## Known before registering

- E4's readings for the first press, on `pool1` pools and on 4.36's builder.
- A smoke run of 100 TMT pools (TMT isn't in this sample; salt `smoke-opt`) to
  test the plumbing. The first try made no swap at all, because the replay app
  stubs out the sideboard. That was fixed by computing the sideboard here.
- After the fix, the swap counts in the smoke run: one press swapped in 98% of
  drafters' decks and 59% of first suggestions, three presses averaged 2.6 and
  0.9 swaps, until no swap averaged 3.5 and 0.9, and no deck reached the cap.
- The smoke report printed pass and fail lines for its 100 TMT pools. Its
  numbers weren't read, and TMT isn't in this sample.

## Limits

- The judges learned from drafters' decks and results, so a pass means they rate
  the decks higher, not that the decks win more games. C, C+ and D also read the
  deck score, which chose the swaps, so part of any gain is the score agreeing
  with itself on the other rating half.
- Drafters' decks with other than 40 cards aren't measured, because the button
  refuses them.
- The judges' training drafts are in the sample.

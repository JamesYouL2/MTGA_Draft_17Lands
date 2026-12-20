# Does bestC+ beat the top-rated deck on fresh TDM and SNC pools? (registered 2026-12-20)

## Question

On 2A's pools, the build judge C+ likes best beat the deck the app rates highest
in TDM and SNC (`../2026-12-19-multicolor-residual/RESULTS.md`). Those two sets
were picked because their gaps were the largest, and SNC passed the color screw
limit narrowly. Does the result hold on pools nobody has looked at?

## Pools

17Lands Premier Draft game dumps, sampled by draft hash (salt `pool4`):
**40,000 SNC pools and 10,000 TDM pools**. Left out: drafts with a deck in the
judges' training sample, and every draft in the three earlier pool samples
(`pool1` to `pool3`). SNC is larger because its color screw reading needs it.

The mana outcome check read some of these drafters' own decks. It compared no
builds, and leaving out its drafts (all of three or more colors) would tilt the
pools toward two-color drafters, so they stay in.

## Method

As in the first experiment, with the promotion gone from the app itself:

- **Builder:** Suggest Deck at `ce8b393` (4.36 without the Safe Core promotion,
  PR #302), on the rating half the pool's draft belongs to.
- **Baseline, top:** the highest-rated deck shown. Without the promotion that is
  the first deck the user sees.
- **bestC+:** of every build Suggest Deck makes, the one frozen judge C+ rates
  highest on the same rating half.
- **Grades:** frozen judges C, C+ and D and the deck score judge, on the other
  rating half, missing spells charged by the pool's own size.
- **Casting:** the app's mana simulator with both land fixes (`41df69d`), 10,000
  hands, on the pools where the two decks differ.

## Rule

**Confirmed** if bestC+ − top passes all of this in TDM **and** in SNC, on all
pools, where a pool that keeps its top deck counts as zero:

1. **C and C+:** each at least +0.25 points, at 3 SEs or more.
2. **D:** at least +0.10 points, at 3 SEs or more.
3. **Castability** on turn 3, where the decks differ: the 95% lower bound is
   above −2 points.
4. **Color screw** on turn 3, where the decks differ: the 95% upper bound is
   below +2 points.

Parts 2 to 4 are stricter than the first experiment's, which asked only that D
be positive at 2 SEs and that the averages be inside the limits. C and D carry
the weight: C+ picks the deck, so its own reading is flattered.

Anything else is **not confirmed**, and the app's ranking stays. One set passing
alone is not a pass for that set.

**A pass is not a port.** The deck score judge read −0.53 in TDM and −0.39 in
SNC, and nothing so far shows which side is right. A pass goes on to a check of
that disagreement against real game results, with its own registration.

## Chance of a pass

Color screw decides SNC. With 40,000 pools its SE is about 0.058:

| true color screw, SNC | 1.6 | 1.77 (read before) | 1.9 | 2.0 |
|---|---|---|---|---|
| passes part 4 | >99.9% | 98% | 41% | 2.5% |

On 10,000 pools a true 1.77 would have passed about half the time. The other
parts have room to spare if the first readings hold.

## Checks before any reading

If one fails, the report shows no reading:

1. every shard is present, with 40,000 and 10,000 pools, none twice, none used
   before and none in the judges' training;
2. at most 5% of a shard's pools are left out; every builder deck has 40 cards
   from its pool and a grade from every judge;
3. the first deck shown has the top rating in every pool;
4. the same builds and picks under another hash seed (200 pools a set);
5. on 200 of 2A's pools a set, the builds, the top rating, both selectors' picks
   and their grades equal the saved ones (run 50419793772).

## Reported beside it, with no part in the verdict

- bestC, and bestC+ limited to the decks the app shows. In SNC 8% of bestC+'s
  picks weren't shown.
- The deck score judge; pools of 42 cards or more.
- The gain by kind of switch (splash added, main color added, color dropped or
  changed) and by land count, on every judge. This shows where the judges
  disagree, which the next step needs.

## Known before registering

- All of the first experiment's readings. The sample sizes use its spread.
- No build label hid a better-rated deck in SNC, and 1 in 10,000 did in TDM, so
  the label fix isn't needed here.
- Nothing has been built or graded on the fresh pools. The code was tried on
  2A's pools only.

## Limits

- The judges learned from drafters' decks and results. A pass says their reading
  holds on new pools, not that the decks win more.
- C, C+ and D share facts and training, so they are not three independent votes.
- About 6,700 fresh TDM drafts are left after this, so it can't be repeated there
  at this size.

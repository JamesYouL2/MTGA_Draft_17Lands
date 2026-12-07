# Do colorless fillers inflate off-color cards' deck value? (registered 2026-12-06, before running)

## Why

ABLATE.md (run 47440808268): removing the advisor's off-color rules from the
wiring loses 0.38 points (18 SE); without them, pools hold about 3 fewer
on-color spells and decks splash about one more spell. So deck value does not
supply color discipline by itself.

Guess: deck value pads the pool with colorless fillers (15 at the start of pack
2, 7 at the start of pack 3, none at the end). A colorless filler fits any
pair, so a strong off-color card can look like the start of a workable deck in
another pair: the fillers fill the rest of it. Real pools can't do that.

## Check (offline, no advisor change)

filler_check.py replays drafters' real pools (sample.py, salt `fillerchk1`,
120 drafts per set) in three sets: TMT and DSK (the ablation's largest losses,
-0.75 and -0.68) and LTR (its smallest, -0.04). At every pick in packs 2 and 3
where the advisor has a two-color lane, each distinct non-basic card in the pack
is classed off-color if `off_color_requirements(card, lane)` is not empty (the
advisor's own test). Its value to the deck is computed two ways, with the same
number of fillers (`filler_count`):

- **A, shipped:** colorless fillers (`make_fillers`).
- **B, lane fillers:** the same cards, each needing one pip of a lane color,
  alternating between the lane's two colors.

Values are turned into z-scores over the pack's distinct cards, as the wiring
uses them. For each card the script also records whether the best build of
pool + card (under A) is in a different main pair than the best build of the
pool alone, and how many fillers that build plays.

## Reading

Primary: the mean, over off-color cards, of z(A) − z(B), sets weighted
equally, with a draft-bootstrap 95% interval.

- **Supported:** the gap is at least 0.20 SD, its interval excludes 0, and in
  pack 3 picks 6+ (3 fillers or fewer) it is less than half of the pack 2 picks
  1-5 gap (it fades with the fillers).
- **Not supported:** the gap is under 0.10 or its upper bound is under 0.20.
- **Otherwise:** mixed.

Secondary, described without a rule: how often an off-color card has the
pack's top value under A and under B; among off-color cards with z(A) > 0, the
share whose best build switches pair, and the fillers in it; each by set and
by pick band.

If supported, the candidate fix is lane fillers (B) or similar, judged as a
wiring head with and without the off-color rules on CI. If not, the off-color
loss has another cause, and the castability rules stay as they are.

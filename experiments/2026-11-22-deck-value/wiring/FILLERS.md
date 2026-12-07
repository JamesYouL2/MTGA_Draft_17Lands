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

## Result (2026-12-06, local, 120 drafts per set, 9,053 pack states)

**Registered reading: not supported.** The gap is real but small: off-color
cards' z(A) − z(B) = +0.033 SD (SE 0.005), under the 0.10 bar. It does fade
with the fillers as the guess predicts (P2 picks 1-5 +0.055, P3 picks 6+
+0.011), and it is larger in TMT (+0.036) and DSK (+0.044), where the ablation
hurt most, than in LTR (+0.019). With lane fillers an off-color card tops the
pack's value less often (TMT 20.9% to 14.2%, DSK 20.6% to 13.7%, LTR 21.6% to
18.9%). Colorless fillers contribute, but they are not the main reason deck
value fails to replace the off-color rules. Report: reports/fillers.md.

Exploratory (after the result, no rule): deck value's differences are small
(on-color cards average +0.05 to +0.18 points; 45-64% of on-color and 78-95% of
off-color cards are within 0.05 of zero), so the z-score magnifies them. In
pack 2 picks 1-5 a top-quartile off-color card is worth about as much as the
average on-color card (TMT +0.144 vs +0.127, DSK +0.119 vs +0.095, LTR +0.135
vs +0.122), while a bottom-quartile on-color card is worth less than nothing
(-0.06 to -0.11): fillers at the set's mean rating assume the rest of the deck
arrives at average quality for free, so a weak on-color playable can only
displace a better filler. Next guess: filler quality, not color. Fillers below
the set mean (the quality of the cards that actually fill decks' last slots)
would make on-color depth worth something and could restore color discipline.

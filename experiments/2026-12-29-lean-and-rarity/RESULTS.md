# Lean on colors early, and correct for color and rarity: results (run 52448928505, 2026-12-29)

**correct: WORKS. lean: DROP IT.** All checks passed. Full tables: [report.md](reports/report.md).

Points of game win rate (SE) against the shipped advisor, mean of 19 sets. Bold: the graders that decide.

| arm | facts | names | luck |
|---|---|---|---|
| lean | **-0.147 (0.032)** | **-0.039 (0.037)** | -0.233 (0.038) |
| correct | -0.168 (0.106) | **+0.524 (0.069)** | **+0.422 (0.125)** |
| both | -0.189 (0.105) | +0.562 (0.066) | +0.247 (0.134) |

## Correct for color and rarity

- Above zero in 18 of 19 sets on names (BLB is level) and in 16 on luck (HOB, SOS and DSK are below).
- Decks change a lot: 2.4 fewer blue spells, 1.9 more red, 0.7 more green, 0.6 more gold, 0.6 more rares.
- Facts reads a small loss, as the protocol said it would: it rates cards by the GIH WR under test. So do the frozen judges.
- **The weak spot:** without player controls, names falls to +0.15 (0.08). Blue is played by better players, and the size of the gain
  depends on taking that out properly. Luck doesn't depend on who plays the deck, and agrees with the full reading.

## Lean on colors in pack 1

No grader sees a gain, and two see a loss. Drafters who stayed in their colors won more, but the advisor doesn't gain by copying
them. Its decks already end in two colors (2.00 on average, 0.01 off-color spells), so leaning only makes it pass better cards: average
card quality falls. Added to the correction, it does nothing on names (+0.04 (0.03)) and loses on luck (-0.18 (0.04)).

## The ladder: what each part adds

| part | facts | names | luck |
|---|---|---|---|
| castability, over GIH WR alone | +1.73 (0.23) | +1.42 (0.26) | can't see casting |
| GIH WR in the color pair | -0.01 (0.04) | +0.08 (0.04) | +0.09 (0.05) |
| value to the deck | +0.54 (0.09) | +0.65 (0.10) | +1.12 (0.11) |

The pair's rate was measured without value to the deck; with it, it wasn't tested. The castability step includes the bonus for
standing out in the pack.

## Notes

- KTK and TMT were read locally after a fix to the luck grader (amendment 1), and the report was made locally from all 19 readings.
- Drafters chose their decks, so facts and names aren't experiments. Luck is close to one, but was used to learn the correction, in
  other sets.
- A port would learn the correction from all 19 sets. A set not among them is the case tested here.

## Correction (2026-12-30)

The luck reading for color and rarity, +0.42, was too generous: it is +0.17 (0.13) on these same drafts once a card's fit to the deck's
color pair is counted. See [the combined run](../2026-12-29-combined-rating/RESULTS.md).

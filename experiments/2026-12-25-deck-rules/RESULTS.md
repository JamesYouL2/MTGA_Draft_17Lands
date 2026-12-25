# Which hand-set deck rules earn their place? Results (2026-12-25)

Run 51820169000: 95,000 real pools in 19 sets. All checks passed; leaving out each
build's best card read -2.1 points, so the test has power.

Arm less today's app, points of game win rate over all pools (SE, sets as a sample):

| arm | decks changed | C | C+ | D | color screw, changed decks | verdict |
|---|---|---|---|---|---|---|
| **Auto-Optimize tries all cards** | 45% | +0.145 (0.022) | +0.170 (0.024) | +0.151 (0.019) | -0.5 | **change** |
| Auto-Optimize tries 10 x 10 | 37% | +0.073 (0.012) | +0.079 (0.012) | +0.062 (0.010) | -0.2 | passes, but all is better |
| **splash cards compete on rating** | 3.4% | +0.051 (0.008) | +0.043 (0.008) | +0.029 (0.006) | +1.3 | **change** |
| **no +5 for fixers in soup** | 10.2% | +0.040 (0.017) | +0.031 (0.016) | +0.015 (0.014) | +1.94 | **remove** |
| **four rare splash limits gone** | 0.5% | -0.003 (0.001) | -0.001 (0.001) | -0.003 (0.001) | -0.2 | **remove** |
| +10 for fixers in soup | 1.2% | -0.008 (0.005) | -0.006 (0.004) | -0.010 (0.004) | -2.7 | no change |
| no soup build | 10.8% | -0.256 (0.131) | -0.256 (0.138) | -0.177 (0.062) | -6.1 | keep the build |
| no fixing penalty | 0.6% | +0.002 (0.002) | -0.001 (0.002) | -0.000 (0.001) | **+10.4** | keep the penalty |
| no land cutoff | 11.4% | +0.000 | +0.055 (0.011) | +0.000 | +0.2 | not decided here |
| no colorless land limit | 1.8% | +0.000 | +0.010 (0.003) | +0.000 | -0.1 | not decided here |

## Reading

- **Auto-Optimize** gains most. It is measured on drafters' own decks.
- **Splashes** gain in all 19 sets, about 1.5 points for each deck changed. Today a good
  splash card gets in only when the pair runs short, or one at a time.
- **The soup bonus** passes closely. Color screw rises 1.94 points against a limit of 2,
  and fewer spells are cast on time (-4.7 points by turn 3). The judges see fixing
  cards and sources but were trained on few such decks. The gain is mostly KTK, SNC and TDM.
- **The four rare limits** cost a trace (C's interval is below 0, by 0.003), far inside the
  margin.
- **The soup build** is worth 2.5 points in KTK and 0.8 to 0.9 in SNC and TDM, and little
  elsewhere.
- **The fixing penalty** guards what the judges can't: without it the changed decks are
  color screwed 10 points more often.

## What follows

- `feat/auto-optimize-all-cards` is the first port. It made the measured decks on 450 of
  450 drafters' decks in KTK, SNC and TMT, in at most 1.4 seconds a press.
- The three builder changes go together in `../2026-12-25-deck-rules-stack`: one on top of
  the other on fresh pools, and in simulated drafts, before any of them is ported.

Tables: [reports/verdict.md](reports/verdict.md).

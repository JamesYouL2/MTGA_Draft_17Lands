# Pilot of two changes to draft advice

Exploratory sizing only, written before comparing the policies. Reuse the
offc3 inputs and 4.36 base simulations from run 50518168235. Take the first
24 drafts per set, excluding KTK and TMT as in the same-pool work. Use all
complete pairs. These are previously sampled packs, so a promising result
would need fresh confirmation. No production change follows from this pilot.

- Base uses the shipped 1.0 weight throughout and average filler creatures.
- Ramp changes only the weight, to 0.5, 1 and 1.5 by pack.
- Future keeps weight 1. At each decision replace the filler creatures with
  two possible sequences of remaining picks from other human drafts of the
  same set. Match donors by color counts of spells already picked, using
  neither the current candidate nor the target draft's future. Take two
  closest prefixes among the first 64 complete donors starting at index 500,
  breaking ties in input order. Use the same futures for every candidate.
  Average the two quick-build values before the usual pack normalization.
  Subtracting a common pool value cannot affect that normalization.
  This tests a cheap approximation with fixed human continuations. It cannot
  price how future choices would adapt to a particular pick.

Use the existing whole-draft replay including wheel corrections, half A to
pick and build, half B to grade. Require a baseline replay of the first
usable draft of each set to reproduce the saved pool, build and score.
Report paired differences from base in predicted win-rate points with
equal set weights and paired standard errors within sets. Show C, C+, D
and the deck score, with C as the primary estimate. Also report deck
changes and compute cost. No inference about actual game wins. This is
too small to certify non-inferiority and omits the human rank-regret guard.

## Reproducing the pilot

Use the experiment branch at 95cddac with the pilot files in this directory.
Its app source matches 4.36 (bb9b8bf). The run used Python 3.14, the project
dependencies and LightGBM 4.6.0. To obtain the same input files while the
[run artifacts](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/50518168235)
remain available, run the following from the repository root. Existing
downloads with this layout can be reused.

```sh
work=$(mktemp -d)
repo=JamesYouL2/MTGA_Draft_17Lands
gh run download 50518168235 -R "$repo" -p 'prep-*' -D "$work/prep"
gh run download 50518168235 -R "$repo" -p 'sim-base-*' -D "$work/results"

x=experiments/2026-12-20-draft-pilot
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONHASHSEED=0
python "$x/pilot.py" --prep "$work/prep" --results "$work/results" --out "$work/paired" --workers 6
python "$x/pilot_report.py" --prep "$work/prep" --raw "$work/paired" --out "$work/report.json"
python -m pytest -q "$x/test_pilot.py"
```

The replay uses process-local shortcuts only during pick scoring. It caches
per-pick lookups, copies just the top level of stacked cards and skips
allocating basics in quick builds because they do not enter the score.
Suggest Deck runs with the regular allocation and stacking. Times are CPU
seconds in this harness and exclude loading donors, grading and preparation.
The base timing sample is only one draft per set. The two experimental
policies have the same timing sample, making their cost comparison more useful.

Donor distance is the sum of absolute differences in the five spell color
counts. A multicolor card contributes once to each of its colors. Donors
can be reused across decisions. Intervals condition on these donors and
the 17 fixed sets. They omit variation from changing the donor sample,
judges, ratings or sets.

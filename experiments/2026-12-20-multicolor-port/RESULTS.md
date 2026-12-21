# Which change to Suggest Deck's ranking keeps bestC+'s gain? Results

**Verdict: no arm passes, so the ranking stays.** The three simple changes to the
deck score's color terms make the decks much worse. bestC+ passes both TDM and
SNC parts and misses the guard in one set: TMT on D.

Run 50703365652 (2026-12-21), app 4155062. All checks passed: every pool was
present once, no pool had been used before, the TDM and SNC judge pools had no
training draft, and the decks were the same under another hash seed. Reports:
[reports/](reports/).

## TDM and SNC: judges (fresh pools)

Arm minus shipped, points of game win rate (SE). An unchanged deck counts as zero.

| arm | decks changed (TDM, SNC) | C: TDM | C: SNC | D: TDM | D: SNC |
|---|---|---|---|---|---|
| no color terms | 67%, 72% | −0.827 (0.025) | −0.905 (0.016) | −0.995 (0.029) | −0.678 (0.019) |
| half color terms | 41%, 40% | −0.169 (0.018) | −0.112 (0.011) | −0.260 (0.022) | −0.041 (0.014) |
| supported | 66%, 72% | −0.802 (0.024) | −0.903 (0.016) | −0.942 (0.028) | −0.669 (0.019) |
| **bestC+** | 36%, 33% | **+0.360 (0.014)** | **+0.336 (0.008)** | **+0.203 (0.017)** | **+0.272 (0.011)** |

Rule: C at least +0.25 and D at least +0.10, each at 3 SEs. Only bestC+ meets it.

## TDM and SNC: simulator (decks that change)

| arm | turn-3 castability: TDM, SNC | turn-3 color screw: TDM, SNC |
|---|---|---|
| no color terms | −6.66, −6.40 | +5.67, +5.73 |
| half color terms | −7.20, −6.46 | +6.04, +6.40 |
| supported | −6.45, −6.34 | +5.47, +5.67 |
| bestC+ | −0.22, −0.08 | +0.57, +1.68 |

Rule: castability's 95% lower bound above −2, and color screw's 95% upper bound
below +2. bestC+ passes. SNC's color screw comes in close to the limit again
(upper bound 1.79).

## The other 17 sets: guard

bestC+, the only arm near passing. Mean of the sets: C +0.080, C+ +0.297, D
+0.040, deck score −0.288 (SEs 0.002 to 0.003). In 16 sets both 95% lower
bounds are above −0.10. TMT's D is −0.064 (SE 0.022), with a lower bound of
−0.107, so it misses. TMT has the smallest sample, 1,764 pools. FDN, HOB and
NEO read slightly negative on C and D (−0.04 to −0.08), but their bounds are
above the line. The simple arms miss the guard in every set.

## What it means

- **Cheaper colors aren't the fix.** Dropping, halving or fixing-scaling the color
  terms changes 40–72% of the decks. They come out much less castable (about
  −6.5 points at turn 3) and are graded lower by every judge. The terms do real
  work. bestC+'s gain comes from choosing among the builds, not from a cheaper
  third color.
- **bestC+ misses by one set.** It changes a third of TDM and SNC decks and
  about a fifth elsewhere. It gains in most sets, and real results backed it in
  TDM and SNC. The registered rule says the ranking stays, and it stays.
- The protocol's next step for bestC+ was meant to follow a full pass, which
  didn't happen. A second ranking based on C+ would need its own registration,
  and a guard that TMT can test with enough pools. TMT has none left.

## Limits

As registered. Also: the guard sets include the judges' training drafts, and
TMT's miss rests on the smallest sample.

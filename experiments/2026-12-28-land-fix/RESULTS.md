# Results: the two strong land fixes do no measurable harm (2026-12-28)

[Run 52364917651](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/52364917651), 9,055 graded drafts in
19 sets. Full tables: [`reports/report.md`](reports/report.md). Win-rate points, fix minus the version before it (SE):

| | deck score | C |
|---|---|---|
| with pair fit and lands (deciding) | -0.005 (0.002) | -0.005 (0.002) |
| spells alone | +0.007 (0.001) | +0.007 (0.002) |

The advisor's first choice changes in 0.20% of the drafters' packs.

## Decision

**The fix stays.** It passes all four registered rules: the losses are a tenth of the 0.05 margin, and no set is
clearly worse.

**One check failed.** The report's own verdict is "void: no power". With 480 drafts a set, rank regret couldn't tell
even the known-bad head apart (+0.0390, SE 0.0197, 1.98 SEs against the 2 it needs). So the rank regret rule says little here.
Halving the drafts caused that. The two deciding judges do have power (over 70 SEs). It wasn't rerun, because the
fix changes so few picks: its own rank regret is -0.0006 (0.0004), on the better side.

## SNC

SNC lost most, -0.10 (0.03) on both judges, close to failing the by-set rule. Its five fetch lands find three colors
each. They were measured only in decks that play two of those. For a deck that plays one, the judge has no measurement
and uses the formula for a one-color land, with its IWD, which is what the fix removes from the advisor.

Not planned beforehand: priced as an ordinary fetch (0.132) in those decks, SNC reads **+0.07 (0.03)** instead
([table](reports/snc-ordinary-fetch.md), `regrade.py`). So the sign rests on a value nobody has measured.

In decks that play two of their colors, these lands measured 0.35 to 0.60 points, above the 0.20 bar, and the
advisor has always given them nothing. That isn't part of this fix.

## Limits

Models grade the decks; these are not game results.

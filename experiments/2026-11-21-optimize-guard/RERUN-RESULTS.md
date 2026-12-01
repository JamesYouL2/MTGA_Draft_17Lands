# Auto-Optimize guard rerun on main: results

One run of the Optimize guard workflow,
[46728174977](https://github.com/JamesYouL2/MTGA_Draft_17Lands/actions/runs/46728174977),
at `cfd5479` (the PR merged with main `d55b3e7`). Rules in [RERUN.md](RERUN.md),
written before the run. Report: [rerun-guard.md](rerun-guard.md),
[rerun-guard.json](rerun-guard.json).

## Verdict

**The guard stays, and the PR stands**, as on 11-21.

| difference, same decks | effect | SEs |
|---|---|---|
| no-guard minus base | +0.723 [+0.677, +0.768] | +31.3 |
| guard minus base | +0.724 [+0.679, +0.770] | +31.2 |
| guard minus no-guard | +0.002 [+0.001, +0.002] | +4.9 |

The guard blocks a swap in 0.95% of decks; there the plain swap's change is
-0.174 [-0.205, -0.143]. Guard minus base is positive in every set, +0.60 to
+0.93, with per-set SEs of 0.012 or less. Both predictions held (+0.72 against
+0.75 predicted; guard minus no-guard within 0.01).

## Deviation: 14 sets, not 19

FRA, HOB, MSH, PIO and TMT kept no decks. Their dumps hold about 100,000 decks,
and the exclusion `guard-2026-11-21:120000` (a superset of the 11-21 sample,
chosen so that no deck repeats) removed all of them. The rule was applied to the
14 sets that ran, 208,567 decks. Given the effect's size and its spread across
sets, the five missing sets could not change the verdict; they were not rerun.

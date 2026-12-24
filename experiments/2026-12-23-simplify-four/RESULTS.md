# All four rules can go (2026-12-24)

Run 51457890395, commit e2e3d98, app 98cb4f5 (main at 4.38 with #309 and #320).
Rules and data: `PROTOCOL.md`. Full tables: `reports/report.md`.

**Verdict: every head passes, alone and all together, so all four rules go, as
small PRs.**

## Readings

Head minus base in win-rate points (SE), 19 sets with equal weight. Rank regret
is the change in the wins slope; positive is worse.

| head | deck score | C | C+ | D | rank regret | top card changed |
|---|---|---|---|---|---|---|
| no-ramp | -0.004 (0.002) | -0.001 (0.003) | -0.003 (0.003) | -0.004 (0.004) | -0.1 SE | 0.82% |
| no-iwd | +0.005 (0.002) | +0.003 (0.003) | +0.003 (0.003) | +0.003 (0.003) | -1.9 SE | 0.17% |
| no-onlane | -0.004 (0.004) | -0.009 (0.005) | -0.025 (0.006) | -0.001 (0.006) | +0.1 SE | 1.07% |
| no-curve | -0.000 (0.002) | +0.002 (0.003) | +0.004 (0.003) | +0.002 (0.004) | -0.4 SE | 0.17% |
| all-four | -0.008 (0.005) | -0.005 (0.006) | -0.021 (0.007) | -0.004 (0.008) | -1.2 SE | 1.81% |
| gihwr-only | -1.474 (0.016) | -1.513 (0.019) | -2.001 (0.020) | -0.891 (0.024) | +4.4 SE | 39.57% |

- **Checks (R0):** all passed. Shared and unshared deck values gave the same
  records.
- **Power:** gihwr-only read worse by 93 SEs on the deck score, 80 on C and 4.4
  on rank regret, so the run is valid.
- **Worst bounds for all-four:** 95% lower bounds of -0.017 on the deck score and
  C (limit -0.05), -0.035 on C+ and -0.019 on D (limit -0.10).
- **Sets:** none is worse on both rule judges.
- 134 of the 19,000 drafts can't be simulated, the same ones under every head.
  The readings use the other 18,866.

## What it costs

The on-lane bonus does a little: without it C+ reads -0.025, at -4.4 SE, and
decks play 0.010 more off-color spells. C+ is C plus the deck's lands. That is a
quarter of the registered limit, and D reads -0.001. The other three rules have
no loss that stands out from noise.

These are model estimates of the final decks, not game results.

## What follows

Ports on top of #309 and #320, checked to give the measured heads' scores. If
either of those is turned down, the ports need a new check.

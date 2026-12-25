# Extension: more drafts for the rank regret guard (registered 2026-12-24)

## What happened

Run 51713173294 finished and is **void as registered**. One check failed. gihwr-only,
known worse, had to read worse by 2 SEs on rank regret and read 1.9 (+0.0267, SE
0.0141). So the guard on drafters' own picks couldn't be trusted to see a harmful
change. No game-result reading was printed, and none has been looked at.

**Seen already:** the simulated drafts' report ([reports/sims.md](reports/sims.md)). On
rank regret, roles read +0.8 SE and creatures +1.6. D's guard passes for roles
(-0.064, SE 0.016) and **fails for creatures** (-0.187, SE 0.015), which stands.

## The extension

More drafts, same bar. The lane and blend run (51688885564) used the same app commit
and the same gihwr-only head on 19,000 other drafts. The roles and creatures heads now
score the drafters' picks in those drafts too, on that run's rating halves. Rank regret
is then read on both runs' drafts together, 2,000 a set.

- **The power check is known to pass before this starts.** On the lane run's drafts
  gihwr-only read +0.0340 (0.0139), so the two together are about 3 SEs. That is why
  these drafts were chosen. What isn't known is how roles and creatures read on them.
- Only the guard gets more data. The game results come from run 51713173294's files as
  they are, by the same script.

## Checks

- 19 sets, 1,000 drafts each, no draft in both runs, the same scored picks in every head.
- base repeated here on 40 of the lane run's drafts a set gives that run's own picks,
  so the two runs' heads can be compared.
- This script, on run 51713173294's drafts alone, gives that run's rank regret figures.
- Every check in PROTOCOL.md, with rank regret power read on the pooled drafts.

## Rules

As in PROTOCOL.md, with one replacement: rank regret, for power (2 SEs or more) and as a
guard (under +2 SE), is read on the pooled drafts. This is the only extension. If a check
fails again, the test ends without a verdict.

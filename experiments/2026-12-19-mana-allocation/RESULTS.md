# Better lands with the spells fixed (E3): results

**Verdict: keep the current allocator.** Both searches cast early spells more
reliably, well past the +0.5 bar, but both make spells of mana value 5 or more
harder to cast by more than the registered 0.25 points.

Run locally on 2026-12-19, 10,406 decks, 19 sets. Full tables:
[reports/alloc.md](reports/alloc.md).

## Against the current allocator, in points (SE)

Decks with three or more colors, 6,606 decks, equal weight per set:

| reading | now | M1, basics only | M2, nonbasics too |
|---|---|---|---|
| castable on turn 2 | 64.1 | +1.82 (0.04) | +2.33 (0.04) |
| **castable on turn 3** | 55.9 | **+1.09 (0.03)** | **+1.48 (0.03)** |
| castable on turn 4 | 39.1 | +0.40 (0.03) | +0.71 (0.03) |
| curve-out | 13.1 | +0.63 (0.01) | +0.91 (0.02) |
| color screw on turn 3 (lower is better) | 8.8 | -0.97 (0.03) | -1.32 (0.03) |
| payable share, all spells | 78.3 | +1.77 (0.03) | +2.38 (0.03) |
| payable share, removal | 76.6 | +1.87 (0.06) | +2.53 (0.06) |
| **payable share, mana value 5+** | 52.8 | **-0.79 (0.06)** | **-0.35 (0.07)** |

Two-color decks gain little: turn-3 castability +0.13 (M1) and +0.27 (M2), and
no reading gets worse.

| part of the rule | M1 | M2 |
|---|---|---|
| turn-3 castability at least +0.5, 3 SEs | yes | yes |
| no other reading worse by more than 0.25 | **no** | **no** |
| two-color turn-3 castability at most 0.1 lower | yes | yes |

## The limit that failed was added at registration

The plan asked for no meaningful regression "in other early-turn metrics". All
of those improved. The limit on spells of mana value 5+ was added in
PROTOCOL.md, before any result, because a search on early spells could pay for
them with the late ones. That is what it did, so the limit stands.

## Why the late spells lose (looked at afterwards)

The payable share counts a 2-drop on five turns and a 5-drop on two, so the
search favors cheap spells.

- The current allocator leans toward the main color. The searches take about
  0.4 to 0.5 basics from it and give them to the third and later colors.
- About a quarter of decks go the other way and lose a splash source. Their 5+
  share falls most: -1.55 (M1) and -1.17 (M2).
- In the other decks it falls 0.51 with M1 and 0.09 with M2.
- It isn't uniform: with M2, 32% of decks lose more than a point on 5+ and 30%
  gain more than a point.

## What could follow

**Done:** it passed on new decks, see
[the rerun](../2026-12-19-mana-allocation-guarded/RESULTS.md).

The same M2 search with one added condition: skip any change that lowers the 5+
share. That needs its own registration and decks not used here. Thirteen sets
have at least 100 unused decks with three or more colors (BLB, EOE, FDN, HOB,
NEO and TLA have none). Even a pass would only lead to the outcome check on
human decks: nothing here says how much these gains win.

## Limits

- The same simulator drives the search and the judging.
- M2 also drops 0.2 nonbasics a deck on average, some perhaps kept for an
  ability the simulator doesn't see.

# The three deck builder changes together (registered 2026-12-25)

## Why

Three builder changes passed one at a time (`../2026-12-25-deck-rules/RESULTS.md`). Its
protocol asks for two more checks before a port: each on top of the last, and simulated
drafts, since the builders also feed value to the deck.

## Arms (`heads.py`), on 6cf3b38

1. `splash`: splash cards compete with the pair's own on rating, up to the cap.
2. `splash+soup`: and no +5 for fixers in the soup build.
3. `splash+soup+rare`: and the four rare splash limits gone. The splash code changed, so
   the limit of 20 spells is taken out of the new code instead.

`splash+rare` is built on pools too, in case step 2 fails. `best-card-out` is known worse.

## Data

- **Pools:** 19 sets, 5,000 each, new salt, none from the first run.
- **Drafts:** the first 500 a set of the creature run's drafts (51713173294), with its
  rating halves. Nothing has been read on them for these changes. Each arm drafts the
  packs and builds its deck. A draft uses one half and is graded on the other.

## Rules (fixed now)

SEs and intervals as in the first run: the larger of the sets' own errors and the spread
between sets, 2.10 SEs. "On pools" means that run's rules, unchanged.

- **splash** is ported if it passes as a change on pools again, and in drafts C and C+
  less base have lower bounds above -0.05.
- **soup** is ported if `splash+soup` less `splash` passes as a removal on pools, with the
  same color screw limit of 2 points, and in drafts both lower bounds are above -0.05
  against `splash` and against base.
- **rare** is ported if `splash+soup+rare` less `splash+soup` does the same. If soup
  failed, it is read on pools as `splash+rare` less `splash`, and in drafts as before.
- If splash fails, nothing here is ported: the others need their own run without it.

## Checks

The kit's, for both parts, and `best-card-out` worse by 3 SEs on pools.

## Known before registering

The first run's results. soup had 1.94 points of color screw against the limit of 2, so
it may well fail here.

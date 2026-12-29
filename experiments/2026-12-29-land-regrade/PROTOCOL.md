# The strong lands PR (#340), graded on real results (written 2026-12-29, before any reading)

The PR's evidence is from two frozen models plus land values measured partly on the games the advisor drafted from.
Here the same saved decks are graded again. No new drafts. Not a fresh registration: the PR's result is known.

- **Decks:** run 51993264805, heads base and strong, 1,000 drafts in each of 19 sets; and run 52364917651, heads base
  and fix, for the two review fixes. Drafted on one half of a set's games, graded on the other.
- **Spells** by the luck of the draw (as in lean and rarity), and **lands** by the luck of the draw on the grading half only:
  each land's own value, pulled toward its kind's and IWD's as in the land bonus run. A copy that isn't opened is drawn
  later with chance p_drawn / (1 - p_open), the correction found in the blind spot run.
- **Facts and names** from real results are shown. They misjudge lands (they charge about 0.4 points for a dual, because
  duals go with three-color decks), so they can only raise an alarm.

**Rule.** The change stays if spells plus lands gains, with a 95% interval above 0, and neither facts nor names has its
upper bound under -0.15 (a clear loss). If the first fails, the PR says so and shouldn't be merged. If only the second fails,
it stays a draft until the cause is known.

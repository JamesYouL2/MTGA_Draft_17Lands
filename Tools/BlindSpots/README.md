# Blind spots

Finds kinds of card the advisor misjudges, and how much that costs. `scan.py` replays strong players' picks and notes the
advisor's own choice. `read_set.py` prices every spell from the luck of the draw (`luck.py`) and compares that with its
GIH WR, by kind (`groups.py`). `spots_report.py` puts the sets together.

It needs `pyarrow`, a set's draft and game dumps, and rating halves from `Tools/Experiments/ratings.py`.
[The workflow](../../.github/workflows/blind-spots.yml) runs it all; the first run's plan is in
[the protocol](../../experiments/2026-12-28-blind-spots/PROTOCOL.md).

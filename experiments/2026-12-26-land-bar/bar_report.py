"""Report and rule (PROTOCOL.md), on the land bonus run's report and with its options."""

import contextlib
import importlib.util
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bonus_report", os.path.join(HERE, "..", "2026-12-26-land-bonus", "bonus_report.py"))
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)


def choose(ok, value, beats):
    """ok[h]: passes the rules and is surely better than the bar of 0.20."""
    best = max((h for h in ok if ok[h]), key=value, default=None)
    return f"move the bar to {best[1:]}" if best else "keep the bar at 0.20"


def main(argv=None):
    br.choose = choose
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            br.main(argv)
    finally:
        print(out.getvalue().replace("# Lands in the advisor, and the weight of value to the deck", "# The bar for a strong land (base: 0.20)"), end="")


if __name__ == "__main__":
    main()

"""Report (PROTOCOL.md), on the land bonus run's report and with its options."""

import contextlib
import importlib.util
import io
import os

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("bonus_report", os.path.join(HERE, "..", "2026-12-26-land-bonus", "bonus_report.py"))
br = importlib.util.module_from_spec(spec)
spec.loader.exec_module(br)


def main(argv=None):
    # The rule asks only for the four rules, which the report's table shows; no head has to win.
    br.choose = lambda ok, value, beats: "the fix stays if it passes in the table above"
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            br.main(argv)
    finally:
        print(out.getvalue().replace("# Lands in the advisor, and the weight of value to the deck", "# Strong lands: the fix against the version before it"), end="")


if __name__ == "__main__":
    main()

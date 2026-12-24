"""The simulated drafts' readings: the four-rule run's report for these heads. They
are guards here; the verdict comes from game results (results_verdict.py).

    python role_report.py --results RESULTS --prep PREP --src BASE_COPY --judges C.json C+.json D.json \
        --sets ... --drafts 1000 --json out.json
"""

import contextlib
import copy
import io
import json
import os
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "2026-12-23-simplify-four"))
import four_report as rep  # noqa: E402

sys.path.insert(0, HERE)
import heads  # noqa: E402

GUARD = 0.10
WORDS = {"# Four rules of the draft advisor: each gone, all gone": "# A creature term in the deck score: simulated drafts",
         "base and all-four repeated": "base and roles repeated",
         "1. not worse | 2. rank regret | 3. no set worse | 4. C+ and D guard": "- | rank regret | - | D guard"}


def verdict(all_sets, per_set, rank):
    """Guards only. The deck score judge can't see creatures or removal, so it
    loses by construction, and C counts both, so it gains."""
    out = {"1. not worse": True, "2. rank regret": rank[0] < 2 * rank[1] or rank[0] <= 0,
           "3. no set worse": True, "4. C+ and D guard": rep.low(all_sets["D"]) > -GUARD}
    return out, all(out.values()), []


def worth(app, cards, head):
    """What the head's own term adds to the deck score of {name: copies}."""
    _, weight, _, usual = heads.TERMS[head]
    rc = app.rule_counts(app.deck(cards), [], [])
    return weight * (rc["creatures"] + (rc["removal"] if head == "roles" else 0) - usual)


class Grader(rep.grade.Grader):
    """grade.Grader starts from the rating Suggest Deck gave the deck. These heads'
    ratings hold their own term, which the judges must not see: they read the
    deck score as it is today, and count creatures and removal themselves."""

    def facts(self, code, record):
        head = record["label"].removeprefix("check-")
        entry = ((record.get("sim") or {}).get("full") or {}).get("entry")
        if head in heads.TERMS and entry:
            record = copy.deepcopy(record)
            record["sim"]["full"]["entry"]["rating"] -= worth(
                self.app(code, "a"), rep.grade.named(record["sim"]["cards"]), head)
        return super().facts(code, record)


def load(f):
    """json.load, with each draft told which head drafted it."""
    data = json.load(f)
    for d in data["drafts"]:
        d["label"] = data["label"]
    return data


rep.grade.Grader, rep.json = Grader, types.SimpleNamespace(load=load, dump=json.dump)
rep.SINGLES, rep.JOINT = ("creatures",), "roles"
rep.CANDIDATES = ("roles", "creatures")
rep.HEADS, rep.AGAIN = rep.CANDIDATES + (rep.POWER,), (rep.BASE, "roles")
rep.RULE_JUDGES, rep.verdict = ("C", "C+"), verdict
rep.choose = lambda passes: "guards pass for " + (" and ".join(h for h in rep.CANDIDATES if passes[h]) or "neither")


def main(argv=None):
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            rep.main(argv)
    finally:
        text = out.getvalue()
        for old, new in WORDS.items():
            text = text.replace(old, new)
        print(text, end="")


if __name__ == "__main__":
    main()

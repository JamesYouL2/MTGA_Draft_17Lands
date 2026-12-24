#!/bin/bash
# One part of one set's drafts, every cell: cells.sh COPIES PREP SET FIRST LIMIT OUT
# Each cell is d{day}-{head}, the ratings the same app reads; d3-gihwr-only is
# the known-worse copy; check-d1-both repeats a few drafts.
set -eo pipefail
copies=$1 prep=$2 set=$3 first=$4 limit=$5 out=$6
sim() {  # label, copy, ratings, limit
  ${PYTHON:-python} experiments/2026-12-17-measurement/sim_full.py --src "$copies/$2" --drafts "$prep/$set/drafts.json.gz" \
    --dataset "$prep/$set/$3.json.gz" --set "$set" --label "$1" --first "$first" --limit "$4" --out "$out"
}
for d in 1 2 3 7 14; do for h in base shrink fill both; do sim "d$d-$h" base "d$d-$h" "$limit"; done; done
sim d3-gihwr-only gihwr-only d3-base "$limit"
sim check-d1-both base d1-both 2

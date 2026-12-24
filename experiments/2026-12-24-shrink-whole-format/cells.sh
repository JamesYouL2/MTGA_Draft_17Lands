#!/bin/bash
# One part of one rotation's drafts, every cell:
# cells.sh COPIES PREP SET ROTATION FIRST LIMIT OUT
set -eo pipefail
copies=$1 prep=$2 set=$3 rotation=$4 first=$5 limit=$6 out=$7
sim() {  # label, copy, ratings, limit
  ${PYTHON:-python} experiments/2026-12-17-measurement/sim_full.py --src "$copies/$2" \
    --drafts "$prep/$set/drafts.json.gz" --dataset "$prep/$set-f$rotation/$3.json.gz" --set "$set" \
    --label "$1" --first "$first" --limit "$4" --out "$out"
}
for c in most-base most-shrink quarter-base quarter-shrink; do sim "$c" base "$c" "$limit"; done
sim most-gihwr-only gihwr-only most-gihwr-only "$limit"
sim check-most-shrink base most-shrink 2

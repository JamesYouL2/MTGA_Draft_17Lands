#!/bin/bash
# One part of one set's drafts, every cell: cells.sh COPIES PREP SET FIRST LIMIT OUT
# Each cell is d{day}-{window}, the ratings the same app reads; d28-gihwr-only is
# the known-worse copy; check-d28-w14 repeats a few drafts.
set -eo pipefail
copies=$1 prep=$2 set=$3 first=$4 limit=$5 out=$6
sim() {  # label, copy, ratings, limit
  ${PYTHON:-python} experiments/2026-12-17-measurement/sim_full.py --src "$copies/$2" --drafts "$prep/$set/drafts.json.gz" \
    --dataset "$prep/$set/$3.json.gz" --set "$set" --label "$1" --first "$first" --limit "$4" --out "$out"
}
for f in "$prep/$set"/d[0-9]*.json.gz; do c=$(basename "$f" .json.gz); sim "$c" base "$c" "$limit"; done
sim d28-gihwr-only gihwr-only d28-all "$limit"
sim check-d28-w14 base d28-w14 2

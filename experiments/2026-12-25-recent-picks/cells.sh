#!/bin/bash
# One part of one set's drafts, every cell: cells.sh APP PREP SET FIRST LIMIT OUT
# check-d28-p14 repeats a few drafts.
set -eo pipefail
app=$1 prep=$2 set=$3 first=$4 limit=$5 out=$6
sim() {  # label, ratings, limit
  ${PYTHON:-python} experiments/2026-12-17-measurement/sim_full.py --src "$app" --drafts "$prep/$set/drafts.json.gz" \
    --dataset "$prep/$set/$2.json.gz" --set "$set" --label "$1" --first "$first" --limit "$3" --out "$out"
}
for f in "$prep/$set"/d[0-9]*.json.gz; do c=$(basename "$f" .json.gz); sim "$c" "$c" "$limit"; done
sim check-d28-p14 d28-p14 2

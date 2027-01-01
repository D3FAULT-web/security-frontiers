#!/bin/sh
set -eu
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c protocol.sha256
python3 -m unittest -v
python3 analyze.py results
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
python3 run.py "$tmp/fresh"
python3 analyze.py "$tmp/fresh" --write
python3 analyze.py "$tmp/fresh"
for file in traces.csv exits.csv finite.txt outcomes.csv recovery.svg; do
  cmp "results/$file" "$tmp/fresh/$file"
done
echo 'Deterministic observations match. Inspect fresh host costs separately.'

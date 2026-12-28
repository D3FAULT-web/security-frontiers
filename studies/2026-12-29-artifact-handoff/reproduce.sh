#!/bin/sh
set -eu
cd "$(dirname "$0")"
unset PYTHONPATH PYTHONHOME
export PYTHONDONTWRITEBYTECODE=1
sha256sum -c protocol.sha256
python3 -E -B -S test_lab.py
python3 -E -B -S analyze.py results --check
python3 -E -B -S analyze.py repeat --check >/dev/null
cmp results/faults.csv repeat/faults.csv
out=$(mktemp -d)
echo "Fresh evidence in $out"
python3 -I -B -S lab.py "$out"
python3 -E -B -S analyze.py "$out"
python3 -E -B -S analyze.py "$out" --check >/dev/null
cmp results/faults.csv "$out/faults.csv"

#!/bin/sh
set -eu
sha256sum -c protocol.sha256
python3 -B -E -s tests.py -v
python3 -IB analyze.py results --check
dir=$(mktemp -d)
echo "Independent output in $dir"
python3 -IB lab.py "$dir"
python3 -IB analyze.py "$dir"
python3 -IB analyze.py "$dir" --check
cmp results/pairs.csv "$dir/pairs.csv"
cmp results/pairs.svg "$dir/pairs.svg"
cat "$dir/gates.csv"

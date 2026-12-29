#!/bin/sh
set -eu
cd "$(dirname "$0")"
export LC_ALL=C PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
sha256sum -c protocol.sha256
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
gcc -std=c11 -Wall -Wextra -Werror -O2 -pthread probe.c -o "$tmp/probe"
python3 -I tests.py "$tmp/probe"
python3 -I analyze.py results --check
python3 -I analyze.py repeat --check
cmp results/outcomes.csv repeat/outcomes.csv
python3 -I analyze.py validation --check
cmp results/outcomes.csv validation/outcomes.csv
python3 -I measure.py "$tmp/fresh" "$tmp/probe"
python3 -I analyze.py "$tmp/fresh"
cmp results/outcomes.csv "$tmp/fresh/outcomes.csv"
mkdir -p replay
cp "$tmp/fresh/"* replay/
echo "Mechanism reproduced. Inspect replay/ for host-dependent costs."
